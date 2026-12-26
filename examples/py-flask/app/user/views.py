from flask import Blueprint

blueprint = Blueprint("user", __name__, url_prefix="/api")


@blueprint.route("/users", methods=("POST",))
def register():
    return None
