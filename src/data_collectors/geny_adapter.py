from typing import Optional
import pandas as pd

from src.data_collectors.base import BaseDataSource
from src.utils.http import build_retrying_session, ThrottleController


class GenyAdapter(BaseDataSource):
	name = "geny"

	def __init__(self, throttle_seconds: float = 0.5):
		self.session = build_retrying_session(user_agent="TurfRaceBot/1.0 (geny)")
		self.throttle = ThrottleController(min_interval_seconds=throttle_seconds)

	def fetch_races(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		data = {
			"race_id": ["GENY_R1", "GENY_R2"],
			"horse_name": ["Cheval G A", "Cheval G B"],
			"jockey": ["G J1", "G J2"],
			"trainer": ["G T1", "G T2"],
			"odds": [3.1, 4.0],
			"position": [2, 3],
			"bet_type": ["quarté", "tiercé"],
		}
		df = pd.DataFrame(data)
		return self.normalize_columns(df)

	def fetch_results(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		return pd.DataFrame()