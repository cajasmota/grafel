from sqlmodel import Session, delete, insert, select, update

from .models import Article, Ghost, Item, OrderLine, User


def read_query(slug):
    return Article.query.filter_by(slug=slug).first()


def read_flask_query():
    return OrderLine.query.filter_by(id=1).first()


def read_session_query(session: Session):
    return session.query(User).all()


def read_exec(session: Session):
    statement = select(User).where(User.id == 1)
    return session.exec(statement).first()


def read_execute(session: Session):
    return session.execute(select(Item))


def read_scalars(session: Session):
    statement = select(Item)
    return session.scalars(statement)


def read_get(session: Session, id: int):
    return session.get(User, id)


def read_two(session: Session):
    return session.exec(select(User, Item))


def write_created(session: Session):
    user = User(name="a")
    session.add(user)


def write_add_all(session: Session):
    items = [Item(title="a")]
    session.add_all(items)


def write_from_get(session: Session, id: int):
    user = session.get(User, id)
    session.delete(user)


def write_merge(session: Session, item: Item):
    session.merge(item)


def write_insert(session: Session):
    session.exec(insert(User))


def write_update(session: Session):
    session.execute(update(Item))


def write_delete_statement(session: Session):
    statement = delete(Item)
    session.exec(statement)


def write_unknown(session: Session):
    session.add(Ghost())


def write_delete_ghost(session: Session):
    session.exec(delete(Ghost))


def write_delete_unknown(session: Session):
    session.exec(delete(Unknown))


def read_select_ghost(session: Session):
    return session.exec(select(Ghost)).first()
