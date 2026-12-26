from sqlalchemy.orm import DeclarativeBase
from flask_sqlalchemy import SQLAlchemy
from sqlmodel import SQLModel


class Model(DeclarativeBase):
    pass


class Article(Model):
    __tablename__ = "article"
    id: int


class UserBase(SQLModel):
    email: str


class User(UserBase, table=True):
    id: int


class Item(SQLModel, table=True):
    title: str


db = SQLAlchemy()


class OrderLine(db.Model):
    id: int


class Ghost:
    pass
