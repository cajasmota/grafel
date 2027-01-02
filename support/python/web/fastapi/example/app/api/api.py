import fastapi.routing
import app.web
import app.web as w

from app import web
from app.api.routes import common, extra, items, users
from app.web import APIRouter

api_router = APIRouter()
api_router.include_router(users.router)
api_router.include_router(items.router, prefix="/v2")
api_router.include_router(common.router, prefix="/a")
api_router.include_router(router=extra.router)
api_router.include_router(router=extra.router, prefix="/k")

public_router = fastapi.routing.APIRouter()
public_router.include_router(common.router, prefix="/b")
api_router.include_router(public_router)

module_router = web.APIRouter(prefix="/module")
alias_router = w.APIRouter(prefix="/alias")
qualified_router = app.web.APIRouter(prefix="/qualified")
module_router.include_router(alias_router)
module_router.include_router(qualified_router)
alias_router.add_api_route("/reexported", items.added)
api_router.include_router(module_router)


@qualified_router.post("/decorated")
def decorated():
    pass
