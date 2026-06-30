import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from epic_events.models.base import Base
from epic_events.models.department import Department
from epic_events.models.employee import Employee
from epic_events.models.client import Client
from epic_events.models.contract import Contract
from epic_events.models.event import Event
from datetime import datetime, timezone


@pytest.fixture
def session():
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)

    with Session(engine) as s:
        gestion = Department(name="gestion")
        commercial_dept = Department(name="commercial")
        support_dept = Department(name="support")
        s.add_all([gestion, commercial_dept, support_dept])
        s.flush()

        emp_commercial = Employee(
            employee_number="EMP001",
            full_name="Bill Boquet",
            email="bill@epicevents.com",
            role="standard",
            department_id=commercial_dept.id,
        )
        emp_commercial.set_password("password123")

        emp_support = Employee(
            employee_number="EMP002",
            full_name="Kate Hastroff",
            email="kate@epicevents.com",
            role="standard",
            department_id=support_dept.id,
        )
        emp_support.set_password("password123")
        s.add_all([emp_commercial, emp_support])
        s.flush()

        client1 = Client(
            full_name="John Ouick",
            email="john@startup.io",
            phone="+1234567890",
            company_name="Cool Startup LLC",
            commercial_id=emp_commercial.id,
        )
        client2 = Client(
            full_name="Lou Bouzin",
            email="lou@bouzin.com",
            phone="+0987654321",
            company_name="Lou Corp",
            commercial_id=emp_commercial.id,
        )
        s.add_all([client1, client2])
        s.flush()

        contract_signed = Contract(
            client_id=client1.id,
            commercial_id=emp_commercial.id,
            total_amount=5000.00,
            remaining_amount=0.00,
            is_signed=True,
        )
        contract_unsigned = Contract(
            client_id=client2.id,
            commercial_id=emp_commercial.id,
            total_amount=3000.00,
            remaining_amount=1500.00,
            is_signed=False,
        )
        s.add_all([contract_signed, contract_unsigned])
        s.flush()

        event_with_support = Event(
            title="John Ouick Wedding",
            start_date=datetime(2024, 6, 4, 13, 0, tzinfo=timezone.utc),
            end_date=datetime(2024, 6, 5, 2, 0, tzinfo=timezone.utc),
            location="53 Rue du Château, France",
            attendees=75,
            contract_id=contract_signed.id,
            support_id=emp_support.id,
        )
        event_without_support = Event(
            title="Lou Bouzin General Assembly",
            start_date=datetime(2024, 5, 5, 15, 0, tzinfo=timezone.utc),
            end_date=datetime(2024, 5, 5, 17, 0, tzinfo=timezone.utc),
            location="Salle des fêtes de Mufflins",
            attendees=200,
            contract_id=contract_signed.id,
            support_id=None,
        )
        s.add_all([event_with_support, event_without_support])
        s.commit()

        yield s

    engine.dispose()
