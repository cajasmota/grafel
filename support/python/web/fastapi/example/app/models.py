from typing import Annotated, Generic, TypeVar

from fastapi_pagination import Page as PaginationPage
from pydantic import BaseModel, EmailStr, Field, constr, field_validator
from sqlmodel import SQLModel

T = TypeVar("T")


class User(SQLModel, table=True):
    id: int
    name: str


class ItemCreate(SQLModel):
    title: str = Field(min_length=1, max_length=255)
    price: int
    email: EmailStr | None = Field(default=None, max_length=255)
    quantity: Annotated[int, Field(gt=0)]
    code: constr(max_length=5)
    note: str = Field(default="", description="note", title="Note", alias="noteAlias", examples=["a", "b"])
    owner_id: int = Field(foreign_key="user.id", gt=0)
    plain: str

    @field_validator("price")
    @classmethod
    def check_price(cls, value: int) -> int:
        return value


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


class Page(SQLModel, Generic[T]):
    items: list[T]


class ItemPage(PaginationPage[Item]):
    pass


class Base(BaseModel):
    vf: str = Field(min_length=1)

    @field_validator("vf")
    @classmethod
    def check_vf(cls, value: str) -> str:
        return value


class Child(Base):
    pass


class Multi(SQLModel):
    y: str = Field(min_length=1)
    z: str = Field(max_length=3)
    other: int

    @field_validator("y", "z")
    @classmethod
    def check_yz(cls, value: str) -> str:
        return value


class Star(SQLModel):
    a: str
    b: int

    @field_validator("*")
    @classmethod
    def check_all(cls, value):
        return value
