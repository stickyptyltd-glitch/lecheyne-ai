# app/models/domain.py
from . import db

class Domain(db.Model):
    __tablename__ = "domains"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(253), unique=True, nullable=False, index=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
        }
