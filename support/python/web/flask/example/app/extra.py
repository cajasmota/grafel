from flask import Blueprint

blueprint = Blueprint("extra", __name__, url_prefix="/extra")


@blueprint.route("/things")
def things():
    return None
