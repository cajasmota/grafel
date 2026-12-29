from sqlalchemy.orm import DeclarativeBase


class Model(DeclarativeBase):
    pass


class User(Model):
    __tablename__ = "users"
    id: int


class Article(Model):
    __tablename__ = "articles"
    id: int


class Plain:
    pass
