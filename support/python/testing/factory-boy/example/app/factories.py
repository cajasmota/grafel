from factory import SubFactory
from factory.alchemy import SQLAlchemyModelFactory

from .models import Article, Plain, User


class BaseFactory(SQLAlchemyModelFactory):
    class Meta:
        abstract = True
        model = User


class UserFactory(BaseFactory):
    class Meta:
        model = User


class ArticleFactory(BaseFactory):
    author = SubFactory(UserFactory)

    class Meta:
        model = Article


class NoModelFactory(BaseFactory):
    class Meta:
        abstract = False


class PlainFactory(BaseFactory):
    class Meta:
        model = Plain


class UnknownFactory(BaseFactory):
    class Meta:
        model = Missing
