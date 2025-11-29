from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150))
    account_type = db.Column(db.String(50))

    influencer = db.relationship("InfluencerProfile", backref="user", uselist=False)
    agency = db.relationship("AgencyProfile", backref="user", uselist=False)

class InfluencerProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    name = db.Column(db.String(150))
    niche = db.Column(db.String(150))
    audience_size = db.Column(db.Integer)
    languages = db.Column(db.String(200))
    interests = db.Column(db.String(200))
    social_links = db.Column(db.String(300))

class AgencyProfile(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    company_name = db.Column(db.String(150))
    country = db.Column(db.String(150))
    website = db.Column(db.String(200))

class Campaign(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agency_id = db.Column(db.Integer, db.ForeignKey('agency_profile.id'))
    title = db.Column(db.String(150))
    destination = db.Column(db.String(150))
    budget = db.Column(db.Integer)
    description = db.Column(db.Text)
    agency = db.relationship("AgencyProfile")

class CollaborationRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    campaign_id = db.Column(db.Integer, db.ForeignKey('campaign.id'), nullable=True)
    message = db.Column(db.Text)
    status = db.Column(db.String(20), default="pending")

    sender = db.relationship('User', foreign_keys=[sender_id], backref='requests_sent')
    receiver = db.relationship('User', foreign_keys=[receiver_id], backref='requests_received')
    campaign = db.relationship('Campaign', foreign_keys=[campaign_id])
