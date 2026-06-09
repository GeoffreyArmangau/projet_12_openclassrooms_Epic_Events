from sqlalchemy.orm import Session
from sqlalchemy import select
from epic_events.models.client import Client


def get_all_clients(session: Session) -> list[Client]:
    return session.execute(select(Client)).scalars().all()


def get_client_by_id(session: Session, client_id: int) -> Client | None:
    return session.execute(select(Client).where(Client.id == client_id)).scalar_one_or_none()


def get_clients_by_commercial(session: Session, commercial_id: int) -> list[Client]:
    return session.execute(select(Client).where(Client.commercial_id == commercial_id)).scalars().all()
