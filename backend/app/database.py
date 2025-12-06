from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Construction de l'URL de connexion PostgreSQL
DATABASE_USER = os.getenv("DATABASE_USER", "devops_user")
DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "devops_password_123")
DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT = os.getenv("DATABASE_PORT", "5432")
DATABASE_NAME = os.getenv("DATABASE_NAME", "devops_db")

DATABASE_URL = f"postgresql://{DATABASE_USER}:{DATABASE_PASSWORD}@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}"

print(f"📚 Connexion à: postgresql://{DATABASE_USER}:***@{DATABASE_HOST}:{DATABASE_PORT}/{DATABASE_NAME}")

# Créer l'engine
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Créer la session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base pour les modèles
Base = declarative_base()

# Dépendance pour obtenir la session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Créer toutes les tables
def create_tables():
    Base.metadata.create_all(bind=engine)
