from os import getenv

from fastapi import *

from app.api.routes.extra import extra_one

router = APIRouter(prefix="/items", tags=["items"])


@router.get("/list")
def list_items():
    return []


def added():
    return {}


router.add_api_route("/added", added, methods=["DELETE"])
router.add_api_route("/default", added)
router.add_api_route("/none", added, methods=None)
router.add_api_route(path="/imported", endpoint=extra_one, methods=["GET", "POST"])
router.add_api_route(getenv("ADDED_ROUTE", "/generated"), added)


def pick():
    return [getenv("ADDED_METHOD", "POST")]


router.add_api_route("/dynamic", added, methods=pick())
router.add_api_route("/unpacked", added, **{"methods": ["POST"]})


def setup_keywords(**kwargs):
    router.add_api_route("/unknown-keywords", added, **kwargs)


def setup(added):
    router.add_api_route("/parameter", added)


def setup_local():
    added = lambda: {}
    router.add_api_route("/local", added)


@router.websocket("/ws")
async def ws(socket: WebSocket):
    await socket.accept()


@router.websocket(path="/kw-ws")
async def kw_ws(socket: WebSocket):
    await socket.accept()
