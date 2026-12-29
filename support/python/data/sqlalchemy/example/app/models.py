from sqlalchemy import Column, ForeignKey, Table
from sqlalchemy.orm import DeclarativeBase, relationship
from flask_sqlalchemy import SQLAlchemy
from sqlmodel import SQLModel


tag_assoc = Table("tag_assoc", Column("tag_id", ForeignKey("tags.id")),
                  Column("article_id", ForeignKey("article.id")))


class Model(DeclarativeBase):
    pass


class Article(Model):
    __tablename__ = "article"
    id: int
    tags = relationship("Tag", secondary=tag_assoc)
    ghost = relationship("Missing")


class Tag(Model):
    __tablename__ = "tags"
    id: int


class UserBase(SQLModel):
    email: str


class User(UserBase, table=True):
    id: int


class Item(SQLModel, table=True):
    title: str


db = SQLAlchemy()

customer_assoc = db.Table("customer_assoc", db.Column("customer_id", db.ForeignKey("customer.id")))


class OrderLine(db.Model):
    id: int


class Customer(db.Model):
    id: int
    orders = relationship("OrderLine", secondary="customer_assoc", lazy="dynamic")


class Ghost:
    pass


class SurrogatePK:
    @classmethod
    def get_by_id(cls, id):
        return cls.query.get(id)


class NoQueryPK:
    @classmethod
    def get_by_id(cls, id):
        return cls()


class Account(SurrogatePK, Model):
    __tablename__ = "account"
    id: int


class PlainAccount(NoQueryPK, Model):
    __tablename__ = "plain_account"
    id: int


class Unrelated:
    @classmethod
    def get_by_id(cls, id):
        return cls()
