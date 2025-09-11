from urllib.parse import urlparse
from typing import Optional
import pandas as pd

from src.data_collectors.base import BaseDataSource
from src.utils.http import build_retrying_session, ThrottleController


class PMUAdapter(BaseDataSource):
	name = "pmu"

	def __init__(self, throttle_seconds: float = 0.5):
		self.session = build_retrying_session(user_agent="TurfRaceBot/1.0 (pmu)")
		self.throttle = ThrottleController(min_interval_seconds=throttle_seconds)

	def _throttle(self, url: str) -> None:
		domain = urlparse(url).netloc
		self.throttle.wait(domain)

	def fetch_races(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		# TODO: Implémenter vrai appel API/HTML
		data = {
			"race_id": ["PMU_R1", "PMU_R2"],
			"horse_name": ["Cheval PMU A", "Cheval PMU B"],
			"jockey": ["PMU J1", "PMU J2"],
			"trainer": ["PMU T1", "PMU T2"],
			"odds": [2.8, 3.6],
			"position": [1, 2],
			"bet_type": ["quinte", "tierce"],
		}
		df = pd.DataFrame(data)
		return self.normalize_columns(df)

	def fetch_results(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		# TODO: Implémenter
		return pd.DataFrame()