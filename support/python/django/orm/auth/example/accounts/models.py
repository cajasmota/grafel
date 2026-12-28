"""A custom user model: its class extends AbstractBaseUser, not models.Model."""
from django.contrib.auth.base_user import AbstractBaseUser
from django.contrib.auth.models import BaseUserManager, PermissionsMixin
from django.db import models


class UserManager(BaseUserManager):
    def create_user(self, email):
        user = self.model(email=email)
        user.save(using=self._db)
        return user


class User(AbstractBaseUser, PermissionsMixin):
    email = models.EmailField()
    objects = UserManager()

    class Meta:
        db_table = 'users'


class Member(AbstractBaseUser):
    """Without db_table: its table is app_model, as for other models."""
    email = models.EmailField()
