from fastapi import APIRouter
router = APIRouter()

@router.get("/a")
def fa():
    return 1
