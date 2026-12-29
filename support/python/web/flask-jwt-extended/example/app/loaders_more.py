from flask_jwt_extended import *
from flask_jwt_extended import user_loader_callback_loader as ull
from app import models


@user_loader_callback_loader
def load_star(user_id):
    return models.User.get_by_id(user_id)


@ull
def load_alias(user_id):
    return models.User.get_by_id(user_id)
