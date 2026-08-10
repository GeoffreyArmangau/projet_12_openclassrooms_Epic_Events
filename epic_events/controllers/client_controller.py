import sentry_sdk
from sqlalchemy import select
from sqlalchemy.orm import Session
from epic_events.models.client import Client


class ClientController:
    """Gère les opérations CRUD sur les clients."""

    def __init__(self, session: Session):
        self.session = session

    def get_all_clients(self) -> list[Client]:
        """Retourne la liste de tous les clients."""
        return self.session.execute(select(Client)).scalars().all()

    def get_client_by_id(self, client_id: int) -> Client | None:
        """Retourne un client par son identifiant, ou None s'il n'existe pas."""
        return self.session.execute(select(Client).where(Client.id == client_id)).scalar_one_or_none()

    def get_clients_by_commercial(self, commercial_id: int) -> list[Client]:
        """Retourne les clients dont le commercial responsable est l'employé donné."""
        return self.session.execute(select(Client).where(Client.commercial_id == commercial_id)).scalars().all()

    def create_client(self, full_name: str, email: str,
                      phone: str, company_name: str, commercial_id: int) -> Client:
        """Crée un nouveau client rattaché au commercial connecté."""
        client = Client(
            full_name=full_name,
            email=email,
            phone=phone,
            company_name=company_name,
            commercial_id=commercial_id,
        )
        self.session.add(client)
        self.session.commit()
        sentry_sdk.capture_message(f"Client créé : {client.email} (id={client.id})", level="info")
        return client

    def update_client(self, client_id: int, commercial_id: int, **kwargs) -> Client:
        """Met à jour un client. Seul le commercial responsable peut modifier ses propres clients."""
        client = self.get_client_by_id(client_id)
        if not client:
            sentry_sdk.capture_message(
                f"Tentative de modification d'un client introuvable : id={client_id}", level="error"
            )
            raise ValueError(f"Client introuvable : {client_id}")
        if client.commercial_id != commercial_id:
            sentry_sdk.capture_message(
                f"Accès refusé : employé id={commercial_id} a tenté de modifier le client id={client_id}",
                level="warning"
            )
            raise PermissionError("Vous n'êtes pas le commercial responsable de ce client.")

        for key, value in kwargs.items():
            setattr(client, key, value)

        self.session.commit()
        sentry_sdk.capture_message(f"Client modifié : id={client.id}", level="info")
        return client
