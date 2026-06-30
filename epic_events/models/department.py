from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from epic_events.models.base import Base


class Department(Base):
    """Représente un département de l'entreprise (commercial, support, gestion)."""

    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)

    # Employés rattachés à ce département
    employees: Mapped[list["Employee"]] = relationship(back_populates="department")

    def __repr__(self):
        return f"Department(id={self.id}, name={self.name})"
