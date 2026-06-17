from epic_events.controllers.employee_controller import EmployeeController
from epic_events.controllers.client_controller import ClientController
from epic_events.controllers.contract_controller import ContractController
from epic_events.controllers.event_controller import EventController


class TestEmployeeRead:
    def test_get_all_employees(self, session):
        employees = EmployeeController(session).get_all_employees()
        assert len(employees) == 2

    def test_get_employee_by_id(self, session):
        employee = EmployeeController(session).get_employee_by_id(1)
        assert employee is not None
        assert employee.full_name == "Bill Boquet"

    def test_get_employee_by_id_not_found(self, session):
        employee = EmployeeController(session).get_employee_by_id(999)
        assert employee is None

    def test_get_employee_by_email(self, session):
        employee = EmployeeController(session).get_employee_by_email("kate@epicevents.com")
        assert employee is not None
        assert employee.full_name == "Kate Hastroff"


class TestClientRead:
    def test_get_all_clients(self, session):
        clients = ClientController(session).get_all_clients()
        assert len(clients) == 2

    def test_get_client_by_id(self, session):
        client = ClientController(session).get_client_by_id(1)
        assert client is not None
        assert client.full_name == "John Ouick"

    def test_get_client_by_id_not_found(self, session):
        client = ClientController(session).get_client_by_id(999)
        assert client is None

    def test_get_clients_by_commercial(self, session):
        clients = ClientController(session).get_clients_by_commercial(1)
        assert len(clients) == 2


class TestContractRead:
    def test_get_all_contracts(self, session):
        contracts = ContractController(session).get_all_contracts()
        assert len(contracts) == 2

    def test_get_contract_by_id(self, session):
        contract = ContractController(session).get_contract_by_id(1)
        assert contract is not None
        assert contract.is_signed is True

    def test_get_unsigned_contracts(self, session):
        contracts = ContractController(session).get_unsigned_contracts()
        assert len(contracts) == 1
        assert contracts[0].is_signed is False

    def test_get_unpaid_contracts(self, session):
        contracts = ContractController(session).get_unpaid_contracts()
        assert len(contracts) == 1
        assert contracts[0].remaining_amount > 0

    def test_get_contracts_by_commercial(self, session):
        contracts = ContractController(session).get_contracts_by_commercial(1)
        assert len(contracts) == 2


class TestEventRead:
    def test_get_all_events(self, session):
        events = EventController(session).get_all_events()
        assert len(events) == 2

    def test_get_event_by_id(self, session):
        event = EventController(session).get_event_by_id(1)
        assert event is not None
        assert event.title == "John Ouick Wedding"

    def test_get_events_without_support(self, session):
        events = EventController(session).get_events_without_support()
        assert len(events) == 1
        assert events[0].support_id is None

    def test_get_events_by_support(self, session):
        events = EventController(session).get_events_by_support(2)
        assert len(events) == 1
        assert events[0].title == "John Ouick Wedding"
