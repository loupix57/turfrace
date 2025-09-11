from typing import List, Optional
import pandas as pd

from src.data_collectors.base import BaseDataSource


class MultiSourceAggregator:
	"""Agrège plusieurs sources et déduplique."""

	def __init__(self, sources: List[BaseDataSource]):
		self.sources = sources

	def collect_races(self, date: Optional[str] = None, track: Optional[str] = None) -> pd.DataFrame:
		frames: List[pd.DataFrame] = []
		for src in self.sources:
			try:
				df = src.fetch_races(date=date, track=track)
				if not df.empty:
					df["_source"] = src.name
					frames.append(df)
			except Exception:
				continue
		if not frames:
			return pd.DataFrame()
		all_df = pd.concat(frames, ignore_index=True)
		# Déduplication simple sur race_id + horse_name si présents
		keys = [k for k in ["race_id", "horse_name"] if k in all_df.columns]
		if keys:
			all_df = all_df.drop_duplicates(subset=keys)
		return all_df.reset_index(drop=True)