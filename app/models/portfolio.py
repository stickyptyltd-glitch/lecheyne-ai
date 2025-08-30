# app/models/portfolio.py
"""
Enhanced portfolio and domain tracking models for advanced analytics.
"""

from datetime import datetime
from sqlalchemy import Index, CheckConstraint
from . import db

class Portfolio(db.Model):
    """Portfolio model for grouping and tracking domain investments."""
    __tablename__ = "portfolios"
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    
    # Portfolio metrics
    total_investment = db.Column(db.Float, default=0.0)
    total_revenue = db.Column(db.Float, default=0.0)
    target_roi = db.Column(db.Float, default=20.0)  # Target ROI percentage
    risk_tolerance = db.Column(db.String(20), default='MODERATE')  # LOW, MODERATE, HIGH
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    domains = db.relationship('DomainInvestment', backref='portfolio', lazy='dynamic', cascade='all, delete-orphan')
    analytics_snapshots = db.relationship('PortfolioSnapshot', backref='portfolio', lazy='dynamic', cascade='all, delete-orphan')
    
    # Indexes
    __table_args__ = (
        Index('idx_portfolio_user_created', 'user_id', 'created_at'),
        Index('idx_portfolio_performance', 'total_investment', 'total_revenue'),
    )
    
    def calculate_current_roi(self):
        """Calculate current portfolio ROI."""
        if self.total_investment > 0:
            return ((self.total_revenue - self.total_investment) / self.total_investment) * 100
        return 0.0
    
    def get_active_domains_count(self):
        """Get count of active domains in portfolio."""
        return self.domains.filter_by(status='active').count()
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'description': self.description,
            'total_investment': self.total_investment,
            'total_revenue': self.total_revenue,
            'current_roi': self.calculate_current_roi(),
            'target_roi': self.target_roi,
            'risk_tolerance': self.risk_tolerance,
            'active_domains': self.get_active_domains_count(),
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class DomainInvestment(db.Model):
    """Enhanced domain investment tracking with comprehensive metrics."""
    __tablename__ = "domain_investments"
    
    id = db.Column(db.Integer, primary_key=True)
    domain = db.Column(db.String(253), nullable=False, index=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey('portfolios.id'), nullable=False)
    
    # Purchase information
    purchase_price = db.Column(db.Float, nullable=False)
    purchase_date = db.Column(db.DateTime, nullable=False)
    purchase_source = db.Column(db.String(100))  # Where it was bought
    
    # Current status
    status = db.Column(db.String(20), default='active')  # active, listed, sold, expired
    current_value = db.Column(db.Float)
    
    # Sale information
    sale_price = db.Column(db.Float)
    sale_date = db.Column(db.DateTime)
    sale_platform = db.Column(db.String(100))
    
    # SEO metrics
    domain_rating = db.Column(db.Integer)
    domain_authority = db.Column(db.Integer)
    referring_domains = db.Column(db.Integer)
    spam_score = db.Column(db.Float)
    
    # Business metrics
    niche = db.Column(db.String(100))
    business_model = db.Column(db.String(50))  # affiliate, leadgen, saas, ads
    monthly_revenue = db.Column(db.Float, default=0.0)
    
    # Risk assessment
    risk_score = db.Column(db.Float)
    risk_factors = db.Column(db.JSON)  # Store risk breakdown as JSON
    
    # Performance tracking
    roi_percentage = db.Column(db.Float)
    holding_period_days = db.Column(db.Integer)
    performance_grade = db.Column(db.String(5))
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    revenue_records = db.relationship('RevenueRecord', backref='domain_investment', lazy='dynamic', cascade='all, delete-orphan')
    marketing_campaigns = db.relationship('MarketingCampaign', backref='domain_investment', lazy='dynamic', cascade='all, delete-orphan')
    valuation_history = db.relationship('ValuationHistory', backref='domain_investment', lazy='dynamic', cascade='all, delete-orphan')
    
    # Constraints and indexes
    __table_args__ = (
        CheckConstraint('purchase_price > 0', name='check_positive_purchase_price'),
        CheckConstraint('sale_price IS NULL OR sale_price > 0', name='check_positive_sale_price'),
        CheckConstraint('risk_score IS NULL OR (risk_score >= 0 AND risk_score <= 1)', name='check_risk_score_range'),
        Index('idx_domain_portfolio_status', 'portfolio_id', 'status'),
        Index('idx_domain_performance', 'roi_percentage', 'performance_grade'),
        Index('idx_domain_niche_model', 'niche', 'business_model'),
        Index('idx_domain_dates', 'purchase_date', 'sale_date'),
    )
    
    def calculate_roi(self):
        """Calculate current ROI for the domain."""
        current_value = self.sale_price or self.current_value or self.purchase_price
        if self.purchase_price > 0:
            return ((current_value - self.purchase_price) / self.purchase_price) * 100
        return 0.0
    
    def calculate_holding_period(self):
        """Calculate holding period in days."""
        end_date = self.sale_date or datetime.utcnow()
        return (end_date - self.purchase_date).days if self.purchase_date else 0
    
    def update_performance_metrics(self):
        """Update calculated performance metrics."""
        self.roi_percentage = self.calculate_roi()
        self.holding_period_days = self.calculate_holding_period()
        self.performance_grade = self._calculate_performance_grade()
    
    def _calculate_performance_grade(self):
        """Calculate performance grade based on ROI and holding period."""
        if not self.roi_percentage:
            return 'N/A'
        
        # Annualized ROI for fair comparison
        if self.holding_period_days and self.holding_period_days > 0:
            annualized_roi = self.roi_percentage * (365 / self.holding_period_days)
        else:
            annualized_roi = self.roi_percentage
        
        if annualized_roi >= 100:
            return "A+"
        elif annualized_roi >= 50:
            return "A"
        elif annualized_roi >= 25:
            return "B+"
        elif annualized_roi >= 10:
            return "B"
        elif annualized_roi >= 0:
            return "C"
        else:
            return "D"
    
    def to_dict(self):
        return {
            'id': self.id,
            'domain': self.domain,
            'portfolio_id': self.portfolio_id,
            'purchase_price': self.purchase_price,
            'purchase_date': self.purchase_date.isoformat() if self.purchase_date else None,
            'purchase_source': self.purchase_source,
            'status': self.status,
            'current_value': self.current_value,
            'sale_price': self.sale_price,
            'sale_date': self.sale_date.isoformat() if self.sale_date else None,
            'sale_platform': self.sale_platform,
            'domain_rating': self.domain_rating,
            'domain_authority': self.domain_authority,
            'referring_domains': self.referring_domains,
            'spam_score': self.spam_score,
            'niche': self.niche,
            'business_model': self.business_model,
            'monthly_revenue': self.monthly_revenue,
            'risk_score': self.risk_score,
            'risk_factors': self.risk_factors,
            'roi_percentage': self.roi_percentage,
            'holding_period_days': self.holding_period_days,
            'performance_grade': self.performance_grade,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class RevenueRecord(db.Model):
    """Track revenue generated from domain investments."""
    __tablename__ = "revenue_records"
    
    id = db.Column(db.Integer, primary_key=True)
    domain_investment_id = db.Column(db.Integer, db.ForeignKey('domain_investments.id'), nullable=False)
    
    # Revenue details
    amount = db.Column(db.Float, nullable=False)
    revenue_type = db.Column(db.String(50), nullable=False)  # affiliate, ads, leads, sale
    revenue_source = db.Column(db.String(100))  # Specific source/platform
    
    # Date tracking
    revenue_date = db.Column(db.DateTime, nullable=False)
    reporting_period = db.Column(db.String(20))  # monthly, weekly, daily
    
    # Additional metadata
    notes = db.Column(db.Text)
    verified = db.Column(db.Boolean, default=False)
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Constraints and indexes
    __table_args__ = (
        CheckConstraint('amount > 0', name='check_positive_revenue'),
        Index('idx_revenue_domain_date', 'domain_investment_id', 'revenue_date'),
        Index('idx_revenue_type_source', 'revenue_type', 'revenue_source'),
    )
    
    def to_dict(self):
        return {
            'id': self.id,
            'domain_investment_id': self.domain_investment_id,
            'amount': self.amount,
            'revenue_type': self.revenue_type,
            'revenue_source': self.revenue_source,
            'revenue_date': self.revenue_date.isoformat() if self.revenue_date else None,
            'reporting_period': self.reporting_period,
            'notes': self.notes,
            'verified': self.verified,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

class MarketingCampaign(db.Model):
    """Track marketing campaigns for domain investments."""
    __tablename__ = "marketing_campaigns"
    
    id = db.Column(db.Integer, primary_key=True)
    domain_investment_id = db.Column(db.Integer, db.ForeignKey('domain_investments.id'), nullable=False)
    
    # Campaign details
    name = db.Column(db.String(200), nullable=False)
    campaign_type = db.Column(db.String(50), nullable=False)  # seo, ppc, social, email
    platform = db.Column(db.String(100))  # Google, Facebook, etc.
    
    # Budget and performance
    budget = db.Column(db.Float)
    spend = db.Column(db.Float, default=0.0)
    revenue_generated = db.Column(db.Float, default=0.0)
    
    # Metrics
    impressions = db.Column(db.Integer)
    clicks = db.Column(db.Integer)
    conversions = db.Column(db.Integer)
    
    # Campaign period
    start_date = db.Column(db.DateTime, nullable=False)
    end_date = db.Column(db.DateTime)
    status = db.Column(db.String(20), default='active')  # active, paused, completed
    
    # Timestamps
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Constraints and indexes
    __table_args__ = (
        CheckConstraint('budget IS NULL OR budget > 0', name='check_positive_budget'),
        CheckConstraint('spend >= 0', name='check_non_negative_spend'),
        Index('idx_campaign_domain_dates', 'domain_investment_id', 'start_date', 'end_date'),
        Index('idx_campaign_type_status', 'campaign_type', 'status'),
    )
    
    def calculate_roi(self):
        """Calculate campaign ROI."""
        if self.spend > 0:
            return ((self.revenue_generated - self.spend) / self.spend) * 100
        return 0.0
    
    def calculate_ctr(self):
        """Calculate click-through rate."""
        if self.impressions and self.impressions > 0:
            return (self.clicks / self.impressions) * 100
        return 0.0
    
    def calculate_conversion_rate(self):
        """Calculate conversion rate."""
        if self.clicks and self.clicks > 0:
            return (self.conversions / self.clicks) * 100
        return 0.0
    
    def to_dict(self):
        return {
            'id': self.id,
            'domain_investment_id': self.domain_investment_id,
            'name': self.name,
            'campaign_type': self.campaign_type,
            'platform': self.platform,
            'budget': self.budget,
            'spend': self.spend,
            'revenue_generated': self.revenue_generated,
            'roi': self.calculate_roi(),
            'impressions': self.impressions,
            'clicks': self.clicks,
            'conversions': self.conversions,
            'ctr': self.calculate_ctr(),
            'conversion_rate': self.calculate_conversion_rate(),
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'end_date': self.end_date.isoformat() if self.end_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }

class ValuationHistory(db.Model):
    """Track domain valuation changes over time."""
    __tablename__ = "valuation_history"

    id = db.Column(db.Integer, primary_key=True)
    domain_investment_id = db.Column(db.Integer, db.ForeignKey('domain_investments.id'), nullable=False)

    # Valuation details
    estimated_value = db.Column(db.Float, nullable=False)
    valuation_method = db.Column(db.String(50), nullable=False)  # automated, manual, appraisal
    confidence_score = db.Column(db.Float)  # 0.0 to 1.0

    # Market factors
    market_conditions = db.Column(db.String(50))  # bull, bear, stable
    comparable_sales = db.Column(db.JSON)  # Store comparable domain sales

    # Valuation breakdown
    seo_value = db.Column(db.Float)
    brand_value = db.Column(db.Float)
    traffic_value = db.Column(db.Float)
    revenue_multiple = db.Column(db.Float)

    # Metadata
    valuation_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    notes = db.Column(db.Text)

    # Constraints and indexes
    __table_args__ = (
        CheckConstraint('estimated_value > 0', name='check_positive_valuation'),
        CheckConstraint('confidence_score IS NULL OR (confidence_score >= 0 AND confidence_score <= 1)', name='check_confidence_range'),
        Index('idx_valuation_domain_date', 'domain_investment_id', 'valuation_date'),
        Index('idx_valuation_method_confidence', 'valuation_method', 'confidence_score'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'domain_investment_id': self.domain_investment_id,
            'estimated_value': self.estimated_value,
            'valuation_method': self.valuation_method,
            'confidence_score': self.confidence_score,
            'market_conditions': self.market_conditions,
            'comparable_sales': self.comparable_sales,
            'seo_value': self.seo_value,
            'brand_value': self.brand_value,
            'traffic_value': self.traffic_value,
            'revenue_multiple': self.revenue_multiple,
            'valuation_date': self.valuation_date.isoformat() if self.valuation_date else None,
            'notes': self.notes
        }

class PortfolioSnapshot(db.Model):
    """Store periodic portfolio performance snapshots for trend analysis."""
    __tablename__ = "portfolio_snapshots"

    id = db.Column(db.Integer, primary_key=True)
    portfolio_id = db.Column(db.Integer, db.ForeignKey('portfolios.id'), nullable=False)

    # Snapshot metrics
    total_domains = db.Column(db.Integer, nullable=False)
    total_investment = db.Column(db.Float, nullable=False)
    total_revenue = db.Column(db.Float, nullable=False)
    total_profit = db.Column(db.Float, nullable=False)
    roi_percentage = db.Column(db.Float, nullable=False)

    # Performance metrics
    success_rate = db.Column(db.Float)
    avg_holding_period = db.Column(db.Float)
    active_domains = db.Column(db.Integer)
    sold_domains = db.Column(db.Integer)

    # Risk metrics
    avg_risk_score = db.Column(db.Float)
    risk_adjusted_return = db.Column(db.Float)
    diversification_score = db.Column(db.Float)

    # Market context
    market_sentiment = db.Column(db.String(20))  # positive, negative, neutral
    snapshot_period = db.Column(db.String(20))  # daily, weekly, monthly

    # Timestamp
    snapshot_date = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    # Constraints and indexes
    __table_args__ = (
        Index('idx_snapshot_portfolio_date', 'portfolio_id', 'snapshot_date'),
        Index('idx_snapshot_period', 'snapshot_period', 'snapshot_date'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'portfolio_id': self.portfolio_id,
            'total_domains': self.total_domains,
            'total_investment': self.total_investment,
            'total_revenue': self.total_revenue,
            'total_profit': self.total_profit,
            'roi_percentage': self.roi_percentage,
            'success_rate': self.success_rate,
            'avg_holding_period': self.avg_holding_period,
            'active_domains': self.active_domains,
            'sold_domains': self.sold_domains,
            'avg_risk_score': self.avg_risk_score,
            'risk_adjusted_return': self.risk_adjusted_return,
            'diversification_score': self.diversification_score,
            'market_sentiment': self.market_sentiment,
            'snapshot_period': self.snapshot_period,
            'snapshot_date': self.snapshot_date.isoformat() if self.snapshot_date else None
        }
