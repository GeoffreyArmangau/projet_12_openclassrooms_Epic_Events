from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String, Integer, ForeignKey, DateTime
from datetime import datetime, timezone
from epic_events.models.base import Base


class Employee(Base):
    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_number: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id"), nullable=False)

    department: Mapped["Department"] = relationship(back_populates="employees")
    clients: Mapped[list["Client"]] = relationship(back_populates="commercial")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="commercial")
    events: Mapped[list["Event"]] = relationship(back_populates="support")

    def __repr__(self):
        return f"Employee(id={self.id}, name={self.full_name}, email={self.email})"
