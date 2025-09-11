from typing import Optional
import pandas as pd

from src.data_collectors.base import BaseDataSource
from src.utils.http import build_retrying_session, ThrottleController


class EquidiaAdapter(BaseDataSource):
	name = "equidia"

	def __init__(self, throttle_seconds: float = 0.5):
		self.session = build_retrying_session(user_agent="TurfRaceBot/1.0 (equidia)")
		self.throttle = ThrottleController(min_interval_seconds=throttle_seconds)

	def fetch_races(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		data = {
			"race_id": ["EQ_R1", "EQ_R2"],
			"horse_name": ["Cheval E A", "Cheval E B"],
			"jockey": ["E J1", "E J2"],
			"trainer": ["E T1", "E T2"],
			"odds": [2.9, 5.1],
			"position": [1, 4],
			"bet_type": ["quinte", "quarte"],
		}
		df = pd.DataFrame(data)
		return self.normalize_columns(df)

	def fetch_results(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		return pd.DataFrame()