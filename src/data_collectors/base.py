from abc import ABC, abstractmethod
from typing import Any, Dict, Optional
import pandas as pd


class BaseDataSource(ABC):
	"""Interface de base pour une source de données TurfRace."""

	name: str = "base"

	@abstractmethod
	def fetch_races(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		"""Retourne un DataFrame des courses pour une date/hippodrome donnés."""
		raise NotImplementedError

	@abstractmethod
	def fetch_results(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		"""Retourne un DataFrame des résultats de courses."""
		raise NotImplementedError

	def normalize_columns(self, df: pd.DataFrame) -> pd.DataFrame:
		"""Normalise quelques colonnes clés pour uniformiser entre sources."""
		if df.empty:
			return df
		mapping = {
			"horse": "horse_name",
			"cheval": "horse_name",
			"jockey_name": "jockey",
			"entraineur": "trainer",
			"bet": "bet_type",
			"pari": "bet_type",
		}
		df = df.rename(columns=mapping)
		# Normaliser les valeurs de bet_type
		if "bet_type" in df.columns:
			df["bet_type"] = df["bet_type"].astype(str).str.lower().str.strip()
			aliases = {
				"quinte": "quinte",
				"quinté": "quinte",
				"quarte": "quarte",
				"quarté": "quarte",
				"tierce": "tierce",
				"tiercé": "tierce",
			}
			df["bet_type"] = df["bet_type"].map(lambda v: aliases.get(v, v))
		return df