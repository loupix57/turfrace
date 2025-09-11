from sqlalchemy.orm import declarative_base, relationship
from sqlalchemy import Column, Integer, String, Float, Date, ForeignKey, UniqueConstraint

Base = declarative_base()


class Track(Base):
	__tablename__ = "tracks"
	id = Column(Integer, primary_key=True, index=True)
	name = Column(String, unique=True, index=True, nullable=False)
	country = Column(String, nullable=True)
	races = relationship("Race", back_populates="track")


class Horse(Base):
	__tablename__ = "horses"
	id = Column(Integer, primary_key=True, index=True)
	name = Column(String, unique=True, index=True, nullable=False)
	sex = Column(String, nullable=True)
	birth_year = Column(Integer, nullable=True)
	entries = relationship("Entry", back_populates="horse")


class Jockey(Base):
	__tablename__ = "jockeys"
	id = Column(Integer, primary_key=True, index=True)
	name = Column(String, unique=True, index=True, nullable=False)
	entries = relationship("Entry", back_populates="jockey")


class Trainer(Base):
	__tablename__ = "trainers"
	id = Column(Integer, primary_key=True, index=True)
	name = Column(String, unique=True, index=True, nullable=False)
	entries = relationship("Entry", back_populates="trainer")


class Race(Base):
	__tablename__ = "races"
	id = Column(Integer, primary_key=True, index=True)
	external_id = Column(String, index=True, nullable=True)
	date = Column(Date, index=True, nullable=False)
	distance = Column(Integer, nullable=True)
	surface = Column(String, nullable=True)
	bet_type = Column(String, nullable=True)  # quinte, quarte, tierce, etc.
	track_id = Column(Integer, ForeignKey("tracks.id"), nullable=True)
	track = relationship("Track", back_populates="races")
	entries = relationship("Entry", back_populates="race", cascade="all, delete-orphan")
	__table_args__ = (UniqueConstraint("external_id", name="uq_race_external"),)


class Entry(Base):
	__tablename__ = "entries"
	id = Column(Integer, primary_key=True, index=True)
	race_id = Column(Integer, ForeignKey("races.id"), nullable=False)
	horse_id = Column(Integer, ForeignKey("horses.id"), nullable=False)
	jockey_id = Column(Integer, ForeignKey("jockeys.id"), nullable=True)
	trainer_id = Column(Integer, ForeignKey("trainers.id"), nullable=True)
	odds = Column(Float, nullable=True)
	position = Column(Integer, nullable=True)

	race = relationship("Race", back_populates="entries")
	horse = relationship("Horse", back_populates="entries")
	jockey = relationship("Jockey", back_populates="entries")
	trainer = relationship("Trainer", back_populates="entries")
	__table_args__ = (UniqueConstraint("race_id", "horse_id", name="uq_entry_race_horse"),)