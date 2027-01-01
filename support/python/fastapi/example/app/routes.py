from fastapi import APIRouter, Depends, Security

from app.deps import CurrentUser, get_current_user, get_db, get_scoped, get_superuser

router = APIRouter(prefix="/items")


@router.get("/open")
def open_item(db=Depends(get_db)):
    return db


@router.get("/me")
def read_me(user: CurrentUser):
    return user


@router.get("/admin", dependencies=[Depends(get_superuser)])
def read_admin():
    return None


@router.get("/scoped", dependencies=[Security(get_scoped, scopes=["items"])])
def read_scoped():
    return None


protected = APIRouter(prefix="/protected", dependencies=[Depends(get_current_user)])


@protected.get("/one")
def protected_one():
    return None
