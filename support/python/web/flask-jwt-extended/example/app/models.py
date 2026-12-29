from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class UserProfile(db.Model):
    __tablename__ = "userprofile"
    id = db.Column(db.Integer, primary_key=True)


class Mixin:
    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)


class User(Mixin, db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    profile: UserProfile = None
