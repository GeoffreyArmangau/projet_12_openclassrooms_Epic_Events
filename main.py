import click
from sqlalchemy.orm import Session
from epic_events.models.base import engine
from epic_events.models.employee import Employee
from epic_events.auth.auth import create_token, save_token, delete_token, get_current_user


@click.group()
def cli():
    pass


@cli.command()
@click.option("--email", prompt="Email", help="Votre adresse email")
@click.option("--password", prompt="Mot de passe", hide_input=True, help="Votre mot de passe")
def login(email, password):
    with Session(engine) as session:
        employee = session.query(Employee).filter_by(email=email).first()

        if not employee or not employee.verify_password(password):
            click.echo("Email ou mot de passe incorrect.")
            return

        token = create_token(employee.id, employee.department.name)
        save_token(token)
        click.echo(f"Bienvenue {employee.full_name} ({employee.department.name}) !")


@cli.command()
def logout():
    delete_token()
    click.echo("Déconnecté.")


@cli.command()
def whoami():
    user = get_current_user()
    if not user:
        click.echo("Vous n'êtes pas connecté.")
        return
    click.echo(f"Connecté en tant qu'employé #{user['employee_id']} — département : {user['department']}")


if __name__ == "__main__":
    cli()
