from fastapi import APIRouter

from app.api.routes import cycle_a

cb = APIRouter(prefix="/cb")


@cb.get("/two")
def cb_two():
    return None


cb.include_router(cycle_a.ca, prefix="/a")
