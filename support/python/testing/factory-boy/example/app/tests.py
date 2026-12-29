from .factories import (
    ArticleFactory,
    BaseFactory,
    NoModelFactory,
    PlainFactory,
    UnknownFactory,
    UserFactory,
)


def test_factory():
    UserFactory(password="x")


def test_build():
    UserFactory.build()


def test_create():
    UserFactory.create(password="x")


def test_no_model():
    NoModelFactory()


def test_abstract():
    BaseFactory()


def test_plain():
    PlainFactory()


def test_subfactory_only_its_model():
    ArticleFactory()


def test_unknown_model():
    UnknownFactory()
