from flask import Flask
from flask.views import MethodView

from app import extra, user
from app.views import blueprint as articles


def register_extra(app):
    app.register_blueprint(extra.blueprint)


def wire(app):
    app.add_url_rule("/y", view_func=f)
    app.add_url_rule("/items/<id>", view_func=ItemAPI.as_view("item"))


def f():
    return None


class ItemAPI(MethodView):
    def get(self, id):
        return None

    def post(self, id):
        return None


def create_app():
    app = Flask(__name__)
    app.register_blueprint(user.views.blueprint, url_prefix="/v1")
    app.register_blueprint(articles)
    register_extra(app)
    wire(app)

    @app.route("/inner")
    def inner():
        return None

    return app
