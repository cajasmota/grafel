from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPBearer, OAuth2PasswordBearer

reusable = OAuth2PasswordBearer(tokenUrl="x")
bearer = HTTPBearer()


def get_db():
    return None


def get_current_user(token: Annotated[str, Depends(reusable)]):
    return token


def get_superuser(user: Annotated[str, Depends(get_current_user)]):
    return user


def get_admin(user: Annotated[str, Depends(get_superuser)]):
    return user


def get_scoped(token: Annotated[str, Depends(bearer)]):
    return token


CurrentUser = Annotated[str, Depends(get_current_user)]
