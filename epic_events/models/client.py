from datetime import datetime, timezone
from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from epic_events.models.base import Base


class Client(Base):
    """Représente un client géré par un commercial Epic Events."""

    __tablename__ = "clients"

    id: Mapped[int] = mapped_column(primary_key=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    phone: Mapped[str] = mapped_column(String(30), nullable=True)
    company_name: Mapped[str] = mapped_column(String(150), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    # updated_at se met à jour automatiquement à chaque modification via onupdate
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc)
    )

    commercial_id: Mapped[int] = mapped_column(Integer, ForeignKey("employees.id"), nullable=False)

    commercial: Mapped["Employee"] = relationship(back_populates="clients")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="client")

    def __repr__(self):
        return f"Client(id={self.id}, name={self.full_name}, company={self.company_name})"
