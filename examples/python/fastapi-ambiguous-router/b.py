from fastapi import APIRouter
router = APIRouter()

@router.get("/b")
def fb():
    return 2
