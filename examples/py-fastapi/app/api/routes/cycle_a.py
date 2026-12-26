from fastapi import APIRouter

from app.api.routes import cycle_b

ca = APIRouter(prefix="/ca")


@ca.get("/one")
def ca_one():
    return None


ca.include_router(cycle_b.cb, prefix="/b")
