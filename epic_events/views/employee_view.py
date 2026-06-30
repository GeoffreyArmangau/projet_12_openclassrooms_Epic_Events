import click
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session
from epic_events.models.base import engine
from epic_events.controllers.employee_controller import EmployeeController
from epic_events.auth.auth import require_auth, require_role, get_current_user

console = Console()


@click.group()
def employee():
    pass


@employee.command()
@require_auth
def list():
    with Session(engine) as session:
        employees = EmployeeController(session).get_all_employees()
        table = Table(title="Employés")
        table.add_column("ID", style="cyan")
        table.add_column("Numéro", style="cyan")
        table.add_column("Nom", style="white")
        table.add_column("Email", style="white")
        table.add_column("Département", style="green")
        for emp in employees:
            table.add_row(str(emp.id), emp.employee_number, emp.full_name,
                          emp.email, emp.department.name)
        console.print(table)


@employee.command()
@require_role("gestion")
@click.option("--number", prompt="Numéro employé")
@click.option("--name", prompt="Nom complet")
@click.option("--email", prompt="Email")
@click.option("--password", prompt="Mot de passe", hide_input=True, confirmation_prompt=True)
@click.option("--department", prompt="Département (commercial/support/gestion)")
@click.option("--role", default="standard", show_default=True,
              type=click.Choice(["standard", "manager"]), help="Rôle de l'employé")
def create(number, name, email, password, department, role):
    with Session(engine) as session:
        try:
            emp = EmployeeController(session).create_employee(
                employee_number=number,
                full_name=name,
                email=email,
                password=password,
                department_name=department,
                role=role,
            )
            console.print(f"[green]Employé créé : {emp.full_name} ({emp.department.name})[/green]")
        except ValueError as e:
            console.print(f"[red]Erreur : {e}[/red]")


@employee.command()
@require_role("gestion")
@click.argument("employee_id", type=int)
@click.option("--name", default=None)
@click.option("--email", default=None)
@click.option("--department", default=None)
@click.option("--password", default=None, hide_input=True)
def update(employee_id, name, email, department, password):
    kwargs = {}
    if name:
        kwargs["full_name"] = name
    if email:
        kwargs["email"] = email
    if department:
        kwargs["department_name"] = department
    if password:
        kwargs["password"] = password

    with Session(engine) as session:
        try:
            emp = EmployeeController(session).update_employee(employee_id, **kwargs)
            console.print(f"[green]Employé mis à jour : {emp.full_name}[/green]")
        except (ValueError, PermissionError) as e:
            console.print(f"[red]Erreur : {e}[/red]")


@employee.command()
@require_role("gestion")
@click.argument("employee_id", type=int)
def delete(employee_id):
    user = get_current_user()
    if user.get("role") != "manager":
        console.print("[red]Accès refusé : seul un manager peut supprimer un employé.[/red]")
        return
    with Session(engine) as session:
        try:
            EmployeeController(session).delete_employee(employee_id)
            console.print(f"[green]Employé #{employee_id} supprimé.[/green]")
        except ValueError as e:
            console.print(f"[red]Erreur : {e}[/red]")
