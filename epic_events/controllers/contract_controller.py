from sqlalchemy.orm import Session
from sqlalchemy import select
from epic_events.models.contract import Contract


def get_all_contracts(session: Session) -> list[Contract]:
    return session.execute(select(Contract)).scalars().all()


def get_contract_by_id(session: Session, contract_id: int) -> Contract | None:
    return session.execute(select(Contract).where(Contract.id == contract_id)).scalar_one_or_none()


def get_unsigned_contracts(session: Session) -> list[Contract]:
    return session.execute(select(Contract).where(Contract.is_signed.is_(False))).scalars().all()


def get_unpaid_contracts(session: Session) -> list[Contract]:
    return session.execute(select(Contract).where(Contract.remaining_amount > 0)).scalars().all()


def get_contracts_by_commercial(session: Session, commercial_id: int) -> list[Contract]:
    return session.execute(select(Contract).where(Contract.commercial_id == commercial_id)).scalars().all()
