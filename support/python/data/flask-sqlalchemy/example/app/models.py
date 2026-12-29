from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class CRUDMixin:
    @classmethod
    def create(cls, **kwargs):
        instance = cls(**kwargs)
        return instance.save()

    @classmethod
    def build(cls, **kwargs):
        return cls(**kwargs)

    def save(self):
        return self


class NoSaveMixin:
    @classmethod
    def create(cls, **kwargs):
        return cls(**kwargs)


class Order(CRUDMixin, db.Model):
    __tablename__ = "orders"
    id: int


class Draft(NoSaveMixin, db.Model):
    __tablename__ = "drafts"
    id: int


class Helper:
    @classmethod
    def create(cls, **kwargs):
        return cls(**kwargs)


def first_order(order_id):
    return Order.query.filter_by(id=order_id).first()


def new_order():
    return Order.create(title="x")


def build_order():
    return Order.build(title="x")


def new_draft():
    return Draft.create(title="x")


def unknown_create():
    return Missing.create(title="x")


def helper_create():
    return Helper.create(title="x")


def instance_create():
    return Order().create(title="x")
