
from . import db
from flask_login import UserMixin
from sqlalchemy.sql import func


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="user", nullable=False)


class Issue(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(1000), nullable=False)
    street = db.Column(db.String(200), nullable=False)
    contacts = db.Column(db.String(500), nullable=True)
    status = db.Column(db.String(20), default="No progress", nullable=False)
    date_created = db.Column(db.DateTime(timezone=True), default=func.now())

    image = db.Column(db.String(255), nullable=True)

    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)

    user = db.relationship("User", foreign_keys=[user_id])
