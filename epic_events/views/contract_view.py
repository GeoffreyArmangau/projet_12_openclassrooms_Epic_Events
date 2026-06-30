import click
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session
from epic_events.auth.auth import get_current_user, require_auth, require_role
from epic_events.controllers.contract_controller import ContractController
from epic_events.models.base import engine

console = Console()


@click.group()
def contract():
    """Commandes de gestion des contrats."""
    pass


@contract.command()
@require_auth
@click.option("--unsigned", is_flag=True, help="Contrats non signés")
@click.option("--unpaid", is_flag=True, help="Contrats non entièrement payés")
def list(unsigned, unpaid):
    """Affiche la liste des contrats. Filtrable par statut avec --unsigned ou --unpaid."""
    with Session(engine) as session:
        ctrl = ContractController(session)
        if unsigned:
            contracts = ctrl.get_unsigned_contracts()
        elif unpaid:
            contracts = ctrl.get_unpaid_contracts()
        else:
            contracts = ctrl.get_all_contracts()

        table = Table(title="Contrats")
        table.add_column("ID", style="cyan")
        table.add_column("Client ID", style="white")
        table.add_column("Montant total", style="yellow")
        table.add_column("Restant", style="yellow")
        table.add_column("Signé", style="green")
        for c in contracts:
            signed = "[green]Oui[/green]" if c.is_signed else "[red]Non[/red]"
            table.add_row(str(c.id), str(c.client_id),
                          str(c.total_amount), str(c.remaining_amount), signed)
        console.print(table)


@contract.command()
@require_role("gestion")
@click.option("--client-id", prompt="ID client", type=int)
@click.option("--commercial-id", prompt="ID commercial", type=int)
@click.option("--total", prompt="Montant total", type=float)
@click.option("--remaining", prompt="Montant restant", type=float)
def create(client_id, commercial_id, total, remaining):
    """Crée un nouveau contrat (réservé à la gestion)."""
    with Session(engine) as session:
        try:
            c = ContractController(session).create_contract(
                client_id=client_id,
                commercial_id=commercial_id,
                total_amount=total,
                remaining_amount=remaining,
            )
            console.print(f"[green]Contrat #{c.id} créé.[/green]")
        except ValueError as e:
            console.print(f"[red]Erreur : {e}[/red]")


@contract.command()
@require_auth
@click.argument("contract_id", type=int)
@click.option("--total", default=None, type=float)
@click.option("--remaining", default=None, type=float)
@click.option("--signed", is_flag=True, default=None)
def update(contract_id, total, remaining, signed):
    """Met à jour un contrat. Accessible à la gestion et au commercial responsable."""
    user = get_current_user()
    kwargs = {}
    if total is not None:
        kwargs["total_amount"] = total
    if remaining is not None:
        kwargs["remaining_amount"] = remaining
    if signed:
        kwargs["is_signed"] = True

    with Session(engine) as session:
        try:
            c = ContractController(session).update_contract(
                contract_id=contract_id,
                current_user_id=user["employee_id"],
                current_department=user["department"],
                **kwargs,
            )
            console.print(f"[green]Contrat #{c.id} mis à jour.[/green]")
        except (ValueError, PermissionError) as e:
            console.print(f"[red]Erreur : {e}[/red]")
