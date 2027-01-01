from flask import Blueprint, Flask
from pydantic import BaseModel

blueprint = Blueprint("articles", __name__, url_prefix="/api")
app = Flask(__name__)


@blueprint.route("/articles/<slug>", methods=("PUT",))
def update_article(slug):
    return None


@blueprint.route("/feed")
def feed():
    return None


@app.get("/x/<int:id>")
def get_x(id):
    return None


@app.get("/first")
@app.post("/second")
def both():
    return None


class Widget(BaseModel):
    size: int


@app.get("/w")
def w(item: Widget) -> Widget:
    return item


class Other:
    def route(self, path):
        return lambda fn: fn

    def add_url_rule(self, rule, view_func=None, methods=None):
        return None

    def register_blueprint(self, blueprint, url_prefix=None):
        return None


other = Other()


@other.route("/nope")
def nope():
    return None


@Other.route("/also-nope")
def also_nope():
    return None


other.add_url_rule("/no2", view_func=nope)
other.register_blueprint(blueprint, url_prefix="/wrong")
