from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from sqlalchemy import select
import pandas as pd

from src.db.models import Base, Track, Horse, Jockey, Trainer, Race, Entry
from src.db.session import SessionLocal
from src.data_collectors.pmu_adapter import PMUAdapter
from src.data_collectors.geny_adapter import GenyAdapter
from src.data_collectors.equidia_adapter import EquidiaAdapter
from src.data_collectors.aggregator import MultiSourceAggregator


class IngestionPipeline:
	def __init__(self):
		self.sources = [PMUAdapter(), GenyAdapter(), EquidiaAdapter()]
		self.aggregator = MultiSourceAggregator(self.sources)

	def _get_or_create(self, db: Session, model, defaults: dict = None, **kwargs):
		stmt = select(model).filter_by(**kwargs)
		instance = db.execute(stmt).scalar_one_or_none()
		if instance:
			return instance
		params = dict(kwargs)
		if defaults:
			params.update(defaults)
		instance = model(**params)
		db.add(instance)
		db.flush()
		return instance

	def run(self, date: Optional[str] = None, track: Optional[str] = None) -> int:
		collected = self.aggregator.collect_races(date=date, track=track)
		if collected.empty:
			return 0
		
		# Normaliser certaines colonnes minimales
		if 'date' not in collected.columns:
			collected['date'] = date or datetime.now().strftime('%Y-%m-%d')
		
		written = 0
		with SessionLocal() as db:
			for _, row in collected.iterrows():
				# Track
				track_obj = None
				if 'track' in collected.columns and isinstance(row.get('track'), str):
					track_obj = self._get_or_create(db, Track, name=row['track'])
				
				# Race
				race_defaults = {
					'date': datetime.strptime(str(row['date']), '%Y-%m-%d').date()
				}
				if 'distance' in collected.columns and not pd.isna(row.get('distance')):
					race_defaults['distance'] = int(row['distance'])
				if 'surface' in collected.columns and isinstance(row.get('surface'), str):
					race_defaults['surface'] = row['surface']
				if 'bet_type' in collected.columns and isinstance(row.get('bet_type'), str):
					race_defaults['bet_type'] = row['bet_type']
				if track_obj:
					race_defaults['track_id'] = track_obj.id
				
				external_id = str(row.get('race_id')) if row.get('race_id') is not None else None
				race_obj = self._get_or_create(db, Race, external_id=external_id, defaults=race_defaults)
				
				# Entities
				horse_obj = self._get_or_create(db, Horse, name=str(row['horse_name']))
				jockey_obj = None
				trainer_obj = None
				if isinstance(row.get('jockey'), str):
					jockey_obj = self._get_or_create(db, Jockey, name=row['jockey'])
				if isinstance(row.get('trainer'), str):
					trainer_obj = self._get_or_create(db, Trainer, name=row['trainer'])
				
				# Entry
				entry_defaults = {}
				if row.get('odds') is not None:
					try:
						entry_defaults['odds'] = float(row['odds'])
					except Exception:
						pass
				if row.get('position') is not None:
					try:
						entry_defaults['position'] = int(row['position'])
					except Exception:
						pass
				
				entry_obj = self._get_or_create(
					db,
					Entry,
					race_id=race_obj.id,
					horse_id=horse_obj.id,
					defaults={
						'jockey_id': jockey_obj.id if jockey_obj else None,
						'trainer_id': trainer_obj.id if trainer_obj else None,
						**entry_defaults,
					}
				)
				written += 1
				db.commit()
		return written