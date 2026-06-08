from sqlalchemy.orm import Session
from epic_events.models.base import engine
from epic_events.models.department import Department
from epic_events.models.employee import Employee


def seed():
    with Session(engine) as session:
        if session.query(Department).count() > 0:
            print("Les données existent déjà.")
            return

        commercial = Department(name="commercial")
        support = Department(name="support")
        gestion = Department(name="gestion")
        session.add_all([commercial, support, gestion])
        session.flush()

        admin = Employee(
            employee_number="EMP001",
            full_name="Admin Gestion",
            email="admin@epicevents.com",
            department_id=gestion.id,
        )
        admin.set_password("Admin1234!")
        session.add(admin)

        session.commit()
        print("Départements et employé admin créés avec succès.")
        print(f"  Email    : admin@epicevents.com")
        print(f"  Password : Admin1234!")


if __name__ == "__main__":
    seed()
