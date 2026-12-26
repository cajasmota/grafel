from fastapi import APIRouter

loop = APIRouter(prefix="/loop")


@loop.get("/zero")
def loop_zero():
    return None


loop.include_router(loop, prefix="/again")
