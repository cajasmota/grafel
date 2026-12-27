from sqlmodel import Field, Session, SQLModel, select


class Hero(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: str


class HeroBase(SQLModel):
    name: str


def find_hero(session: Session, hero_id: int):
    return session.exec(select(Hero).where(Hero.id == hero_id)).first()


def save_hero(session: Session, hero: Hero):
    session.add(hero)
    session.commit()
