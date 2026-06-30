import os
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase

load_dotenv()


class Base(DeclarativeBase):
    """Classe de base partagée par tous les modèles SQLAlchemy."""
    pass


# Moteur de connexion à la base de données, configuré via DATABASE_URL dans .env
engine = create_engine(os.getenv("DATABASE_URL"))
