from flask_jwt_extended import current_user, JWTManager


class Admin:
    @classmethod
    def get_by_id(cls, user_id):
        return cls()


def user_loader_callback_loader(fn):
    return fn


jwt = JWTManager()


@user_loader_callback_loader
def load_admin(user_id):
    return Admin.get_by_id(user_id)


def fake_update():
    current_user.update()
