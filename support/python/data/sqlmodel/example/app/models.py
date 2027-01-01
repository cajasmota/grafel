from sqlmodel import Field, Relationship, Session, SQLModel, select


class Team(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: str
    heroes: list["Hero"] = Relationship(back_populates="team")


class Hero(SQLModel, table=True):
    id: int = Field(primary_key=True)
    name: str
    team_id: int = Field(foreign_key="team.id")
    team: "Team" | None = Relationship(back_populates="heroes")


class HeroBase(SQLModel):
    name: str


def find_hero(session: Session, hero_id: int):
    return session.exec(select(Hero).where(Hero.id == hero_id)).first()


def save_hero(session: Session, hero: Hero):
    session.add(hero)
    session.commit()
