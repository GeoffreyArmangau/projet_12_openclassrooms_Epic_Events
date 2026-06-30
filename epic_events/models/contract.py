from datetime import datetime, timezone
from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, Numeric
from sqlalchemy.orm import Mapped, mapped_column, relationship
from epic_events.models.base import Base


class Contract(Base):
    """Représente un contrat entre un client et Epic Events."""

    __tablename__ = "contracts"

    id: Mapped[int] = mapped_column(primary_key=True)
    total_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    remaining_amount: Mapped[float] = mapped_column(Numeric(12, 2), nullable=False)
    # is_signed passe à True quand le client a signé le contrat
    is_signed: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    client_id: Mapped[int] = mapped_column(Integer, ForeignKey("clients.id"), nullable=False)
    commercial_id: Mapped[int] = mapped_column(Integer, ForeignKey("employees.id"), nullable=False)

    client: Mapped["Client"] = relationship(back_populates="contracts")
    commercial: Mapped["Employee"] = relationship(back_populates="contracts")
    events: Mapped[list["Event"]] = relationship(back_populates="contract")

    def __repr__(self):
        return f"Contract(id={self.id}, client={self.client_id}, signed={self.is_signed})"
