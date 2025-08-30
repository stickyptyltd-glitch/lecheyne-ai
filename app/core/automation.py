# app/core/automation.py
"""
Advanced automation features for domain reseller application.
Implements automated trading, bidding, and portfolio rebalancing.
"""

import logging
import time
import threading
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict
from enum import Enum
import json
import statistics
from concurrent.futures import ThreadPoolExecutor
import queue

class AutomationTrigger(Enum):
    """Automation trigger types."""
    PRICE_THRESHOLD = "price_threshold"
    TIME_BASED = "time_based"
    MARKET_CONDITION = "market_condition"
    PORTFOLIO_BALANCE = "portfolio_balance"
    RISK_LEVEL = "risk_level"
    ROI_TARGET = "roi_target"

class AutomationAction(Enum):
    """Automation action types."""
    BUY_DOMAIN = "buy_domain"
    SELL_DOMAIN = "sell_domain"
    ADJUST_PRICE = "adjust_price"
    REBALANCE_PORTFOLIO = "rebalance_portfolio"
    SEND_ALERT = "send_alert"
    UPDATE_LISTING = "update_listing"

class AutomationStatus(Enum):
    """Automation rule status."""
    ACTIVE = "active"
    PAUSED = "paused"
    DISABLED = "disabled"
    COMPLETED = "completed"

@dataclass
class AutomationRule:
    """Automation rule definition."""
    rule_id: str
    name: str
    description: str
    trigger: AutomationTrigger
    action: AutomationAction
    conditions: Dict[str, Any]
    parameters: Dict[str, Any]
    status: AutomationStatus
    created_at: datetime
    last_executed: Optional[datetime] = None
    execution_count: int = 0
    max_executions: Optional[int] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'rule_id': self.rule_id,
            'name': self.name,
            'description': self.description,
            'trigger': self.trigger.value,
            'action': self.action.value,
            'conditions': self.conditions,
            'parameters': self.parameters,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'last_executed': self.last_executed.isoformat() if self.last_executed else None,
            'execution_count': self.execution_count,
            'max_executions': self.max_executions
        }

@dataclass
class AutomationExecution:
    """Automation execution record."""
    execution_id: str
    rule_id: str
    executed_at: datetime
    success: bool
    result: Dict[str, Any]
    error_message: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'execution_id': self.execution_id,
            'rule_id': self.rule_id,
            'executed_at': self.executed_at.isoformat(),
            'success': self.success,
            'result': self.result,
            'error_message': self.error_message
        }

class AutomatedTrader:
    """Automated domain trading system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger('automation.trader')
        self.active_trades = {}
        self.trade_history = []
        
    def create_buy_order(self, domain: str, max_price: float, conditions: Dict[str, Any]) -> Dict[str, Any]:
        """Create automated buy order for a domain."""
        order_id = f"buy_{int(time.time())}_{hash(domain) % 10000}"
        
        buy_order = {
            'order_id': order_id,
            'type': 'buy',
            'domain': domain,
            'max_price': max_price,
            'conditions': conditions,
            'status': 'active',
            'created_at': datetime.utcnow().isoformat(),
            'attempts': 0,
            'max_attempts': conditions.get('max_attempts', 5)
        }
        
        self.active_trades[order_id] = buy_order
        
        self.logger.info(f"Created buy order {order_id} for {domain} at max ${max_price}")
        
        return {
            'success': True,
            'order_id': order_id,
            'message': f'Buy order created for {domain}'
        }
    
    def create_sell_order(self, domain: str, min_price: float, conditions: Dict[str, Any]) -> Dict[str, Any]:
        """Create automated sell order for a domain."""
        order_id = f"sell_{int(time.time())}_{hash(domain) % 10000}"
        
        sell_order = {
            'order_id': order_id,
            'type': 'sell',
            'domain': domain,
            'min_price': min_price,
            'conditions': conditions,
            'status': 'active',
            'created_at': datetime.utcnow().isoformat(),
            'attempts': 0,
            'max_attempts': conditions.get('max_attempts', 10)
        }
        
        self.active_trades[order_id] = sell_order
        
        self.logger.info(f"Created sell order {order_id} for {domain} at min ${min_price}")
        
        return {
            'success': True,
            'order_id': order_id,
            'message': f'Sell order created for {domain}'
        }
    
    def execute_buy_order(self, order_id: str, current_price: float) -> Dict[str, Any]:
        """Execute buy order if conditions are met."""
        if order_id not in self.active_trades:
            return {'success': False, 'error': 'Order not found'}
        
        order = self.active_trades[order_id]
        
        if order['type'] != 'buy':
            return {'success': False, 'error': 'Not a buy order'}
        
        if current_price <= order['max_price']:
            # Execute purchase (mock implementation)
            execution_result = {
                'domain': order['domain'],
                'purchase_price': current_price,
                'executed_at': datetime.utcnow().isoformat(),
                'order_id': order_id
            }
            
            # Move to history
            order['status'] = 'completed'
            order['execution_result'] = execution_result
            self.trade_history.append(order)
            del self.active_trades[order_id]
            
            self.logger.info(f"Executed buy order {order_id} for {order['domain']} at ${current_price}")
            
            return {
                'success': True,
                'execution_result': execution_result,
                'message': f"Successfully purchased {order['domain']} for ${current_price}"
            }
        else:
            order['attempts'] += 1
            return {
                'success': False,
                'message': f"Price ${current_price} exceeds max ${order['max_price']}"
            }
    
    def execute_sell_order(self, order_id: str, current_offer: float) -> Dict[str, Any]:
        """Execute sell order if conditions are met."""
        if order_id not in self.active_trades:
            return {'success': False, 'error': 'Order not found'}
        
        order = self.active_trades[order_id]
        
        if order['type'] != 'sell':
            return {'success': False, 'error': 'Not a sell order'}
        
        if current_offer >= order['min_price']:
            # Execute sale (mock implementation)
            execution_result = {
                'domain': order['domain'],
                'sale_price': current_offer,
                'executed_at': datetime.utcnow().isoformat(),
                'order_id': order_id
            }
            
            # Move to history
            order['status'] = 'completed'
            order['execution_result'] = execution_result
            self.trade_history.append(order)
            del self.active_trades[order_id]
            
            self.logger.info(f"Executed sell order {order_id} for {order['domain']} at ${current_offer}")
            
            return {
                'success': True,
                'execution_result': execution_result,
                'message': f"Successfully sold {order['domain']} for ${current_offer}"
            }
        else:
            order['attempts'] += 1
            return {
                'success': False,
                'message': f"Offer ${current_offer} below min ${order['min_price']}"
            }
    
    def get_active_orders(self) -> List[Dict[str, Any]]:
        """Get all active trading orders."""
        return list(self.active_trades.values())
    
    def cancel_order(self, order_id: str) -> Dict[str, Any]:
        """Cancel an active trading order."""
        if order_id not in self.active_trades:
            return {'success': False, 'error': 'Order not found'}
        
        order = self.active_trades[order_id]
        order['status'] = 'cancelled'
        order['cancelled_at'] = datetime.utcnow().isoformat()
        
        self.trade_history.append(order)
        del self.active_trades[order_id]
        
        return {
            'success': True,
            'message': f"Order {order_id} cancelled"
        }

class PortfolioRebalancer:
    """Automated portfolio rebalancing system."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger('automation.rebalancer')
    
    def analyze_portfolio_balance(self, portfolio_data: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Analyze current portfolio balance and suggest rebalancing."""
        if not portfolio_data:
            return {'balanced': True, 'recommendations': []}
        
        # Analyze by niche
        niche_distribution = {}
        total_value = 0
        
        for domain in portfolio_data:
            niche = domain.get('niche', 'Unknown')
            value = domain.get('current_value', domain.get('purchase_price', 0))
            
            if niche not in niche_distribution:
                niche_distribution[niche] = {'count': 0, 'value': 0}
            
            niche_distribution[niche]['count'] += 1
            niche_distribution[niche]['value'] += value
            total_value += value
        
        # Calculate percentages
        for niche in niche_distribution:
            niche_distribution[niche]['percentage'] = (
                niche_distribution[niche]['value'] / total_value * 100
            ) if total_value > 0 else 0
        
        # Check for imbalances
        recommendations = []
        target_max_percentage = self.config.get('max_niche_percentage', 40)
        target_min_percentage = self.config.get('min_niche_percentage', 5)
        
        for niche, data in niche_distribution.items():
            if data['percentage'] > target_max_percentage:
                recommendations.append({
                    'type': 'reduce_exposure',
                    'niche': niche,
                    'current_percentage': data['percentage'],
                    'target_percentage': target_max_percentage,
                    'action': f'Consider selling some {niche} domains'
                })
            elif data['percentage'] < target_min_percentage and data['count'] > 0:
                recommendations.append({
                    'type': 'increase_exposure',
                    'niche': niche,
                    'current_percentage': data['percentage'],
                    'target_percentage': target_min_percentage,
                    'action': f'Consider acquiring more {niche} domains'
                })
        
        # Analyze risk distribution
        risk_distribution = {'LOW': 0, 'MEDIUM': 0, 'HIGH': 0}
        for domain in portfolio_data:
            risk_level = domain.get('risk_level', 'MEDIUM').upper()
            if risk_level in risk_distribution:
                risk_distribution[risk_level] += 1
        
        total_domains = len(portfolio_data)
        high_risk_percentage = (risk_distribution['HIGH'] / total_domains * 100) if total_domains > 0 else 0
        
        if high_risk_percentage > 30:  # More than 30% high risk
            recommendations.append({
                'type': 'reduce_risk',
                'current_high_risk_percentage': high_risk_percentage,
                'action': 'Consider reducing high-risk domain exposure'
            })
        
        return {
            'balanced': len(recommendations) == 0,
            'niche_distribution': niche_distribution,
            'risk_distribution': risk_distribution,
            'recommendations': recommendations,
            'analysis_date': datetime.utcnow().isoformat()
        }
    
    def create_rebalancing_plan(self, portfolio_data: List[Dict[str, Any]], 
                              target_allocation: Dict[str, float]) -> Dict[str, Any]:
        """Create automated rebalancing plan."""
        current_analysis = self.analyze_portfolio_balance(portfolio_data)
        
        rebalancing_actions = []
        
        # Compare current vs target allocation
        current_distribution = current_analysis['niche_distribution']
        
        for target_niche, target_percentage in target_allocation.items():
            current_percentage = current_distribution.get(target_niche, {}).get('percentage', 0)
            
            if abs(current_percentage - target_percentage) > 5:  # 5% threshold
                if current_percentage > target_percentage:
                    # Need to reduce exposure
                    domains_to_sell = self._select_domains_to_sell(portfolio_data, target_niche)
                    rebalancing_actions.append({
                        'action': 'sell',
                        'niche': target_niche,
                        'current_percentage': current_percentage,
                        'target_percentage': target_percentage,
                        'domains': domains_to_sell
                    })
                else:
                    # Need to increase exposure
                    rebalancing_actions.append({
                        'action': 'buy',
                        'niche': target_niche,
                        'current_percentage': current_percentage,
                        'target_percentage': target_percentage,
                        'budget_needed': self._calculate_budget_needed(
                            portfolio_data, target_niche, target_percentage
                        )
                    })
        
        return {
            'rebalancing_needed': len(rebalancing_actions) > 0,
            'actions': rebalancing_actions,
            'estimated_timeline': '2-4 weeks',
            'created_at': datetime.utcnow().isoformat()
        }
    
    def _select_domains_to_sell(self, portfolio_data: List[Dict[str, Any]], niche: str) -> List[Dict[str, Any]]:
        """Select domains to sell for rebalancing."""
        niche_domains = [d for d in portfolio_data if d.get('niche') == niche]
        
        # Sort by performance (worst performing first)
        niche_domains.sort(key=lambda x: x.get('roi_percentage', 0))
        
        # Select bottom 20% or at least 1 domain
        num_to_sell = max(1, len(niche_domains) // 5)
        
        return niche_domains[:num_to_sell]
    
    def _calculate_budget_needed(self, portfolio_data: List[Dict[str, Any]], 
                               niche: str, target_percentage: float) -> float:
        """Calculate budget needed to reach target allocation."""
        total_value = sum(d.get('current_value', d.get('purchase_price', 0)) for d in portfolio_data)
        target_value = total_value * (target_percentage / 100)
        current_value = sum(
            d.get('current_value', d.get('purchase_price', 0)) 
            for d in portfolio_data 
            if d.get('niche') == niche
        )
        
        return max(0, target_value - current_value)

class AutomationEngine:
    """Main automation engine that orchestrates all automation features."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.rules = {}
        self.executions = []
        self.trader = AutomatedTrader(config)
        self.rebalancer = PortfolioRebalancer(config)
        self.logger = logging.getLogger('automation.engine')
        
        # Background processing
        self.is_running = False
        self.executor = ThreadPoolExecutor(max_workers=4)
        self.task_queue = queue.Queue()
    
    def start(self):
        """Start automation engine."""
        if self.is_running:
            return
        
        self.is_running = True
        self._start_background_processor()
        self.logger.info("Automation engine started")
    
    def stop(self):
        """Stop automation engine."""
        self.is_running = False
        self.executor.shutdown(wait=True)
        self.logger.info("Automation engine stopped")
    
    def create_rule(self, rule: AutomationRule) -> str:
        """Create new automation rule."""
        self.rules[rule.rule_id] = rule
        self.logger.info(f"Created automation rule: {rule.name}")
        return rule.rule_id
    
    def execute_rule(self, rule_id: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute automation rule."""
        if rule_id not in self.rules:
            return {'success': False, 'error': 'Rule not found'}
        
        rule = self.rules[rule_id]
        
        if rule.status != AutomationStatus.ACTIVE:
            return {'success': False, 'error': 'Rule not active'}
        
        # Check if rule has reached max executions
        if rule.max_executions and rule.execution_count >= rule.max_executions:
            rule.status = AutomationStatus.COMPLETED
            return {'success': False, 'error': 'Rule execution limit reached'}
        
        try:
            # Execute based on action type
            result = self._execute_action(rule, context)
            
            # Update rule
            rule.last_executed = datetime.utcnow()
            rule.execution_count += 1
            
            # Record execution
            execution = AutomationExecution(
                execution_id=f"exec_{int(time.time())}_{rule_id}",
                rule_id=rule_id,
                executed_at=datetime.utcnow(),
                success=result.get('success', False),
                result=result
            )
            
            self.executions.append(execution)
            
            self.logger.info(f"Executed rule {rule.name}: {result}")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Rule execution failed: {e}")
            
            execution = AutomationExecution(
                execution_id=f"exec_{int(time.time())}_{rule_id}",
                rule_id=rule_id,
                executed_at=datetime.utcnow(),
                success=False,
                result={},
                error_message=str(e)
            )
            
            self.executions.append(execution)
            
            return {'success': False, 'error': str(e)}
    
    def _execute_action(self, rule: AutomationRule, context: Dict[str, Any]) -> Dict[str, Any]:
        """Execute specific automation action."""
        action = rule.action
        params = rule.parameters
        
        if action == AutomationAction.BUY_DOMAIN:
            return self.trader.create_buy_order(
                params['domain'],
                params['max_price'],
                params.get('conditions', {})
            )
        
        elif action == AutomationAction.SELL_DOMAIN:
            return self.trader.create_sell_order(
                params['domain'],
                params['min_price'],
                params.get('conditions', {})
            )
        
        elif action == AutomationAction.REBALANCE_PORTFOLIO:
            portfolio_data = context.get('portfolio_data', [])
            target_allocation = params.get('target_allocation', {})
            
            plan = self.rebalancer.create_rebalancing_plan(portfolio_data, target_allocation)
            
            return {
                'success': True,
                'rebalancing_plan': plan,
                'message': 'Rebalancing plan created'
            }
        
        elif action == AutomationAction.SEND_ALERT:
            # Mock alert sending
            return {
                'success': True,
                'alert_sent': True,
                'message': params.get('message', 'Automation alert triggered')
            }
        
        else:
            return {
                'success': False,
                'error': f'Unknown action: {action.value}'
            }
    
    def _start_background_processor(self):
        """Start background task processor."""
        def process_tasks():
            while self.is_running:
                try:
                    # Process automation rules periodically
                    for rule_id, rule in self.rules.items():
                        if rule.status == AutomationStatus.ACTIVE:
                            # Check if rule should be executed based on trigger
                            if self._should_execute_rule(rule):
                                self.task_queue.put(('execute_rule', rule_id, {}))
                    
                    # Process queued tasks
                    try:
                        task = self.task_queue.get(timeout=1)
                        if task[0] == 'execute_rule':
                            self.execute_rule(task[1], task[2])
                    except queue.Empty:
                        pass
                    
                    time.sleep(10)  # Check every 10 seconds
                    
                except Exception as e:
                    self.logger.error(f"Background processor error: {e}")
                    time.sleep(30)
        
        thread = threading.Thread(target=process_tasks, daemon=True)
        thread.start()
    
    def _should_execute_rule(self, rule: AutomationRule) -> bool:
        """Check if rule should be executed based on trigger."""
        # Simple time-based trigger check
        if rule.trigger == AutomationTrigger.TIME_BASED:
            if rule.last_executed is None:
                return True
            
            interval_minutes = rule.conditions.get('interval_minutes', 60)
            next_execution = rule.last_executed + timedelta(minutes=interval_minutes)
            
            return datetime.utcnow() >= next_execution
        
        # Other triggers would require market data, portfolio data, etc.
        return False
    
    def get_automation_stats(self) -> Dict[str, Any]:
        """Get automation engine statistics."""
        active_rules = len([r for r in self.rules.values() if r.status == AutomationStatus.ACTIVE])
        total_executions = len(self.executions)
        successful_executions = len([e for e in self.executions if e.success])
        
        return {
            'engine_running': self.is_running,
            'total_rules': len(self.rules),
            'active_rules': active_rules,
            'total_executions': total_executions,
            'successful_executions': successful_executions,
            'success_rate': (successful_executions / total_executions * 100) if total_executions > 0 else 0,
            'active_trades': len(self.trader.active_trades),
            'trade_history': len(self.trader.trade_history)
        }

# Global automation engine instance
automation_engine = AutomationEngine()

class IntelligentBiddingAgent:
    """Intelligent bidding agent for domain auctions with ML-based strategies."""

    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.logger = logging.getLogger('automation.bidding')
        self.bidding_history = []
        self.market_analysis_cache = {}

        # Bidding strategy parameters
        self.max_bid_percentage = config.get('max_bid_percentage', 0.8)  # 80% of estimated value
        self.bid_increment_strategy = config.get('bid_increment_strategy', 'conservative')
        self.last_minute_bidding = config.get('last_minute_bidding', True)

    def analyze_auction_opportunity(self, domain: str, auction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze auction opportunity and determine bidding strategy."""
        # Extract auction details
        current_bid = auction_data.get('current_bid', 0)
        auction_end_time = auction_data.get('end_time')
        bid_count = auction_data.get('bid_count', 0)
        reserve_price = auction_data.get('reserve_price', 0)

        # Estimate domain value
        estimated_value = self._estimate_domain_value(domain, auction_data)

        # Calculate maximum bid
        max_bid = estimated_value * self.max_bid_percentage

        # Analyze competition
        competition_analysis = self._analyze_competition(auction_data)

        # Determine bidding strategy
        strategy = self._determine_bidding_strategy(
            domain, current_bid, max_bid, competition_analysis, auction_end_time
        )

        return {
            'domain': domain,
            'estimated_value': estimated_value,
            'max_bid': max_bid,
            'current_bid': current_bid,
            'recommended_bid': strategy['recommended_bid'],
            'bidding_strategy': strategy['strategy'],
            'confidence_score': strategy['confidence'],
            'competition_level': competition_analysis['level'],
            'win_probability': self._calculate_win_probability(current_bid, max_bid, competition_analysis),
            'analysis_timestamp': datetime.utcnow().isoformat()
        }

    def execute_intelligent_bid(self, domain: str, auction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute intelligent bid based on analysis and strategy."""
        analysis = self.analyze_auction_opportunity(domain, auction_data)

        if analysis['recommended_bid'] <= 0:
            return {
                'success': False,
                'reason': 'No bid recommended based on analysis',
                'analysis': analysis
            }

        # Execute bid (mock implementation)
        bid_result = self._place_bid(domain, analysis['recommended_bid'], auction_data)

        # Record bidding history
        self._record_bidding_activity(domain, analysis, bid_result)

        return {
            'success': bid_result['success'],
            'bid_amount': analysis['recommended_bid'],
            'bid_result': bid_result,
            'analysis': analysis,
            'timestamp': datetime.utcnow().isoformat()
        }

    def _estimate_domain_value(self, domain: str, auction_data: Dict[str, Any]) -> float:
        """Estimate domain value using multiple factors."""
        # Base valuation factors
        domain_length = len(domain.split('.')[0])
        tld = domain.split('.')[-1]

        # Length-based valuation
        if domain_length <= 4:
            length_multiplier = 3.0
        elif domain_length <= 6:
            length_multiplier = 2.0
        elif domain_length <= 8:
            length_multiplier = 1.5
        else:
            length_multiplier = 1.0

        # TLD-based valuation
        tld_multipliers = {
            'com': 2.5,
            'net': 1.5,
            'org': 1.3,
            'io': 2.0,
            'ai': 2.2
        }
        tld_multiplier = tld_multipliers.get(tld, 1.0)

        # Base value calculation
        base_value = 100 * length_multiplier * tld_multiplier

        # Market factors
        market_multiplier = self._get_market_multiplier(domain)

        # SEO factors from auction data
        seo_multiplier = self._calculate_seo_multiplier(auction_data)

        estimated_value = base_value * market_multiplier * seo_multiplier

        return max(estimated_value, 50)  # Minimum value of $50

    def _analyze_competition(self, auction_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze competition level in the auction."""
        bid_count = auction_data.get('bid_count', 0)
        time_remaining = self._calculate_time_remaining(auction_data.get('end_time'))
        current_bid = auction_data.get('current_bid', 0)
        reserve_price = auction_data.get('reserve_price', 0)

        # Competition level based on bid count and time
        if bid_count >= 10:
            competition_level = 'high'
        elif bid_count >= 5:
            competition_level = 'medium'
        else:
            competition_level = 'low'

        # Bidding velocity
        if time_remaining and time_remaining > 0:
            bidding_velocity = bid_count / max(1, (24 - time_remaining))  # bids per hour
        else:
            bidding_velocity = 0

        return {
            'level': competition_level,
            'bid_count': bid_count,
            'bidding_velocity': bidding_velocity,
            'reserve_met': current_bid >= reserve_price if reserve_price > 0 else True,
            'time_remaining_hours': time_remaining
        }

    def _determine_bidding_strategy(self, domain: str, current_bid: float, max_bid: float,
                                  competition: Dict[str, Any], end_time: str) -> Dict[str, Any]:
        """Determine optimal bidding strategy."""
        time_remaining = self._calculate_time_remaining(end_time)

        if current_bid >= max_bid:
            return {
                'strategy': 'no_bid',
                'recommended_bid': 0,
                'confidence': 0.9,
                'reason': 'Current bid exceeds maximum bid threshold'
            }

        # Strategy based on competition and time
        if competition['level'] == 'high' and time_remaining and time_remaining < 1:
            # High competition, less than 1 hour remaining - aggressive strategy
            recommended_bid = min(max_bid, current_bid * 1.2)
            strategy = 'aggressive_last_minute'
            confidence = 0.7
        elif competition['level'] == 'low' and time_remaining and time_remaining > 12:
            # Low competition, plenty of time - conservative strategy
            recommended_bid = min(max_bid, current_bid * 1.05)
            strategy = 'conservative_early'
            confidence = 0.8
        else:
            # Medium competition or time - balanced strategy
            recommended_bid = min(max_bid, current_bid * 1.1)
            strategy = 'balanced'
            confidence = 0.75

        return {
            'strategy': strategy,
            'recommended_bid': recommended_bid,
            'confidence': confidence,
            'reason': f'Strategy based on {competition["level"]} competition and {time_remaining:.1f}h remaining'
        }
