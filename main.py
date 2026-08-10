import os
import click
import sentry_sdk
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from epic_events.auth.auth import create_token, delete_token, get_current_user, require_auth, save_token
from epic_events.models.base import engine
from epic_events.models.employee import Employee
from epic_events.views.client_view import client
from epic_events.views.contract_view import contract
from epic_events.views.employee_view import employee
from epic_events.views.event_view import event

load_dotenv()
sentry_sdk.init(dsn=os.getenv("SENTRY_DSN"), traces_sample_rate=1.0)


@click.group()
def cli():
    pass


@cli.command()
@click.option("--email", prompt="Email")
@click.option("--password", prompt="Mot de passe", hide_input=True)
def login(email, password):
    with Session(engine) as session:
        emp = session.query(Employee).filter_by(email=email).first()
        if not emp or not emp.verify_password(password):
            sentry_sdk.capture_message(
                f"Tentative de connexion échouée pour l'email : {email}", level="warning"
            )
            click.echo("Email ou mot de passe incorrect.")
            return
        token = create_token(emp.id, emp.department.name, emp.role)
        save_token(token)
        sentry_sdk.capture_message(f"Connexion réussie : {emp.email} (id={emp.id})", level="info")
        click.echo(f"Bienvenue {emp.full_name} ({emp.department.name}) !")


@cli.command()
def logout():
    delete_token()
    click.echo("Déconnecté.")


@cli.command()
@require_auth
def whoami():
    user = get_current_user()
    click.echo(f"Connecté en tant qu'employé #{user['employee_id']} — département : {user['department']}")


cli.add_command(employee)
cli.add_command(client)
cli.add_command(contract)
cli.add_command(event)

if __name__ == "__main__":
    cli()
