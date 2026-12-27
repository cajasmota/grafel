from fastapi import APIRouter

router = APIRouter(prefix="/extra")


@router.get("/one")
def extra_one():
    return None
