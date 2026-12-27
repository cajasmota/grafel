from fastapi import APIRouter

from app.api.routes import common, extra, items, users

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(items.router, prefix="/v2")
api_router.include_router(common.router, prefix="/a")
api_router.include_router(router=extra.router)
api_router.include_router(router=extra.router, prefix="/k")

public_router = APIRouter()
public_router.include_router(common.router, prefix="/b")
api_router.include_router(public_router)
