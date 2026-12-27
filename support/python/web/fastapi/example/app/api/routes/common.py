from fastapi import APIRouter

router = APIRouter(prefix="/common")


@router.get("/ping")
def ping():
    return "pong"
