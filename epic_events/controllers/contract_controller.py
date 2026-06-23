import sentry_sdk
from sqlalchemy.orm import Session
from sqlalchemy import select
from epic_events.models.contract import Contract


class ContractController:
    def __init__(self, session: Session):
        self.session = session

    def get_all_contracts(self) -> list[Contract]:
        return self.session.execute(select(Contract)).scalars().all()

    def get_contract_by_id(self, contract_id: int) -> Contract | None:
        return self.session.execute(select(Contract).where(Contract.id == contract_id)).scalar_one_or_none()

    def get_unsigned_contracts(self) -> list[Contract]:
        return self.session.execute(select(Contract).where(Contract.is_signed.is_(False))).scalars().all()

    def get_unpaid_contracts(self) -> list[Contract]:
        return self.session.execute(select(Contract).where(Contract.remaining_amount > 0)).scalars().all()

    def get_contracts_by_commercial(self, commercial_id: int) -> list[Contract]:
        return self.session.execute(select(Contract).where(Contract.commercial_id == commercial_id)).scalars().all()

    def create_contract(self, client_id: int, commercial_id: int,
                        total_amount: float, remaining_amount: float) -> Contract:
        if remaining_amount > total_amount:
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
        return contract

    def update_contract(self, contract_id: int,
                        current_user_id: int, current_department: str, **kwargs) -> Contract:
        contract = self.get_contract_by_id(contract_id)
        if not contract:
            raise ValueError(f"Contrat introuvable : {contract_id}")
        if current_department != "gestion" and contract.commercial_id != current_user_id:
            raise PermissionError("Vous n'avez pas les droits pour modifier ce contrat.")

        signing = kwargs.get("is_signed") is True and not contract.is_signed

        for key, value in kwargs.items():
            setattr(contract, key, value)

        self.session.commit()
        if signing:
            sentry_sdk.capture_message(f"Contrat signé : id={contract.id} (client_id={contract.client_id})", level="info")
        return contract
