from flask_jwt_extended import JWTManager
from app import models

jwt = JWTManager()


def user_loader_callback_loader(fn):
    return fn


@jwt.user_loader_callback_loader
def load_user(user_id):
    return models.User.get_by_id(user_id)
