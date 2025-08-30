# app/core/monitoring.py
"""
Advanced monitoring and alerting system for domain reseller application.
Provides comprehensive system monitoring, custom alerts, and performance tracking.
"""

import logging
import time
import threading
import psutil
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
from collections import deque, defaultdict
import statistics
import queue

class AlertSeverity(Enum):
    """Alert severity levels."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"

class MetricType(Enum):
    """System metric types."""
    CPU_USAGE = "cpu_usage"
    MEMORY_USAGE = "memory_usage"
    DISK_USAGE = "disk_usage"
    NETWORK_IO = "network_io"
    DATABASE_CONNECTIONS = "database_connections"
    API_RESPONSE_TIME = "api_response_time"
    ERROR_RATE = "error_rate"
    ACTIVE_USERS = "active_users"
    PORTFOLIO_VALUE = "portfolio_value"
    DOMAIN_COUNT = "domain_count"

class AlertCondition(Enum):
    """Alert condition types."""
    GREATER_THAN = "greater_than"
    LESS_THAN = "less_than"
    EQUALS = "equals"
    CHANGE_PERCENTAGE = "change_percentage"
    TREND_UP = "trend_up"
    TREND_DOWN = "trend_down"

@dataclass
class SystemMetric:
    """System metric data structure."""
    metric_type: MetricType
    value: float
    unit: str
    timestamp: datetime
    tags: Dict[str, str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'metric_type': self.metric_type.value,
            'value': self.value,
            'unit': self.unit,
            'timestamp': self.timestamp.isoformat(),
            'tags': self.tags or {}
        }

@dataclass
class Alert:
    """Alert data structure."""
    alert_id: str
    name: str
    description: str
    metric_type: MetricType
    condition: AlertCondition
    threshold: float
    severity: AlertSeverity
    is_active: bool
    created_at: datetime
    last_triggered: Optional[datetime] = None
    trigger_count: int = 0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'alert_id': self.alert_id,
            'name': self.name,
            'description': self.description,
            'metric_type': self.metric_type.value,
            'condition': self.condition.value,
            'threshold': self.threshold,
            'severity': self.severity.value,
            'is_active': self.is_active,
            'created_at': self.created_at.isoformat(),
            'last_triggered': self.last_triggered.isoformat() if self.last_triggered else None,
            'trigger_count': self.trigger_count
        }

@dataclass
class AlertEvent:
    """Alert event data structure."""
    event_id: str
    alert_id: str
    metric_value: float
    threshold: float
    severity: AlertSeverity
    message: str
    triggered_at: datetime
    resolved_at: Optional[datetime] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'event_id': self.event_id,
            'alert_id': self.alert_id,
            'metric_value': self.metric_value,
            'threshold': self.threshold,
            'severity': self.severity.value,
            'message': self.message,
            'triggered_at': self.triggered_at.isoformat(),
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None
        }

class SystemMonitor:
    """System performance monitoring."""
    
    def __init__(self, collection_interval: int = 30):
        self.collection_interval = collection_interval
        self.metrics_history = defaultdict(lambda: deque(maxlen=1000))
        self.is_running = False
        self.logger = logging.getLogger('monitoring.system')
        
    def start_monitoring(self):
        """Start system monitoring."""
        if self.is_running:
            return
        
        self.is_running = True
        self._start_collection_thread()
        self.logger.info("System monitoring started")
    
    def stop_monitoring(self):
        """Stop system monitoring."""
        self.is_running = False
        self.logger.info("System monitoring stopped")
    
    def _start_collection_thread(self):
        """Start background thread for metric collection."""
        def collect_metrics():
            while self.is_running:
                try:
                    self._collect_system_metrics()
                    time.sleep(self.collection_interval)
                except Exception as e:
                    self.logger.error(f"Metric collection error: {e}")
                    time.sleep(60)  # Wait longer on error
        
        thread = threading.Thread(target=collect_metrics, daemon=True)
        thread.start()
    
    def _collect_system_metrics(self):
        """Collect system performance metrics."""
        timestamp = datetime.utcnow()
        
        # CPU Usage
        cpu_percent = psutil.cpu_percent(interval=1)
        cpu_metric = SystemMetric(
            metric_type=MetricType.CPU_USAGE,
            value=cpu_percent,
            unit="percent",
            timestamp=timestamp
        )
        self.metrics_history[MetricType.CPU_USAGE].append(cpu_metric)
        
        # Memory Usage
        memory = psutil.virtual_memory()
        memory_metric = SystemMetric(
            metric_type=MetricType.MEMORY_USAGE,
            value=memory.percent,
            unit="percent",
            timestamp=timestamp
        )
        self.metrics_history[MetricType.MEMORY_USAGE].append(memory_metric)
        
        # Disk Usage
        disk = psutil.disk_usage('/')
        disk_percent = (disk.used / disk.total) * 100
        disk_metric = SystemMetric(
            metric_type=MetricType.DISK_USAGE,
            value=disk_percent,
            unit="percent",
            timestamp=timestamp
        )
        self.metrics_history[MetricType.DISK_USAGE].append(disk_metric)
        
        # Network I/O
        network = psutil.net_io_counters()
        network_metric = SystemMetric(
            metric_type=MetricType.NETWORK_IO,
            value=network.bytes_sent + network.bytes_recv,
            unit="bytes",
            timestamp=timestamp,
            tags={'sent': str(network.bytes_sent), 'received': str(network.bytes_recv)}
        )
        self.metrics_history[MetricType.NETWORK_IO].append(network_metric)
    
    def get_current_metrics(self) -> Dict[str, Any]:
        """Get current system metrics."""
        current_metrics = {}
        
        for metric_type, history in self.metrics_history.items():
            if history:
                latest_metric = history[-1]
                current_metrics[metric_type.value] = latest_metric.to_dict()
        
        return current_metrics
    
    def get_metric_history(self, metric_type: MetricType, hours: int = 24) -> List[Dict[str, Any]]:
        """Get metric history for specified time period."""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        history = self.metrics_history.get(metric_type, deque())
        filtered_history = [
            metric for metric in history
            if metric.timestamp >= cutoff_time
        ]
        
        return [metric.to_dict() for metric in filtered_history]
    
    def get_metric_statistics(self, metric_type: MetricType, hours: int = 24) -> Dict[str, Any]:
        """Get statistical analysis of metrics."""
        history = self.get_metric_history(metric_type, hours)
        
        if not history:
            return {'error': 'No data available'}
        
        values = [metric['value'] for metric in history]
        
        return {
            'count': len(values),
            'min': min(values),
            'max': max(values),
            'mean': statistics.mean(values),
            'median': statistics.median(values),
            'std_dev': statistics.stdev(values) if len(values) > 1 else 0,
            'latest': values[-1],
            'trend': 'up' if len(values) > 1 and values[-1] > values[0] else 'down'
        }

class AlertManager:
    """Alert management and notification system."""
    
    def __init__(self, system_monitor: SystemMonitor):
        self.system_monitor = system_monitor
        self.alerts = {}
        self.alert_events = deque(maxlen=1000)
        self.notification_handlers = []
        self.logger = logging.getLogger('monitoring.alerts')
        
        # Start alert checking
        self.is_running = False
        self._start_alert_checking()
    
    def create_alert(self, name: str, description: str, metric_type: MetricType,
                    condition: AlertCondition, threshold: float,
                    severity: AlertSeverity = AlertSeverity.WARNING) -> str:
        """Create a new alert rule."""
        alert_id = f"alert_{int(time.time())}_{hash(name) % 10000}"
        
        alert = Alert(
            alert_id=alert_id,
            name=name,
            description=description,
            metric_type=metric_type,
            condition=condition,
            threshold=threshold,
            severity=severity,
            is_active=True,
            created_at=datetime.utcnow()
        )
        
        self.alerts[alert_id] = alert
        
        self.logger.info(f"Created alert: {name}")
        
        return alert_id
    
    def _start_alert_checking(self):
        """Start background alert checking."""
        if self.is_running:
            return
        
        self.is_running = True
        
        def check_alerts():
            while self.is_running:
                try:
                    self._check_all_alerts()
                    time.sleep(30)  # Check every 30 seconds
                except Exception as e:
                    self.logger.error(f"Alert checking error: {e}")
                    time.sleep(60)
        
        thread = threading.Thread(target=check_alerts, daemon=True)
        thread.start()
    
    def _check_all_alerts(self):
        """Check all active alerts."""
        current_metrics = self.system_monitor.get_current_metrics()
        
        for alert in self.alerts.values():
            if not alert.is_active:
                continue
            
            metric_data = current_metrics.get(alert.metric_type.value)
            if not metric_data:
                continue
            
            metric_value = metric_data['value']
            
            if self._should_trigger_alert(alert, metric_value):
                self._trigger_alert(alert, metric_value)
    
    def _should_trigger_alert(self, alert: Alert, metric_value: float) -> bool:
        """Check if alert should be triggered."""
        condition = alert.condition
        threshold = alert.threshold
        
        if condition == AlertCondition.GREATER_THAN:
            return metric_value > threshold
        elif condition == AlertCondition.LESS_THAN:
            return metric_value < threshold
        elif condition == AlertCondition.EQUALS:
            return abs(metric_value - threshold) < 0.01  # Small tolerance for float comparison
        elif condition == AlertCondition.CHANGE_PERCENTAGE:
            # Check percentage change from previous value
            history = self.system_monitor.get_metric_history(alert.metric_type, hours=1)
            if len(history) < 2:
                return False
            
            previous_value = history[-2]['value']
            change_percent = abs((metric_value - previous_value) / previous_value * 100)
            return change_percent > threshold
        
        return False
    
    def _trigger_alert(self, alert: Alert, metric_value: float):
        """Trigger an alert."""
        event_id = f"event_{int(time.time())}_{alert.alert_id}"
        
        alert_event = AlertEvent(
            event_id=event_id,
            alert_id=alert.alert_id,
            metric_value=metric_value,
            threshold=alert.threshold,
            severity=alert.severity,
            message=f"{alert.name}: {alert.metric_type.value} is {metric_value} (threshold: {alert.threshold})",
            triggered_at=datetime.utcnow()
        )
        
        self.alert_events.append(alert_event)
        
        # Update alert
        alert.last_triggered = datetime.utcnow()
        alert.trigger_count += 1
        
        # Send notifications
        self._send_notifications(alert_event)
        
        self.logger.warning(f"Alert triggered: {alert.name} - {alert_event.message}")
    
    def _send_notifications(self, alert_event: AlertEvent):
        """Send alert notifications."""
        for handler in self.notification_handlers:
            try:
                handler(alert_event)
            except Exception as e:
                self.logger.error(f"Notification handler error: {e}")
    
    def add_notification_handler(self, handler: Callable[[AlertEvent], None]):
        """Add notification handler."""
        self.notification_handlers.append(handler)
    
    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get all active alerts."""
        return [alert.to_dict() for alert in self.alerts.values() if alert.is_active]
    
    def get_recent_events(self, hours: int = 24) -> List[Dict[str, Any]]:
        """Get recent alert events."""
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        recent_events = [
            event for event in self.alert_events
            if event.triggered_at >= cutoff_time
        ]
        
        return [event.to_dict() for event in recent_events]
    
    def resolve_alert_event(self, event_id: str) -> bool:
        """Mark alert event as resolved."""
        for event in self.alert_events:
            if event.event_id == event_id:
                event.resolved_at = datetime.utcnow()
                return True
        return False

class ApplicationMonitor:
    """Application-specific monitoring."""
    
    def __init__(self):
        self.app_metrics = defaultdict(lambda: deque(maxlen=500))
        self.logger = logging.getLogger('monitoring.application')
    
    def record_api_response_time(self, endpoint: str, response_time: float):
        """Record API response time."""
        metric = SystemMetric(
            metric_type=MetricType.API_RESPONSE_TIME,
            value=response_time,
            unit="milliseconds",
            timestamp=datetime.utcnow(),
            tags={'endpoint': endpoint}
        )
        
        self.app_metrics[f"api_response_{endpoint}"].append(metric)
    
    def record_error_rate(self, error_count: int, total_requests: int):
        """Record error rate."""
        error_rate = (error_count / total_requests * 100) if total_requests > 0 else 0
        
        metric = SystemMetric(
            metric_type=MetricType.ERROR_RATE,
            value=error_rate,
            unit="percent",
            timestamp=datetime.utcnow()
        )
        
        self.app_metrics[MetricType.ERROR_RATE].append(metric)
    
    def record_active_users(self, user_count: int):
        """Record active user count."""
        metric = SystemMetric(
            metric_type=MetricType.ACTIVE_USERS,
            value=user_count,
            unit="count",
            timestamp=datetime.utcnow()
        )
        
        self.app_metrics[MetricType.ACTIVE_USERS].append(metric)
    
    def record_portfolio_metrics(self, total_value: float, domain_count: int):
        """Record portfolio metrics."""
        value_metric = SystemMetric(
            metric_type=MetricType.PORTFOLIO_VALUE,
            value=total_value,
            unit="USD",
            timestamp=datetime.utcnow()
        )
        
        count_metric = SystemMetric(
            metric_type=MetricType.DOMAIN_COUNT,
            value=domain_count,
            unit="count",
            timestamp=datetime.utcnow()
        )
        
        self.app_metrics[MetricType.PORTFOLIO_VALUE].append(value_metric)
        self.app_metrics[MetricType.DOMAIN_COUNT].append(count_metric)
    
    def get_application_health(self) -> Dict[str, Any]:
        """Get overall application health status."""
        health_status = {
            'status': 'healthy',
            'checks': {},
            'timestamp': datetime.utcnow().isoformat()
        }
        
        # Check API response times
        api_metrics = [m for m in self.app_metrics.keys() if str(m).startswith('api_response_')]
        if api_metrics:
            recent_responses = []
            for metric_key in api_metrics:
                recent_metrics = list(self.app_metrics[metric_key])[-10:]  # Last 10 requests
                recent_responses.extend([m.value for m in recent_metrics])
            
            if recent_responses:
                avg_response_time = statistics.mean(recent_responses)
                health_status['checks']['api_response_time'] = {
                    'status': 'healthy' if avg_response_time < 1000 else 'degraded',
                    'average_ms': avg_response_time
                }
        
        # Check error rate
        error_metrics = list(self.app_metrics[MetricType.ERROR_RATE])
        if error_metrics:
            recent_error_rate = error_metrics[-1].value
            health_status['checks']['error_rate'] = {
                'status': 'healthy' if recent_error_rate < 5 else 'unhealthy',
                'rate_percent': recent_error_rate
            }
        
        # Determine overall status
        check_statuses = [check['status'] for check in health_status['checks'].values()]
        if 'unhealthy' in check_statuses:
            health_status['status'] = 'unhealthy'
        elif 'degraded' in check_statuses:
            health_status['status'] = 'degraded'
        
        return health_status

class MonitoringManager:
    """Main monitoring system manager."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.system_monitor = SystemMonitor(
            collection_interval=self.config.get('collection_interval', 30)
        )
        self.alert_manager = AlertManager(self.system_monitor)
        self.app_monitor = ApplicationMonitor()
        self.logger = logging.getLogger('monitoring.manager')
        
        # Setup default alerts
        self._setup_default_alerts()
    
    def start(self):
        """Start monitoring system."""
        self.system_monitor.start_monitoring()
        self.logger.info("Monitoring system started")
    
    def stop(self):
        """Stop monitoring system."""
        self.system_monitor.stop_monitoring()
        self.alert_manager.is_running = False
        self.logger.info("Monitoring system stopped")
    
    def _setup_default_alerts(self):
        """Setup default system alerts."""
        # High CPU usage alert
        self.alert_manager.create_alert(
            name="High CPU Usage",
            description="CPU usage exceeds 80%",
            metric_type=MetricType.CPU_USAGE,
            condition=AlertCondition.GREATER_THAN,
            threshold=80.0,
            severity=AlertSeverity.WARNING
        )
        
        # High memory usage alert
        self.alert_manager.create_alert(
            name="High Memory Usage",
            description="Memory usage exceeds 85%",
            metric_type=MetricType.MEMORY_USAGE,
            condition=AlertCondition.GREATER_THAN,
            threshold=85.0,
            severity=AlertSeverity.ERROR
        )
        
        # High disk usage alert
        self.alert_manager.create_alert(
            name="High Disk Usage",
            description="Disk usage exceeds 90%",
            metric_type=MetricType.DISK_USAGE,
            condition=AlertCondition.GREATER_THAN,
            threshold=90.0,
            severity=AlertSeverity.CRITICAL
        )
    
    def get_monitoring_dashboard(self) -> Dict[str, Any]:
        """Get comprehensive monitoring dashboard data."""
        return {
            'system_metrics': self.system_monitor.get_current_metrics(),
            'application_health': self.app_monitor.get_application_health(),
            'active_alerts': self.alert_manager.get_active_alerts(),
            'recent_events': self.alert_manager.get_recent_events(hours=24),
            'monitoring_status': {
                'system_monitor_running': self.system_monitor.is_running,
                'alert_manager_running': self.alert_manager.is_running,
                'total_alerts': len(self.alert_manager.alerts),
                'total_events': len(self.alert_manager.alert_events)
            }
        }

# Global monitoring manager instance
monitoring_manager = MonitoringManager()
