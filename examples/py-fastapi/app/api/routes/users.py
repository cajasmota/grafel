from fastapi import APIRouter, Depends

from app.api.deps import get_db

router = APIRouter(prefix="/users", tags=["users"])


@router.get("/me")
def read_user_me():
    return {}


@router.post("")
def create_user():
    return {}


@router.api_route("/x", methods=["GET", "POST"])
def x_route():
    return {}


@router.get("/secure", dependencies=[Depends(get_db)])
def secure_user(db=Depends(get_db)):
    return db
