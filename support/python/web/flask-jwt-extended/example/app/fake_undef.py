from flask_jwt_extended import JWTManager
from app.fake import Admin

jwt3 = JWTManager()


@user_loader_callback_loader
def load_undefined(user_id):
    return Admin.get_by_id(user_id)
