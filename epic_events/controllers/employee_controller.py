import sentry_sdk
from sqlalchemy import select
from sqlalchemy.orm import Session
from epic_events.models.department import Department
from epic_events.models.employee import Employee


class EmployeeController:
    """Gère les opérations CRUD sur les employés."""

    def __init__(self, session: Session):
        self.session = session

    def get_all_employees(self) -> list[Employee]:
        """Retourne la liste de tous les employés."""
        return self.session.execute(select(Employee)).scalars().all()

    def get_employee_by_id(self, employee_id: int) -> Employee | None:
        """Retourne un employé par son identifiant, ou None s'il n'existe pas."""
        return self.session.execute(select(Employee).where(Employee.id == employee_id)).scalar_one_or_none()

    def get_employee_by_email(self, email: str) -> Employee | None:
        """Retourne un employé par son email, ou None s'il n'existe pas."""
        return self.session.execute(select(Employee).where(Employee.email == email)).scalar_one_or_none()

    def create_employee(self, employee_number: str, full_name: str,
                        email: str, password: str, department_name: str,
                        role: str = "standard") -> Employee:
        """Crée un nouvel employé et le rattache à un département existant."""
        if role not in ("standard", "manager"):
            sentry_sdk.capture_message(
                f"Tentative de création d'employé avec rôle invalide : '{role}'", level="warning"
            )
            raise ValueError("Rôle invalide : choisissez 'standard' ou 'manager'.")

        department = self.session.execute(
            select(Department).where(Department.name == department_name)
        ).scalar_one_or_none()
        if not department:
            sentry_sdk.capture_message(
                f"Tentative de création d'employé avec département introuvable : '{department_name}'", level="error"
            )
            raise ValueError(f"Département introuvable : {department_name}")

        employee = Employee(
            employee_number=employee_number,
            full_name=full_name,
            email=email,
            role=role,
            department_id=department.id,
        )
        employee.set_password(password)
        self.session.add(employee)
        self.session.commit()
        sentry_sdk.capture_message(f"Employé créé : {employee.email} (id={employee.id})", level="info")
        return employee

    def update_employee(self, employee_id: int, **kwargs) -> Employee:
        """Met à jour les champs d'un employé. Gère le mot de passe et le département séparément."""
        employee = self.get_employee_by_id(employee_id)
        if not employee:
            sentry_sdk.capture_message(
                f"Tentative de modification d'un employé introuvable : id={employee_id}", level="error"
            )
            raise ValueError(f"Employé introuvable : {employee_id}")
        if "password" in kwargs:
            employee.set_password(kwargs.pop("password"))
        if "department_name" in kwargs:
            department = self.session.execute(
                select(Department).where(Department.name == kwargs.pop("department_name"))
            ).scalar_one_or_none()
            if not department:
                sentry_sdk.capture_message(
                    f"Tentative de modification d'employé avec département introuvable", level="error"
                )
                raise ValueError("Département introuvable")
            employee.department_id = department.id

        for key, value in kwargs.items():
            setattr(employee, key, value)

        self.session.commit()
        sentry_sdk.capture_message(f"Employé modifié : id={employee.id}", level="info")
        return employee

    def delete_employee(self, employee_id: int) -> None:
        """Supprime un employé. Réservé aux managers (contrôle effectué dans la vue)."""
        employee = self.get_employee_by_id(employee_id)
        if not employee:
            sentry_sdk.capture_message(
                f"Tentative de suppression d'un employé introuvable : id={employee_id}", level="error"
            )
            raise ValueError(f"Employé introuvable : {employee_id}")
        self.session.delete(employee)
        self.session.commit()
        sentry_sdk.capture_message(f"Employé supprimé : id={employee_id}", level="info")
