import jwt
import os
import json
import functools
from datetime import datetime, timezone, timedelta
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

SECRET_KEY = os.getenv("SECRET_KEY")
TOKEN_FILE = Path.home() / ".epicevents_token"
TOKEN_EXPIRY_HOURS = 8


def create_token(employee_id: int, department: str, role: str) -> str:
    payload = {
        "employee_id": employee_id,
        "department": department,
        "role": role,
        "exp": datetime.now(timezone.utc) + timedelta(hours=TOKEN_EXPIRY_HOURS),
    }
    return jwt.encode(payload, SECRET_KEY, algorithm="HS256")


def save_token(token: str) -> None:
    TOKEN_FILE.write_text(json.dumps({"token": token}))


def load_token() -> str | None:
    if not TOKEN_FILE.exists():
        return None
    data = json.loads(TOKEN_FILE.read_text())
    return data.get("token")


def delete_token() -> None:
    if TOKEN_FILE.exists():
        TOKEN_FILE.unlink()


def get_current_user() -> dict | None:
    token = load_token()
    if not token:
        return None
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload
    except jwt.ExpiredSignatureError:
        delete_token()
        return None
    except jwt.InvalidTokenError:
        return None


def require_auth(func):
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        user = get_current_user()
        if not user:
            print("Accès refusé : vous devez être connecté. Utilisez 'python main.py login'.")
            return
        return func(*args, **kwargs)
    return wrapper


def require_role(*roles):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            user = get_current_user()
            if not user:
                print("Accès refusé : vous devez être connecté.")
                return
            if user["department"] not in roles:
                print(f"Accès refusé : cette action est réservée aux rôles {list(roles)}.")
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator
