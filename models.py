from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import validates

db = SQLAlchemy()


def serialize(instance, only=None, exclude=None, include=None):
    data = {}
    cols = [c.key for c in instance.__table__.columns]
    if only:
        cols = list(only)
    if exclude:
        cols = [c for c in cols if c not in exclude]
    for c in cols:
        data[c] = getattr(instance, c)

    
    if include:
        for rel_name, opts in include.items():
            rel_obj = getattr(instance, rel_name)
            if rel_obj is None:
                data[rel_name] = None
            elif isinstance(rel_obj, list):
                data[rel_name] = [serialize(o, **opts) for o in rel_obj]
            else:
                data[rel_name] = serialize(rel_obj, **opts)
    return data

class Episode(db.Model):
    __tablename__ = "episodes"

    id = db.Column(db.Integer, primary_key=True)
    date = db.Column(db.String, nullable=False)
    number = db.Column(db.Integer, nullable=False)

    appearances = db.relationship(
        "Appearance",
        back_populates="episode",
        cascade="all, delete-orphan"
    )

    def to_dict(self, only=None, exclude=None, include=None):
        return serialize(self, only=only, exclude=exclude, include=include)

class Guest(db.Model):
    __tablename__ = "guests"

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String, nullable=False)
    occupation = db.Column(db.String, nullable=False)

    appearances = db.relationship(
        "Appearance",
        back_populates="guest",
        cascade="all, delete-orphan"
    )

    def to_dict(self, only=None, exclude=None, include=None):
        return serialize(self, only=only, exclude=exclude, include=include)

class Appearance(db.Model):
    __tablename__ = "appearances"

    id = db.Column(db.Integer, primary_key=True)
    rating = db.Column(db.Integer, nullable=False)

    episode_id = db.Column(db.Integer, db.ForeignKey("episodes.id"), nullable=False)
    guest_id = db.Column(db.Integer, db.ForeignKey("guests.id"), nullable=False)

    episode = db.relationship("Episode", back_populates="appearances")
    guest = db.relationship("Guest", back_populates="appearances")

    @validates("rating")
    def validate_rating(self, key, value):
        if value is None or not (1 <= int(value) <= 5):
            raise ValueError("rating must be between 1 and 5")
        return int(value)

    def to_dict(self, only=None, exclude=None, include=None):
        return serialize(self, only=only, exclude=exclude, include=include)