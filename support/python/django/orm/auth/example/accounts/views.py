"""Functions and viewsets that use the user model."""
from rest_framework import serializers, viewsets

from accounts.models import User


def names():
    return User.objects.filter(active=True)


def make(e):
    return User.objects.create(email=e)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['email']


class UserViewSet(viewsets.ModelViewSet):
    serializer_class = UserSerializer
