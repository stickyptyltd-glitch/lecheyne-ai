# app/models/valuation.py
from datetime import datetime
from . import db

class Valuation(db.Model):
    __tablename__ = "valuations"
    id = db.Column(db.Integer, primary_key=True)
    domain_id = db.Column(db.Integer, db.ForeignKey("domains.id"), nullable=False)
    price = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    
    def to_dict(self):
        return {
            'id': self.id,
            'domain_id': self.domain_id,
            'price': self.price,
            'created_at': self.created_at.isoformat() if self.created_at else None,
        }
