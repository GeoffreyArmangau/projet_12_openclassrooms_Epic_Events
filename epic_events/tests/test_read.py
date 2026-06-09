from epic_events.controllers.employee_controller import (
    get_all_employees, get_employee_by_id, get_employee_by_email
)
from epic_events.controllers.client_controller import (
    get_all_clients, get_client_by_id, get_clients_by_commercial
)
from epic_events.controllers.contract_controller import (
    get_all_contracts, get_contract_by_id,
    get_unsigned_contracts, get_unpaid_contracts, get_contracts_by_commercial
)
from epic_events.controllers.event_controller import (
    get_all_events, get_event_by_id,
    get_events_without_support, get_events_by_support
)


class TestEmployeeRead:
    def test_get_all_employees(self, session):
        employees = get_all_employees(session)
        assert len(employees) == 2

    def test_get_employee_by_id(self, session):
        employee = get_employee_by_id(session, 1)
        assert employee is not None
        assert employee.full_name == "Bill Boquet"

    def test_get_employee_by_id_not_found(self, session):
        employee = get_employee_by_id(session, 999)
        assert employee is None

    def test_get_employee_by_email(self, session):
        employee = get_employee_by_email(session, "kate@epicevents.com")
        assert employee is not None
        assert employee.full_name == "Kate Hastroff"


class TestClientRead:
    def test_get_all_clients(self, session):
        clients = get_all_clients(session)
        assert len(clients) == 2

    def test_get_client_by_id(self, session):
        client = get_client_by_id(session, 1)
        assert client is not None
        assert client.full_name == "John Ouick"

    def test_get_client_by_id_not_found(self, session):
        client = get_client_by_id(session, 999)
        assert client is None

    def test_get_clients_by_commercial(self, session):
        clients = get_clients_by_commercial(session, 1)
        assert len(clients) == 2


class TestContractRead:
    def test_get_all_contracts(self, session):
        contracts = get_all_contracts(session)
        assert len(contracts) == 2

    def test_get_contract_by_id(self, session):
        contract = get_contract_by_id(session, 1)
        assert contract is not None
        assert contract.is_signed is True

    def test_get_unsigned_contracts(self, session):
        contracts = get_unsigned_contracts(session)
        assert len(contracts) == 1
        assert contracts[0].is_signed is False

    def test_get_unpaid_contracts(self, session):
        contracts = get_unpaid_contracts(session)
        assert len(contracts) == 1
        assert contracts[0].remaining_amount > 0

    def test_get_contracts_by_commercial(self, session):
        contracts = get_contracts_by_commercial(session, 1)
        assert len(contracts) == 2


class TestEventRead:
    def test_get_all_events(self, session):
        events = get_all_events(session)
        assert len(events) == 2

    def test_get_event_by_id(self, session):
        event = get_event_by_id(session, 1)
        assert event is not None
        assert event.title == "John Ouick Wedding"

    def test_get_events_without_support(self, session):
        events = get_events_without_support(session)
        assert len(events) == 1
        assert events[0].support_id is None

    def test_get_events_by_support(self, session):
        events = get_events_by_support(session, 2)
        assert len(events) == 1
        assert events[0].title == "John Ouick Wedding"
