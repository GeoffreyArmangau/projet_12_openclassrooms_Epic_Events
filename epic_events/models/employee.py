from datetime import datetime, timezone
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError
from sqlalchemy import DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from epic_events.models.base import Base

ph = PasswordHasher()


class Employee(Base):
    """Représente un employé de l'entreprise Epic Events."""

    __tablename__ = "employees"

    id: Mapped[int] = mapped_column(primary_key=True)
    employee_number: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    full_name: Mapped[str] = mapped_column(String(150), nullable=False)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    # Rôle interne : "standard" ou "manager" (seul le manager peut supprimer un employé)
    role: Mapped[str] = mapped_column(String(50), nullable=False, default="standard")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    department_id: Mapped[int] = mapped_column(Integer, ForeignKey("departments.id"), nullable=False)

    department: Mapped["Department"] = relationship(back_populates="employees")
    clients: Mapped[list["Client"]] = relationship(back_populates="commercial")
    contracts: Mapped[list["Contract"]] = relationship(back_populates="commercial")
    events: Mapped[list["Event"]] = relationship(back_populates="support")

    def set_password(self, password: str) -> None:
        """Hache le mot de passe avec argon2 et le stocke."""
        self.password_hash = ph.hash(password)

    def verify_password(self, password: str) -> bool:
        """Vérifie le mot de passe en clair contre le hash stocké."""
        try:
            return ph.verify(self.password_hash, password)
        except VerifyMismatchError:
            return False

    def __repr__(self):
        return f"Employee(id={self.id}, name={self.full_name}, email={self.email})"
