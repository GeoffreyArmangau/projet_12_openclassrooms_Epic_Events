import pytest
from datetime import datetime, timezone
from epic_events.controllers.employee_controller import EmployeeController
from epic_events.controllers.client_controller import ClientController
from epic_events.controllers.contract_controller import ContractController
from epic_events.controllers.event_controller import EventController


class TestEmployeeWrite:
    def test_create_employee(self, session):
        employee = EmployeeController(session).create_employee(
            employee_number="EMP003",
            full_name="Dawn Stanley",
            email="dawn@epicevents.com",
            password="Password123!",
            department_name="gestion",
        )
        assert employee.id is not None
        assert employee.full_name == "Dawn Stanley"
        assert employee.verify_password("Password123!")

    def test_create_employee_invalid_department(self, session):
        with pytest.raises(ValueError, match="Département introuvable"):
            EmployeeController(session).create_employee(
                employee_number="EMP004",
                full_name="Test",
                email="test@epicevents.com",
                password="Password123!",
                department_name="inexistant",
            )

    def test_update_employee_name(self, session):
        employee = EmployeeController(session).update_employee(1, full_name="Bill Boquet Updated")
        assert employee.full_name == "Bill Boquet Updated"

    def test_update_employee_password(self, session):
        employee = EmployeeController(session).update_employee(1, password="NewPassword123!")
        assert employee.verify_password("NewPassword123!")

    def test_update_employee_department(self, session):
        employee = EmployeeController(session).update_employee(1, department_name="gestion")
        assert employee.department.name == "gestion"

    def test_update_employee_not_found(self, session):
        with pytest.raises(ValueError, match="Employé introuvable"):
            EmployeeController(session).update_employee(999, full_name="Test")

    def test_delete_employee(self, session):
        EmployeeController(session).delete_employee(2)
        assert EmployeeController(session).get_employee_by_id(2) is None

    def test_delete_employee_not_found(self, session):
        with pytest.raises(ValueError, match="Employé introuvable"):
            EmployeeController(session).delete_employee(999)

    def test_create_employee_default_role(self, session):
        employee = EmployeeController(session).create_employee(
            employee_number="EMP010",
            full_name="Sans Rôle",
            email="sans@role.com",
            password="Password123!",
            department_name="support",
        )
        assert employee.role == "standard"

    def test_create_employee_manager_role(self, session):
        employee = EmployeeController(session).create_employee(
            employee_number="EMP011",
            full_name="New Manager",
            email="manager@epicevents.com",
            password="Password123!",
            department_name="gestion",
            role="manager",
        )
        assert employee.role == "manager"

    def test_create_employee_invalid_role(self, session):
        with pytest.raises(ValueError, match="Rôle invalide"):
            EmployeeController(session).create_employee(
                employee_number="EMP012",
                full_name="Bad Role",
                email="bad@role.com",
                password="Password123!",
                department_name="gestion",
                role="superadmin",
            )

    def test_update_employee_role(self, session):
        employee = EmployeeController(session).update_employee(1, role="manager")
        assert employee.role == "manager"


class TestClientWrite:
    def test_create_client(self, session):
        client = ClientController(session).create_client(
            full_name="Nouveau Client",
            email="nouveau@client.com",
            phone="+33612345678",
            company_name="Nouvelle Société",
            commercial_id=1,
        )
        assert client.id is not None
        assert client.full_name == "Nouveau Client"
        assert client.commercial_id == 1

    def test_update_client(self, session):
        client = ClientController(session).update_client(
            client_id=1,
            commercial_id=1,
            full_name="John Ouick Updated",
        )
        assert client.full_name == "John Ouick Updated"

    def test_update_client_wrong_commercial(self, session):
        with pytest.raises(PermissionError):
            ClientController(session).update_client(
                client_id=1,
                commercial_id=2,
                full_name="Test",
            )

    def test_update_client_not_found(self, session):
        with pytest.raises(ValueError, match="Client introuvable"):
            ClientController(session).update_client(
                client_id=999,
                commercial_id=1,
                full_name="Test",
            )


class TestContractWrite:
    def test_create_contract(self, session):
        contract = ContractController(session).create_contract(
            client_id=1,
            commercial_id=1,
            total_amount=10000.00,
            remaining_amount=5000.00,
        )
        assert contract.id is not None
        assert contract.is_signed is False
        assert contract.total_amount == 10000.00

    def test_create_contract_invalid_amount(self, session):
        with pytest.raises(ValueError, match="montant restant"):
            ContractController(session).create_contract(
                client_id=1,
                commercial_id=1,
                total_amount=1000.00,
                remaining_amount=2000.00,
            )

    def test_update_contract_gestion(self, session):
        contract = ContractController(session).update_contract(
            contract_id=1,
            current_user_id=99,
            current_department="gestion",
            is_signed=True,
        )
        assert contract.is_signed is True

    def test_update_contract_commercial_responsable(self, session):
        contract = ContractController(session).update_contract(
            contract_id=1,
            current_user_id=1,
            current_department="commercial",
            remaining_amount=0,
        )
        assert contract.remaining_amount == 0

    def test_update_contract_permission_denied(self, session):
        with pytest.raises(PermissionError):
            ContractController(session).update_contract(
                contract_id=1,
                current_user_id=99,
                current_department="commercial",
                is_signed=True,
            )


class TestEventWrite:
    def test_create_event(self, session):
        event = EventController(session).create_event(
            title="Nouvel Événement",
            start_date=datetime(2024, 8, 1, 10, 0, tzinfo=timezone.utc),
            end_date=datetime(2024, 8, 1, 18, 0, tzinfo=timezone.utc),
            location="Paris",
            attendees=50,
            notes="Notes test",
            contract_id=1,
            commercial_id=1,
        )
        assert event.id is not None
        assert event.support_id is None

    def test_create_event_unsigned_contract(self, session):
        with pytest.raises(ValueError, match="contrat non signé"):
            EventController(session).create_event(
                title="Événement invalide",
                start_date=datetime(2024, 8, 1, 10, 0, tzinfo=timezone.utc),
                end_date=datetime(2024, 8, 1, 18, 0, tzinfo=timezone.utc),
                location="Paris",
                attendees=50,
                notes="",
                contract_id=2,
                commercial_id=1,
            )

    def test_create_event_wrong_commercial(self, session):
        with pytest.raises(PermissionError):
            EventController(session).create_event(
                title="Événement invalide",
                start_date=datetime(2024, 8, 1, 10, 0, tzinfo=timezone.utc),
                end_date=datetime(2024, 8, 1, 18, 0, tzinfo=timezone.utc),
                location="Paris",
                attendees=50,
                notes="",
                contract_id=1,
                commercial_id=99,
            )

    def test_create_event_invalid_dates(self, session):
        with pytest.raises(ValueError, match="date de fin"):
            EventController(session).create_event(
                title="Événement invalide",
                start_date=datetime(2024, 8, 1, 18, 0, tzinfo=timezone.utc),
                end_date=datetime(2024, 8, 1, 10, 0, tzinfo=timezone.utc),
                location="Paris",
                attendees=50,
                notes="",
                contract_id=1,
                commercial_id=1,
            )

    def test_update_event_gestion(self, session):
        event = EventController(session).update_event(
            event_id=1,
            current_user_id=99,
            current_department="gestion",
            support_id=2,
        )
        assert event.support_id == 2

    def test_update_event_support_responsable(self, session):
        event = EventController(session).update_event(
            event_id=1,
            current_user_id=2,
            current_department="support",
            location="Nouveau lieu",
        )
        assert event.location == "Nouveau lieu"

    def test_update_event_wrong_support(self, session):
        with pytest.raises(PermissionError):
            EventController(session).update_event(
                event_id=1,
                current_user_id=99,
                current_department="support",
                location="Lieu invalide",
            )
