import functools
import json
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path

import jwt
from dotenv import load_dotenv
from rich.console import Console

console = Console()

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
TOKEN_FILE = Path.home() / ".epicevents_token"
TOKEN_EXPIRY_HOURS = 8


def create_token(employee_id: int, department: str, role: str) -> str:
    """Génère un JWT contenant l'identifiant, le département et le rôle de l'employé."""
    payload = {
        "employee_id": employee_id,
        "department": department,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRY_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def save_token(token: str) -> None:
    """Sauvegarde le token JWT dans un fichier local (~/.epicevents_token)."""
    TOKEN_FILE.write_text(json.dumps({"token": token}))


def load_token() -> str | None:
    """Charge le token JWT depuis le fichier local, ou retourne None s'il n'existe pas."""
    if not TOKEN_FILE.exists():
        return None
    data = json.loads(TOKEN_FILE.read_text())
    return data.get("token")


def delete_token() -> None:
    """Supprime le fichier de token (déconnexion)."""
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()


def get_current_user() -> dict | None:
    """Décode le token JWT et retourne le payload, ou None si absent ou expiré."""
    token = load_token()
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        # Token expiré : on le supprime automatiquement
        delete_token()
        return None
    except jwt.InvalidTokenError:
        return None


def require_auth(func):
    """Décorateur : bloque la commande si l'utilisateur n'est pas connecté."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            console.print("[red]Accès refusé : vous devez être connecté. Utilisez 'python main.py login'.[/red]")
            return
        return func(*args, **kwargs)
    return wrapper


def require_role(*roles):
    """Décorateur : bloque la commande si le département de l'utilisateur n'est pas autorisé."""
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                console.print("[red]Accès refusé : vous devez être connecté.[/red]")
                return
            if user["department"] not in roles:
                console.print(f"[red]Accès refusé : cette action est réservée aux rôles {list(roles)}.[/red]")
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator
