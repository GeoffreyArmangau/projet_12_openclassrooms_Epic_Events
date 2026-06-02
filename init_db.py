from epic_events.models.base import Base, engine
from epic_events.models import Department, Employee, Client, Contract, Event


def init_db():
    Base.metadata.create_all(engine)
    print("Tables créées avec succès.")


if __name__ == "__main__":
    init_db()
