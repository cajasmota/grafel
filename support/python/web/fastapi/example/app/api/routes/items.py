from fastapi import APIRouter

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/list")
def list_items():
    return []
