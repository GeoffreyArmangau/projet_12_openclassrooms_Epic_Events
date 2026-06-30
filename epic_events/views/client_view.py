import click
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session
from epic_events.auth.auth import get_current_user, require_auth, require_role
from epic_events.controllers.client_controller import ClientController
from epic_events.models.base import engine

console = Console()


@click.group()
def client():
    """Commandes de gestion des clients."""
    pass


@client.command()
@require_auth
@click.option("--mine", is_flag=True, help="Uniquement mes clients")
def list(mine):
    """Affiche la liste des clients. Avec --mine, filtre sur les clients du commercial connecté."""
    user = get_current_user()
    with Session(engine) as session:
        ctrl = ClientController(session)
        clients = ctrl.get_clients_by_commercial(user["employee_id"]) if mine else ctrl.get_all_clients()
        table = Table(title="Clients")
        table.add_column("ID", style="cyan")
        table.add_column("Nom", style="white")
        table.add_column("Email", style="white")
        table.add_column("Téléphone", style="white")
        table.add_column("Entreprise", style="yellow")
        for c in clients:
            table.add_row(str(c.id), c.full_name, c.email,
                          c.phone or "", c.company_name or "")
        console.print(table)


@client.command()
@require_role("commercial")
@click.option("--name", prompt="Nom complet")
@click.option("--email", prompt="Email")
@click.option("--phone", prompt="Téléphone")
@click.option("--company", prompt="Entreprise")
def create(name, email, phone, company):
    """Crée un nouveau client rattaché au commercial connecté (réservé aux commerciaux)."""
    user = get_current_user()
    with Session(engine) as session:
        try:
            c = ClientController(session).create_client(
                full_name=name,
                email=email,
                phone=phone,
                company_name=company,
                commercial_id=user["employee_id"],
            )
            console.print(f"[green]Client créé : {c.full_name}[/green]")
        except Exception as e:
            console.print(f"[red]Erreur : {e}[/red]")


@client.command()
@require_role("commercial")
@click.argument("client_id", type=int)
@click.option("--name", default=None)
@click.option("--email", default=None)
@click.option("--phone", default=None)
@click.option("--company", default=None)
def update(client_id, name, email, phone, company):
    """Met à jour un client. Seul le commercial responsable peut modifier ses clients."""
    user = get_current_user()
    kwargs = {}
    if name:
        kwargs["full_name"] = name
    if email:
        kwargs["email"] = email
    if phone:
        kwargs["phone"] = phone
    if company:
        kwargs["company_name"] = company

    with Session(engine) as session:
        try:
            c = ClientController(session).update_client(client_id, user["employee_id"], **kwargs)
            console.print(f"[green]Client mis à jour : {c.full_name}[/green]")
        except (ValueError, PermissionError) as e:
            console.print(f"[red]Erreur : {e}[/red]")
