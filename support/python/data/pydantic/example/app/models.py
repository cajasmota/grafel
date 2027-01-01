from pydantic import BaseModel, Field


class Widget(BaseModel):
    name: str = Field(max_length=20)
    note: str = Field(default="", description="note", title="Note", alias="alias", examples=["a"])


class Plain:
    name: str = Field(max_length=99)
