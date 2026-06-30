import click
from datetime import datetime, timezone
from rich.console import Console
from rich.table import Table
from sqlalchemy.orm import Session
from epic_events.auth.auth import get_current_user, require_auth, require_role
from epic_events.controllers.event_controller import EventController
from epic_events.models.base import engine

console = Console()


@click.group()
def event():
    """Commandes de gestion des événements."""
    pass


@event.command()
@require_auth
@click.option("--no-support", is_flag=True, help="Événements sans support assigné")
@click.option("--mine", is_flag=True, help="Mes événements (support)")
def list(no_support, mine):
    """Affiche la liste des événements. Filtrable avec --no-support ou --mine."""
    user = get_current_user()
    with Session(engine) as session:
        ctrl = EventController(session)
        if no_support:
            events = ctrl.get_events_without_support()
        elif mine:
            events = ctrl.get_events_by_support(user["employee_id"])
        else:
            events = ctrl.get_all_events()

        table = Table(title="Événements")
        table.add_column("ID", style="cyan")
        table.add_column("Titre", style="white")
        table.add_column("Début", style="yellow")
        table.add_column("Fin", style="yellow")
        table.add_column("Lieu", style="white")
        table.add_column("Participants", style="white")
        table.add_column("Support ID", style="green")
        for e in events:
            table.add_row(
                str(e.id), e.title,
                e.start_date.strftime("%d/%m/%Y %H:%M"),
                e.end_date.strftime("%d/%m/%Y %H:%M"),
                e.location or "",
                str(e.attendees or ""),
                str(e.support_id) if e.support_id else "[red]Non assigné[/red]",
            )
        console.print(table)


@event.command()
@require_role("commercial")
@click.option("--title", prompt="Titre")
@click.option("--start", prompt="Date début (JJ/MM/AAAA HH:MM)")
@click.option("--end", prompt="Date fin (JJ/MM/AAAA HH:MM)")
@click.option("--location", prompt="Lieu")
@click.option("--attendees", prompt="Nombre de participants", type=int)
@click.option("--notes", prompt="Notes", default="")
@click.option("--contract-id", prompt="ID contrat", type=int)
def create(title, start, end, location, attendees, notes, contract_id):
    """Crée un événement sur un contrat signé (réservé aux commerciaux)."""
    user = get_current_user()
    try:
        start_date = datetime.strptime(start, "%d/%m/%Y %H:%M").replace(tzinfo=timezone.utc)
        end_date = datetime.strptime(end, "%d/%m/%Y %H:%M").replace(tzinfo=timezone.utc)
    except ValueError:
        console.print("[red]Format de date invalide. Utilisez JJ/MM/AAAA HH:MM[/red]")
        return

    with Session(engine) as session:
        try:
            e = EventController(session).create_event(
                title=title,
                start_date=start_date,
                end_date=end_date,
                location=location,
                attendees=attendees,
                notes=notes,
                contract_id=contract_id,
                commercial_id=user["employee_id"],
            )
            console.print(f"[green]Événement créé : {e.title}[/green]")
        except (ValueError, PermissionError) as e:
            console.print(f"[red]Erreur : {e}[/red]")


@event.command()
@require_auth
@click.argument("event_id", type=int)
@click.option("--support-id", default=None, type=int)
@click.option("--location", default=None)
@click.option("--attendees", default=None, type=int)
@click.option("--notes", default=None)
def update(event_id, support_id, location, attendees, notes):
    """Met à jour un événement. Accessible à la gestion et au support responsable."""
    user = get_current_user()
    kwargs = {}
    if support_id is not None:
        kwargs["support_id"] = support_id
    if location:
        kwargs["location"] = location
    if attendees is not None:
        kwargs["attendees"] = attendees
    if notes:
        kwargs["notes"] = notes

    with Session(engine) as session:
        try:
            e = EventController(session).update_event(
                event_id=event_id,
                current_user_id=user["employee_id"],
                current_department=user["department"],
                **kwargs,
            )
            console.print(f"[green]Événement #{e.id} mis à jour.[/green]")
        except (ValueError, PermissionError) as e:
            console.print(f"[red]Erreur : {e}[/red]")
