import sentry_sdk
from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session
from epic_events.models.contract import Contract
from epic_events.models.event import Event


class EventController:
    """Gère les opérations CRUD sur les événements."""

    def __init__(self, session: Session):
        self.session = session

    def get_all_events(self) -> list[Event]:
        """Retourne la liste de tous les événements."""
        return self.session.execute(select(Event)).scalars().all()

    def get_event_by_id(self, event_id: int) -> Event | None:
        """Retourne un événement par son identifiant, ou None s'il n'existe pas."""
        return self.session.execute(select(Event).where(Event.id == event_id)).scalar_one_or_none()

    def get_events_without_support(self) -> list[Event]:
        """Retourne les événements sans support assigné."""
        return self.session.execute(select(Event).where(Event.support_id.is_(None))).scalars().all()

    def get_events_by_support(self, support_id: int) -> list[Event]:
        """Retourne les événements dont le support responsable est l'employé donné."""
        return self.session.execute(select(Event).where(Event.support_id == support_id)).scalars().all()

    def create_event(self, title: str, start_date: datetime, end_date: datetime,
                     location: str, attendees: int, notes: str,
                     contract_id: int, commercial_id: int) -> Event:
        """Crée un événement. Le contrat doit être signé et appartenir au commercial connecté."""
        contract = self.session.execute(
            select(Contract).where(Contract.id == contract_id)
        ).scalar_one_or_none()

        if not contract:
            sentry_sdk.capture_message(
                f"Tentative de création d'événement sur un contrat introuvable : id={contract_id}", level="error"
            )
            raise ValueError(f"Contrat introuvable : {contract_id}")
        if not contract.is_signed:
            sentry_sdk.capture_message(
                f"Tentative de création d'événement sur un contrat non signé : id={contract_id}", level="warning"
            )
            raise ValueError("Impossible de créer un événement sur un contrat non signé.")
        if contract.commercial_id != commercial_id:
            sentry_sdk.capture_message(
                f"Accès refusé : employé id={commercial_id} a tenté de créer un événement "
                f"sur le contrat id={contract_id}",
                level="warning"
            )
            raise PermissionError("Vous n'êtes pas le commercial responsable de ce contrat.")
        if end_date <= start_date:
            sentry_sdk.capture_message(
                f"Tentative de création d'événement avec dates incohérentes : "
                f"start={start_date}, end={end_date}",
                level="warning"
            )
            raise ValueError("La date de fin doit être après la date de début.")

        event = Event(
            title=title,
            start_date=start_date,
            end_date=end_date,
            location=location,
            attendees=attendees,
            notes=notes,
            contract_id=contract_id,
            support_id=None,
        )
        self.session.add(event)
        self.session.commit()
        sentry_sdk.capture_message(f"Événement créé : '{title}' (id={event.id})", level="info")
        return event

    def update_event(self, event_id: int,
                     current_user_id: int, current_department: str, **kwargs) -> Event:
        """Met à jour un événement. Accessible à la gestion et au support responsable."""
        event = self.get_event_by_id(event_id)
        if not event:
            sentry_sdk.capture_message(
                f"Tentative de modification d'un événement introuvable : id={event_id}", level="error"
            )
            raise ValueError(f"Événement introuvable : {event_id}")

        if current_department == "support" and event.support_id != current_user_id:
            sentry_sdk.capture_message(
                f"Accès refusé : support id={current_user_id} a tenté de modifier l'événement id={event_id}",
                level="warning"
            )
            raise PermissionError("Vous n'êtes pas le support responsable de cet événement.")
        if current_department not in ("gestion", "support"):
            sentry_sdk.capture_message(
                f"Accès refusé : employé id={current_user_id} (département={current_department}) "
                f"a tenté de modifier l'événement id={event_id}",
                level="warning"
            )
            raise PermissionError("Vous n'avez pas les droits pour modifier cet événement.")

        for key, value in kwargs.items():
            setattr(event, key, value)

        self.session.commit()
        return event
