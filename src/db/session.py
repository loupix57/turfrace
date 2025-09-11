from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from src.config.settings import DATABASE_URL

# For SQLite, check_same_thread False for multi-threaded contexts
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db():
	"""Dependency-style generator for FastAPI or general use."""
	db = SessionLocal()
	try:
		yield db
	finally:
		db.close()