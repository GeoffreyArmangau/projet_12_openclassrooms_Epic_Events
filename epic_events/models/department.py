from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import String
from epic_events.models.base import Base


class Department(Base):
    __tablename__ = "departments"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)

    employees: Mapped[list["Employee"]] = relationship(back_populates="department")

    def __repr__(self):
        return f"Department(id={self.id}, name={self.name})"
