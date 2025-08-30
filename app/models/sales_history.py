# app/models/sales_history.py
from datetime import datetime
from . import db

class SalesHistory(db.Model):
    __tablename__ = "sales_history"
    id = db.Column(db.Integer, primary_key=True)
    domain = db.Column(db.String(253), nullable=False, index=True)
    status = db.Column(db.String(50), default="unsold", nullable=False)
    ask = db.Column(db.Float)
    cost = db.Column(db.Float)
    sold_price = db.Column(db.Float)
    profit = db.Column(db.Float)
    reg_date = db.Column(db.DateTime)
    expiry_date = db.Column(db.DateTime)
    niche_tag = db.Column(db.String(100))
    notes = db.Column(db.Text)
    date = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'domain': self.domain,
            'status': self.status,
            'ask': self.ask,
            'cost': self.cost,
            'sold_price': self.sold_price,
            'profit': self.profit,
            'reg_date': self.reg_date.isoformat() if self.reg_date else None,
            'expiry_date': self.expiry_date.isoformat() if self.expiry_date else None,
            'niche_tag': self.niche_tag,
            'notes': self.notes,
            'date': self.date.isoformat() if self.date else None,
        }
