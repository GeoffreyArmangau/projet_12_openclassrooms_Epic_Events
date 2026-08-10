import sentry_sdk
from sqlalchemy import select
from sqlalchemy.orm import Session
from epic_events.models.contract import Contract


class ContractController:
    """Gère les opérations CRUD sur les contrats."""

    def __init__(self, session: Session):
        self.session = session

    def get_all_contracts(self) -> list[Contract]:
        """Retourne la liste de tous les contrats."""
        return self.session.execute(select(Contract)).scalars().all()

    def get_contract_by_id(self, contract_id: int) -> Contract | None:
        """Retourne un contrat par son identifiant, ou None s'il n'existe pas."""
        return self.session.execute(select(Contract).where(Contract.id == contract_id)).scalar_one_or_none()

    def get_unsigned_contracts(self) -> list[Contract]:
        """Retourne les contrats non encore signés."""
        return self.session.execute(select(Contract).where(Contract.is_signed.is_(False))).scalars().all()

    def get_unpaid_contracts(self) -> list[Contract]:
        """Retourne les contrats dont le solde restant est supérieur à zéro."""
        return self.session.execute(select(Contract).where(Contract.remaining_amount > 0)).scalars().all()

    def get_contracts_by_commercial(self, commercial_id: int) -> list[Contract]:
        """Retourne les contrats gérés par un commercial donné."""
        return self.session.execute(select(Contract).where(Contract.commercial_id == commercial_id)).scalars().all()

    def create_contract(self, client_id: int, commercial_id: int,
                        total_amount: float, remaining_amount: float) -> Contract:
        """Crée un nouveau contrat. Le montant restant ne peut pas dépasser le total."""
        if remaining_amount > total_amount:
            sentry_sdk.capture_message(
                f"Tentative de création de contrat avec montant restant ({remaining_amount}) "
                f"supérieur au total ({total_amount})",
                level="warning"
            )
            raise ValueError("Le montant restant ne peut pas dépasser le montant total.")

        contract = Contract(
            client_id=client_id,
            commercial_id=commercial_id,
            total_amount=total_amount,
            remaining_amount=remaining_amount,
            is_signed=False,
        )
        self.session.add(contract)
        self.session.commit()
        sentry_sdk.capture_message(
            f"Contrat créé : id={contract.id} (client_id={client_id}, total={total_amount})", level="info"
        )
        return contract

    def update_contract(self, contract_id: int,
                        current_user_id: int, current_department: str, **kwargs) -> Contract:
        """Met à jour un contrat. Accessible à la gestion et au commercial responsable.
        Log Sentry si le contrat passe de non signé à signé."""
        contract = self.get_contract_by_id(contract_id)
        if not contract:
            sentry_sdk.capture_message(
                f"Tentative de modification d'un contrat introuvable : id={contract_id}", level="error"
            )
            raise ValueError(f"Contrat introuvable : {contract_id}")
        if current_department != "gestion" and contract.commercial_id != current_user_id:
            sentry_sdk.capture_message(
                f"Accès refusé : employé id={current_user_id} a tenté de modifier le contrat id={contract_id}",
                level="warning"
            )
            raise PermissionError("Vous n'avez pas les droits pour modifier ce contrat.")

        # On détecte la signature avant d'appliquer les changements
        signing = kwargs.get("is_signed") is True and not contract.is_signed

        for key, value in kwargs.items():
            setattr(contract, key, value)

        self.session.commit()
        if signing:
            sentry_sdk.capture_message(
                f"Contrat signé : id={contract.id} (client_id={contract.client_id})", level="info"
            )
        return contract
