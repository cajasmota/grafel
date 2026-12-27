from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(prefix=settings.BROKEN_PREFIX)


@router.get("/maybe")
def maybe():
    return None
