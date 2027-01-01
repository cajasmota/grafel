from typing import Annotated, Any, List, Optional, Sequence
import uuid

from fastapi import APIRouter, Depends, Depends as D, Form, Form as F, Header, Query
from sqlmodel import Session

from app.models import (
    Filter,
    Head,
    Item,
    ItemCreate,
    ItemPage,
    ItemPublic,
    Page,
    User,
    Widget,
)

router = APIRouter(prefix="/items")


def get_db():
    return None


SessionDep = Annotated[Session, D(get_db)]
CurrentUser = Annotated[User, Depends(get_db)]


@router.post("/create", response_model=ItemPublic)
def create_item(*, session: SessionDep, current_user: CurrentUser, item_in: ItemCreate) -> Any:
    return None


@router.post("/form")
def with_form(item: Annotated[Widget, Form()]) -> ItemPublic:
    return None


@router.post("/query")
def with_query(item: Annotated[Filter, Query()]) -> ItemPublic:
    return None


@router.post("/header")
def with_header(item: Annotated[Head, Header()]) -> ItemPublic:
    return None


@router.get("/path/{item_id}")
def with_path(item_id: uuid.UUID) -> ItemPublic:
    return None


@router.post("/dict")
def with_dict(item: dict) -> ItemPublic:
    return None


@router.get("/page", response_model=Page[Item])
def with_page() -> Any:
    return None


@router.get("/page-model", response_model=ItemPage)
def with_page_model() -> Any:
    return None


@router.get("/page-widget", response_model=Page[Widget])
def with_page_widget() -> Any:
    return None


@router.get("/many", response_model=List[ItemPublic])
def with_list() -> Any:
    return None


@router.get("/sequence")
def with_sequence() -> Sequence[ItemPublic]:
    return None


@router.get("/optional")
def with_optional() -> Optional[ItemPublic]:
    return None


@router.get("/or-none")
def with_or_none() -> ItemPublic | None:
    return None


@router.get("/none", response_model=None)
def with_none() -> ItemPublic:
    return None


@router.get("/two", response_model=ItemPublic)
@router.post("/two", response_model=Item)
def two_ways(item_in: ItemCreate) -> Any:
    return None


@router.post("/depends")
def with_depends(current_user: User = Depends(get_db), item_in: ItemCreate) -> ItemPublic:
    return None


@router.get("/response-or-none", response_model=ItemPublic | None)
def with_response_or_none() -> Any:
    return None


@router.get("/response-optional", response_model=Optional[ItemPublic])
def with_response_optional() -> Any:
    return None


@router.post("/alias-form")
def with_alias_form(item: Annotated[Widget, F()]) -> ItemPublic:
    return None


@router.post("/alias-depends")
def with_alias_depends(current_user: User = D(get_db), item_in: ItemCreate) -> ItemPublic:
    return None
