from src.db.session import engine
from src.db.models import Base


def init_db() -> None:
	Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
	init_db()
	print("SQLite initialisé.")