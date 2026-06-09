from sqlalchemy.orm import Session
from sqlalchemy import select
from epic_events.models.employee import Employee


def get_all_employees(session: Session) -> list[Employee]:
    return session.execute(select(Employee)).scalars().all()


def get_employee_by_id(session: Session, employee_id: int) -> Employee | None:
    return session.execute(select(Employee).where(Employee.id == employee_id)).scalar_one_or_none()


def get_employee_by_email(session: Session, email: str) -> Employee | None:
    return session.execute(select(Employee).where(Employee.email == email)).scalar_one_or_none()
