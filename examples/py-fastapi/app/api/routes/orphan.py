from fastapi import APIRouter

router = APIRouter(prefix="/orphan")


@router.get("/only")
def only():
    return None
