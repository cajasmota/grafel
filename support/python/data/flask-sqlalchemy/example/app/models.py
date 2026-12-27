from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Order(db.Model):
    id: int


def first_order(order_id):
    return Order.query.filter_by(id=order_id).first()
