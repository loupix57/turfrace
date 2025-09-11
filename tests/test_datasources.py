import sys
from pathlib import Path
import pandas as pd

# Ajouter src au path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from data_collectors.pmu_adapter import PMUAdapter
from data_collectors.geny_adapter import GenyAdapter
from data_collectors.equidia_adapter import EquidiaAdapter
from data_collectors.aggregator import MultiSourceAggregator


def test_pmu_adapter_fetch_races():
	adapter = PMUAdapter()
	df = adapter.fetch_races(date="2024-01-15")
	assert isinstance(df, pd.DataFrame)
	assert len(df) >= 1
	for col in ["race_id", "horse_name", "jockey", "trainer", "odds", "position"]:
		assert col in df.columns


def test_geny_adapter_fetch_races():
	adapter = GenyAdapter()
	df = adapter.fetch_races(date="2024-01-15")
	assert isinstance(df, pd.DataFrame)
	assert len(df) >= 1
	for col in ["race_id", "horse_name", "jockey", "trainer", "odds", "position"]:
		assert col in df.columns


def test_equidia_adapter_fetch_races():
	adapter = EquidiaAdapter()
	df = adapter.fetch_races(date="2024-01-15")
	assert isinstance(df, pd.DataFrame)
	assert len(df) >= 1
	for col in ["race_id", "horse_name", "jockey", "trainer", "odds", "position"]:
		assert col in df.columns


def test_multisource_aggregator_merge_and_dedup():
	pmu = PMUAdapter()
	geny = GenyAdapter()
	equidia = EquidiaAdapter()
	agg = MultiSourceAggregator([pmu, geny, equidia])
	df = agg.collect_races(date="2024-01-15")
	assert isinstance(df, pd.DataFrame)
	assert len(df) >= 3  # au moins une course par source
	# Vérifier présence de la colonne source
	assert "_source" in df.columns
	# Vérifier déduplication sur clés si présentes
	keys = [k for k in ["race_id", "horse_name"] if k in df.columns]
	if keys:
		dup_count = df.duplicated(subset=keys).sum()
		assert dup_count == 0