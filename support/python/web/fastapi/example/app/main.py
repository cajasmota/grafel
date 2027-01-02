from fastapi import FastAPI, WebSocket
from fastapi import APIRouter as Router

from app.api.api import api_router
from app.api.routes import items
from app.core.config import settings

app = FastAPI()
app.include_router(api_router, prefix=settings.API_V1_STR)


@app.get("/")
def root():
    return {}


async def ws(socket: WebSocket):
    await socket.accept()


app.add_api_websocket_route("/ws", ws)
items.router.add_api_route("/from-main", items.added, methods=["PUT"])
items.router.add_api_websocket_route("/from-main-ws", ws)


@app.websocket_route("/legacy-ws")
async def legacy_ws(socket: WebSocket):
    await socket.accept()


class Router:
    def add_api_route(self, path, endpoint):
        pass


other = Router()
other.add_api_route("/not-a-route", root)
