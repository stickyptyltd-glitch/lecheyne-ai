# app/core/realtime.py
"""
Real-time features for domain reseller application.
Implements WebSocket support, live dashboard metrics, and notification systems.
"""

import json
import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Set, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import uuid
import threading
import time
from collections import defaultdict, deque
import weakref

try:
    import websockets
    from websockets.server import WebSocketServerProtocol
    WEBSOCKETS_AVAILABLE = True
except ImportError:
    WEBSOCKETS_AVAILABLE = False
    WebSocketServerProtocol = None

class NotificationType(Enum):
    """Types of real-time notifications."""
    PORTFOLIO_UPDATE = "portfolio_update"
    DOMAIN_SOLD = "domain_sold"
    DOMAIN_LISTED = "domain_listed"
    PRICE_ALERT = "price_alert"
    RISK_ALERT = "risk_alert"
    MARKET_TREND = "market_trend"
    SYSTEM_ALERT = "system_alert"
    PERFORMANCE_MILESTONE = "performance_milestone"
    NEW_OPPORTUNITY = "new_opportunity"

class MetricType(Enum):
    """Types of real-time metrics."""
    PORTFOLIO_VALUE = "portfolio_value"
    DAILY_REVENUE = "daily_revenue"
    ACTIVE_LISTINGS = "active_listings"
    CONVERSION_RATE = "conversion_rate"
    TRAFFIC_VOLUME = "traffic_volume"
    SYSTEM_HEALTH = "system_health"

@dataclass
class RealtimeNotification:
    """Real-time notification data structure."""
    id: str
    type: NotificationType
    title: str
    message: str
    data: Dict[str, Any]
    user_id: Optional[str]
    priority: str  # low, medium, high, critical
    timestamp: datetime
    expires_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'id': self.id,
            'type': self.type.value,
            'title': self.title,
            'message': self.message,
            'data': self.data,
            'user_id': self.user_id,
            'priority': self.priority,
            'timestamp': self.timestamp.isoformat(),
            'expires_at': self.expires_at.isoformat() if self.expires_at else None
        }

@dataclass
class RealtimeMetric:
    """Real-time metric data structure."""
    type: MetricType
    value: float
    unit: str
    timestamp: datetime
    metadata: Dict[str, Any] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'type': self.type.value,
            'value': self.value,
            'unit': self.unit,
            'timestamp': self.timestamp.isoformat(),
            'metadata': self.metadata or {}
        }

class ConnectionManager:
    """Manages WebSocket connections and message routing."""
    
    def __init__(self):
        self.connections: Dict[str, WebSocketServerProtocol] = {}
        self.user_connections: Dict[str, Set[str]] = defaultdict(set)
        self.connection_metadata: Dict[str, Dict[str, Any]] = {}
        self.logger = logging.getLogger('realtime.connections')
        
    def add_connection(self, connection_id: str, websocket: WebSocketServerProtocol, 
                      user_id: str = None, metadata: Dict[str, Any] = None):
        """Add a new WebSocket connection."""
        self.connections[connection_id] = websocket
        
        if user_id:
            self.user_connections[user_id].add(connection_id)
        
        self.connection_metadata[connection_id] = {
            'user_id': user_id,
            'connected_at': datetime.utcnow(),
            'last_activity': datetime.utcnow(),
            'metadata': metadata or {}
        }
        
        self.logger.info(f"New connection added: {connection_id} (user: {user_id})")
    
    def remove_connection(self, connection_id: str):
        """Remove a WebSocket connection."""
        if connection_id in self.connections:
            metadata = self.connection_metadata.get(connection_id, {})
            user_id = metadata.get('user_id')
            
            if user_id and connection_id in self.user_connections[user_id]:
                self.user_connections[user_id].remove(connection_id)
                if not self.user_connections[user_id]:
                    del self.user_connections[user_id]
            
            del self.connections[connection_id]
            del self.connection_metadata[connection_id]
            
            self.logger.info(f"Connection removed: {connection_id} (user: {user_id})")
    
    async def send_to_connection(self, connection_id: str, message: Dict[str, Any]) -> bool:
        """Send message to specific connection."""
        if connection_id not in self.connections:
            return False
        
        try:
            websocket = self.connections[connection_id]
            await websocket.send(json.dumps(message))
            
            # Update last activity
            if connection_id in self.connection_metadata:
                self.connection_metadata[connection_id]['last_activity'] = datetime.utcnow()
            
            return True
        except Exception as e:
            self.logger.error(f"Failed to send message to {connection_id}: {e}")
            self.remove_connection(connection_id)
            return False
    
    async def send_to_user(self, user_id: str, message: Dict[str, Any]) -> int:
        """Send message to all connections for a user."""
        if user_id not in self.user_connections:
            return 0
        
        sent_count = 0
        connection_ids = list(self.user_connections[user_id])  # Copy to avoid modification during iteration
        
        for connection_id in connection_ids:
            if await self.send_to_connection(connection_id, message):
                sent_count += 1
        
        return sent_count
    
    async def broadcast(self, message: Dict[str, Any], exclude_connections: Set[str] = None) -> int:
        """Broadcast message to all connections."""
        exclude_connections = exclude_connections or set()
        sent_count = 0
        
        connection_ids = list(self.connections.keys())  # Copy to avoid modification during iteration
        
        for connection_id in connection_ids:
            if connection_id not in exclude_connections:
                if await self.send_to_connection(connection_id, message):
                    sent_count += 1
        
        return sent_count
    
    def get_connection_stats(self) -> Dict[str, Any]:
        """Get connection statistics."""
        total_connections = len(self.connections)
        unique_users = len(self.user_connections)
        
        # Calculate connection duration stats
        now = datetime.utcnow()
        durations = []
        
        for metadata in self.connection_metadata.values():
            connected_at = metadata.get('connected_at')
            if connected_at:
                duration = (now - connected_at).total_seconds()
                durations.append(duration)
        
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        return {
            'total_connections': total_connections,
            'unique_users': unique_users,
            'average_duration_seconds': avg_duration,
            'connections_per_user': total_connections / unique_users if unique_users > 0 else 0
        }

class NotificationManager:
    """Manages real-time notifications."""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
        self.notification_history: deque = deque(maxlen=1000)  # Keep last 1000 notifications
        self.user_preferences: Dict[str, Dict[str, Any]] = {}
        self.logger = logging.getLogger('realtime.notifications')
        
    async def send_notification(self, notification: RealtimeNotification) -> bool:
        """Send a real-time notification."""
        # Store in history
        self.notification_history.append(notification)
        
        # Prepare message
        message = {
            'type': 'notification',
            'data': notification.to_dict()
        }
        
        # Send to specific user or broadcast
        if notification.user_id:
            sent_count = await self.connection_manager.send_to_user(notification.user_id, message)
            self.logger.info(f"Notification sent to user {notification.user_id}: {notification.title} (sent to {sent_count} connections)")
        else:
            sent_count = await self.connection_manager.broadcast(message)
            self.logger.info(f"Notification broadcast: {notification.title} (sent to {sent_count} connections)")
        
        return sent_count > 0
    
    def create_notification(self, notification_type: NotificationType, title: str, 
                          message: str, data: Dict[str, Any] = None, 
                          user_id: str = None, priority: str = "medium",
                          expires_in_minutes: int = None) -> RealtimeNotification:
        """Create a new notification."""
        expires_at = None
        if expires_in_minutes:
            expires_at = datetime.utcnow() + timedelta(minutes=expires_in_minutes)
        
        return RealtimeNotification(
            id=str(uuid.uuid4()),
            type=notification_type,
            title=title,
            message=message,
            data=data or {},
            user_id=user_id,
            priority=priority,
            timestamp=datetime.utcnow(),
            expires_at=expires_at
        )
    
    async def notify_portfolio_update(self, user_id: str, portfolio_data: Dict[str, Any]):
        """Send portfolio update notification."""
        notification = self.create_notification(
            NotificationType.PORTFOLIO_UPDATE,
            "Portfolio Updated",
            f"Your portfolio value is now ${portfolio_data.get('total_value', 0):,.2f}",
            portfolio_data,
            user_id
        )
        await self.send_notification(notification)
    
    async def notify_domain_sold(self, user_id: str, domain: str, sale_price: float, profit: float):
        """Send domain sold notification."""
        notification = self.create_notification(
            NotificationType.DOMAIN_SOLD,
            "Domain Sold!",
            f"{domain} sold for ${sale_price:,.2f} (Profit: ${profit:,.2f})",
            {'domain': domain, 'sale_price': sale_price, 'profit': profit},
            user_id,
            priority="high"
        )
        await self.send_notification(notification)
    
    async def notify_price_alert(self, user_id: str, domain: str, current_price: float, target_price: float):
        """Send price alert notification."""
        notification = self.create_notification(
            NotificationType.PRICE_ALERT,
            "Price Alert",
            f"{domain} is now available for ${current_price:,.2f} (Target: ${target_price:,.2f})",
            {'domain': domain, 'current_price': current_price, 'target_price': target_price},
            user_id,
            priority="high"
        )
        await self.send_notification(notification)
    
    async def notify_risk_alert(self, user_id: str, domain: str, risk_level: str, details: Dict[str, Any]):
        """Send risk alert notification."""
        notification = self.create_notification(
            NotificationType.RISK_ALERT,
            "Risk Alert",
            f"High risk detected for {domain}: {risk_level}",
            {'domain': domain, 'risk_level': risk_level, 'details': details},
            user_id,
            priority="critical"
        )
        await self.send_notification(notification)
    
    def get_user_notifications(self, user_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent notifications for a user."""
        user_notifications = [
            notification.to_dict() for notification in self.notification_history
            if notification.user_id == user_id or notification.user_id is None
        ]
        
        # Sort by timestamp (newest first) and limit
        user_notifications.sort(key=lambda x: x['timestamp'], reverse=True)
        return user_notifications[:limit]

class MetricsManager:
    """Manages real-time metrics and dashboard updates."""
    
    def __init__(self, connection_manager: ConnectionManager):
        self.connection_manager = connection_manager
        self.current_metrics: Dict[MetricType, RealtimeMetric] = {}
        self.metric_history: Dict[MetricType, deque] = defaultdict(lambda: deque(maxlen=100))
        self.metric_subscribers: Dict[str, Set[MetricType]] = defaultdict(set)
        self.logger = logging.getLogger('realtime.metrics')
        
        # Start background metric collection
        self._start_metric_collection()
    
    def _start_metric_collection(self):
        """Start background thread for metric collection."""
        def collect_metrics():
            while True:
                try:
                    self._collect_system_metrics()
                    time.sleep(30)  # Collect every 30 seconds
                except Exception as e:
                    self.logger.error(f"Error collecting metrics: {e}")
                    time.sleep(60)  # Wait longer on error
        
        thread = threading.Thread(target=collect_metrics, daemon=True)
        thread.start()
    
    def _collect_system_metrics(self):
        """Collect system metrics."""
        # This would integrate with your analytics system
        # For now, we'll generate sample metrics
        
        import random
        
        metrics = [
            RealtimeMetric(
                type=MetricType.PORTFOLIO_VALUE,
                value=random.uniform(10000, 50000),
                unit="USD",
                timestamp=datetime.utcnow()
            ),
            RealtimeMetric(
                type=MetricType.DAILY_REVENUE,
                value=random.uniform(100, 1000),
                unit="USD",
                timestamp=datetime.utcnow()
            ),
            RealtimeMetric(
                type=MetricType.ACTIVE_LISTINGS,
                value=random.randint(5, 25),
                unit="count",
                timestamp=datetime.utcnow()
            ),
            RealtimeMetric(
                type=MetricType.CONVERSION_RATE,
                value=random.uniform(2, 8),
                unit="percent",
                timestamp=datetime.utcnow()
            )
        ]
        
        for metric in metrics:
            asyncio.create_task(self.update_metric(metric))
    
    async def update_metric(self, metric: RealtimeMetric):
        """Update a metric and notify subscribers."""
        # Store current metric
        self.current_metrics[metric.type] = metric
        
        # Add to history
        self.metric_history[metric.type].append(metric)
        
        # Prepare message
        message = {
            'type': 'metric_update',
            'data': metric.to_dict()
        }
        
        # Send to subscribers
        sent_count = 0
        for connection_id, subscribed_metrics in self.metric_subscribers.items():
            if metric.type in subscribed_metrics:
                if await self.connection_manager.send_to_connection(connection_id, message):
                    sent_count += 1
        
        self.logger.debug(f"Metric update sent: {metric.type.value} = {metric.value} (sent to {sent_count} subscribers)")
    
    def subscribe_to_metrics(self, connection_id: str, metric_types: List[MetricType]):
        """Subscribe a connection to specific metrics."""
        self.metric_subscribers[connection_id].update(metric_types)
        self.logger.info(f"Connection {connection_id} subscribed to metrics: {[m.value for m in metric_types]}")
    
    def unsubscribe_from_metrics(self, connection_id: str, metric_types: List[MetricType] = None):
        """Unsubscribe a connection from metrics."""
        if metric_types:
            self.metric_subscribers[connection_id] -= set(metric_types)
        else:
            # Unsubscribe from all
            self.metric_subscribers[connection_id].clear()
        
        # Clean up empty subscriptions
        if not self.metric_subscribers[connection_id]:
            del self.metric_subscribers[connection_id]
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current metric values."""
        return {
            metric_type.value: metric.to_dict()
            for metric_type, metric in self.current_metrics.items()
        }
    
    def get_metric_history(self, metric_type: MetricType, limit: int = 50) -> List[Dict[str, Any]]:
        """Get metric history."""
        history = list(self.metric_history[metric_type])
        history.sort(key=lambda x: x.timestamp, reverse=True)
        return [metric.to_dict() for metric in history[:limit]]

class RealtimeManager:
    """Main real-time features manager."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.connection_manager = ConnectionManager()
        self.notification_manager = NotificationManager(self.connection_manager)
        self.metrics_manager = MetricsManager(self.connection_manager)
        self.logger = logging.getLogger('realtime.manager')
        
        # WebSocket server
        self.websocket_server = None
        self.is_running = False
    
    async def handle_websocket_connection(self, websocket: WebSocketServerProtocol, path: str):
        """Handle new WebSocket connection."""
        connection_id = str(uuid.uuid4())
        
        try:
            # Add connection
            self.connection_manager.add_connection(connection_id, websocket)
            
            # Send welcome message
            welcome_message = {
                'type': 'welcome',
                'data': {
                    'connection_id': connection_id,
                    'server_time': datetime.utcnow().isoformat(),
                    'available_features': ['notifications', 'metrics', 'portfolio_updates']
                }
            }
            await websocket.send(json.dumps(welcome_message))
            
            # Handle incoming messages
            async for message in websocket:
                try:
                    data = json.loads(message)
                    await self._handle_websocket_message(connection_id, data)
                except json.JSONDecodeError:
                    await websocket.send(json.dumps({
                        'type': 'error',
                        'data': {'message': 'Invalid JSON format'}
                    }))
                except Exception as e:
                    self.logger.error(f"Error handling message from {connection_id}: {e}")
        
        except Exception as e:
            self.logger.error(f"WebSocket connection error for {connection_id}: {e}")
        
        finally:
            # Clean up connection
            self.connection_manager.remove_connection(connection_id)
            self.metrics_manager.unsubscribe_from_metrics(connection_id)
    
    async def _handle_websocket_message(self, connection_id: str, data: Dict[str, Any]):
        """Handle incoming WebSocket message."""
        message_type = data.get('type')
        
        if message_type == 'subscribe_metrics':
            metric_types = [MetricType(t) for t in data.get('metric_types', [])]
            self.metrics_manager.subscribe_to_metrics(connection_id, metric_types)
            
            # Send current metrics
            current_metrics = self.metrics_manager.get_current_metrics()
            await self.connection_manager.send_to_connection(connection_id, {
                'type': 'current_metrics',
                'data': current_metrics
            })
        
        elif message_type == 'unsubscribe_metrics':
            metric_types = [MetricType(t) for t in data.get('metric_types', [])] if data.get('metric_types') else None
            self.metrics_manager.unsubscribe_from_metrics(connection_id, metric_types)
        
        elif message_type == 'get_notifications':
            user_id = data.get('user_id')
            if user_id:
                notifications = self.notification_manager.get_user_notifications(user_id)
                await self.connection_manager.send_to_connection(connection_id, {
                    'type': 'notifications',
                    'data': notifications
                })
        
        elif message_type == 'ping':
            await self.connection_manager.send_to_connection(connection_id, {
                'type': 'pong',
                'data': {'timestamp': datetime.utcnow().isoformat()}
            })
    
    async def start_websocket_server(self, host: str = 'localhost', port: int = 8765):
        """Start WebSocket server."""
        if not WEBSOCKETS_AVAILABLE:
            self.logger.error("WebSockets library not available. Install with: pip install websockets")
            return False
        
        try:
            self.websocket_server = await websockets.serve(
                self.handle_websocket_connection,
                host,
                port
            )
            self.is_running = True
            self.logger.info(f"WebSocket server started on ws://{host}:{port}")
            return True
        
        except Exception as e:
            self.logger.error(f"Failed to start WebSocket server: {e}")
            return False
    
    async def stop_websocket_server(self):
        """Stop WebSocket server."""
        if self.websocket_server:
            self.websocket_server.close()
            await self.websocket_server.wait_closed()
            self.is_running = False
            self.logger.info("WebSocket server stopped")
    
    def get_realtime_stats(self) -> Dict[str, Any]:
        """Get real-time system statistics."""
        return {
            'connections': self.connection_manager.get_connection_stats(),
            'notifications_sent': len(self.notification_manager.notification_history),
            'active_metrics': len(self.metrics_manager.current_metrics),
            'server_running': self.is_running,
            'uptime_seconds': time.time() - getattr(self, '_start_time', time.time())
        }

# Global instance
realtime_manager = RealtimeManager()
