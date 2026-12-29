from flask_jwt_extended import current_user, JWTManager
from otherlib import *
from otherlib import user_loader_callback_loader as oll
from app.fake import Admin

jwt2 = JWTManager()


@user_loader_callback_loader
def load_other(user_id):
    return Admin.get_by_id(user_id)


@oll
def load_other_alias(user_id):
    return Admin.get_by_id(user_id)
