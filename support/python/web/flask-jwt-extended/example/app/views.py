from flask_jwt_extended import current_user
from app.loaders import jwt, load_user


def update_current(**kwargs):
    current_user.update(**kwargs)


def save_profile():
    current_user.profile.save()
