from sqlalchemy.orm import Session
from sqlalchemy import select
from epic_events.models.client import Client


class ClientController:
    def __init__(self, session: Session):
        self.session = session

    def get_all_clients(self) -> list[Client]:
        return self.session.execute(select(Client)).scalars().all()

    def get_client_by_id(self, client_id: int) -> Client | None:
        return self.session.execute(select(Client).where(Client.id == client_id)).scalar_one_or_none()

    def get_clients_by_commercial(self, commercial_id: int) -> list[Client]:
        return self.session.execute(select(Client).where(Client.commercial_id == commercial_id)).scalars().all()

    def create_client(self, full_name: str, email: str,
                      phone: str, company_name: str, commercial_id: int) -> Client:
        client = Client(
            full_name=full_name,
            email=email,
            phone=phone,
            company_name=company_name,
            commercial_id=commercial_id,
        )
        self.session.add(client)
        self.session.commit()
        return client

    def update_client(self, client_id: int, commercial_id: int, **kwargs) -> Client:
        client = self.get_client_by_id(client_id)
        if not client:
            raise ValueError(f"Client introuvable : {client_id}")
        if client.commercial_id != commercial_id:
            raise PermissionError("Vous n'êtes pas le commercial responsable de ce client.")

        for key, value in kwargs.items():
            setattr(client, key, value)

        self.session.commit()
        return client
