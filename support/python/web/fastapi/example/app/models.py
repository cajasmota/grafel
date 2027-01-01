from fastapi_pagination import Page
from pydantic import BaseModel
from sqlmodel import SQLModel


class User(SQLModel, table=True):
    id: int
    name: str


class ItemCreate(SQLModel):
    title: str
    price: int


class ItemPublic(BaseModel):
    id: int
    title: str


class Item(SQLModel):
    id: int
    title: str


class Widget(SQLModel):
    size: int


class Filter(SQLModel):
    name: str


class Head(SQLModel):
    token: str


class ItemPage(Page[Item]):
    pass
