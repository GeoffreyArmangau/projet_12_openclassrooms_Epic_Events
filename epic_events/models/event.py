from datetime import datetime
from typing import Optional
from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from epic_events.models.base import Base


class Event(Base):
    """Représente un événement organisé par Epic Events pour un client."""

    __tablename__ = "events"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    start_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    end_date: Mapped[datetime] = mapped_column(DateTime, nullable=False)
    location: Mapped[Optional[str]] = mapped_column(String(300), nullable=True)
    attendees: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    contract_id: Mapped[int] = mapped_column(Integer, ForeignKey("contracts.id"), nullable=False)
    # support_id est nullable : l'événement peut ne pas encore avoir de support assigné
    support_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("employees.id"), nullable=True)

    contract: Mapped["Contract"] = relationship(back_populates="events")
    support: Mapped[Optional["Employee"]] = relationship(back_populates="events")

    def __repr__(self):
        return f"Event(id={self.id}, title={self.title}, start={self.start_date})"
