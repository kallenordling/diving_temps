from __future__ import annotations
from datetime import datetime
from app import db

class DiveSite(db.Model):
    __tablename__ = "dive_sites"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    lat = db.Column(db.Float, nullable=False)
    lon = db.Column(db.Float, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    def to_dict(self):
        return {"id": self.id, "name": self.name, "lat": self.lat, "lon": self.lon}

class DiveProfile(db.Model):
    __tablename__ = "dive_profiles"
    id = db.Column(db.Integer, primary_key=True)
    site_id = db.Column(db.Integer, db.ForeignKey("dive_sites.id"), nullable=False)
    filename = db.Column(db.String(300), nullable=False)
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    site = db.relationship("DiveSite", backref=db.backref("profiles", lazy=True))
