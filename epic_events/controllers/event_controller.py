from sqlalchemy.orm import Session
from sqlalchemy import select
from epic_events.models.event import Event


def get_all_events(session: Session) -> list[Event]:
    return session.execute(select(Event)).scalars().all()


def get_event_by_id(session: Session, event_id: int) -> Event | None:
    return session.execute(select(Event).where(Event.id == event_id)).scalar_one_or_none()


def get_events_without_support(session: Session) -> list[Event]:
    return session.execute(select(Event).where(Event.support_id.is_(None))).scalars().all()


def get_events_by_support(session: Session, support_id: int) -> list[Event]:
    return session.execute(select(Event).where(Event.support_id == support_id)).scalars().all()
