# Tests unitaires pour TurfRace

import pytest
import pandas as pd
import numpy as np
import sys
from pathlib import Path

# Ajouter le dossier src au path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from data_collectors.race_collector import RaceDataCollector
from data_processors.data_processor import DataProcessor
from models.prediction_model import PredictionModel
from models.statistics_analyzer import StatisticsAnalyzer

class TestRaceDataCollector:
    """Tests pour le collecteur de données"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.collector = RaceDataCollector()
    
    def test_collector_initialization(self):
        """Test l'initialisation du collecteur"""
        assert self.collector is not None
        assert hasattr(self.collector, 'session')
    
    def test_collect_race_data(self):
        """Test la collecte de données de course"""
        race_data = self.collector.collect_race_data("2024-01-15")
        
        assert isinstance(race_data, pd.DataFrame)
        assert len(race_data) > 0
        assert 'race_id' in race_data.columns
        assert 'horse_name' in race_data.columns
    
    def test_get_horse_performance(self):
        """Test la récupération des performances d'un cheval"""
        performance = self.collector.get_horse_performance("Test Horse")
        
        assert isinstance(performance, dict)
        assert 'total_races' in performance
        assert 'wins' in performance
        assert 'win_rate' in performance

class TestDataProcessor:
    """Tests pour le processeur de données"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.processor = DataProcessor()
        self.sample_data = pd.DataFrame({
            'race_id': ['R001', 'R002', 'R003'],
            'horse_name': ['Cheval A', 'Cheval B', 'Cheval C'],
            'jockey': ['Jockey 1', 'Jockey 2', 'Jockey 3'],
            'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 3'],
            'odds': [3.5, 2.1, 4.2],
            'position': [1, 2, 3]
        })
    
    def test_processor_initialization(self):
        """Test l'initialisation du processeur"""
        assert self.processor is not None
        assert self.processor.cleaned_data is None
    
    def test_clean_race_data(self):
        """Test le nettoyage des données"""
        cleaned_data = self.processor.clean_race_data(self.sample_data)
        
        assert isinstance(cleaned_data, pd.DataFrame)
        assert len(cleaned_data) > 0
        assert self.processor.cleaned_data is not None
    
    def test_clean_empty_data(self):
        """Test le nettoyage de données vides"""
        empty_data = pd.DataFrame()
        cleaned_data = self.processor.clean_race_data(empty_data)
        
        assert isinstance(cleaned_data, pd.DataFrame)
        assert len(cleaned_data) == 0
    
    def test_create_features(self):
        """Test la création de features"""
        features_data = self.processor.create_features(self.sample_data)
        
        assert isinstance(features_data, pd.DataFrame)
        assert len(features_data) > 0
        # Vérifier que de nouvelles colonnes ont été créées
        assert len(features_data.columns) >= len(self.sample_data.columns)
    
    def test_calculate_statistics(self):
        """Test le calcul des statistiques"""
        stats = self.processor.calculate_statistics(self.sample_data)
        
        assert isinstance(stats, dict)
        assert 'total_records' in stats
        assert 'columns' in stats
        assert 'missing_values' in stats
    
    def test_prepare_for_ml(self):
        """Test la préparation pour le ML"""
        X, y = self.processor.prepare_for_ml(self.sample_data, 'position')
        
        assert isinstance(X, pd.DataFrame)
        assert isinstance(y, pd.Series)
        assert len(X) == len(y)
        assert len(X.columns) > 0

class TestPredictionModel:
    """Tests pour le modèle de prédiction"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.model = PredictionModel("random_forest")
        self.sample_data = pd.DataFrame({
            'odds': [3.5, 2.1, 4.2, 1.8, 5.0, 2.5, 3.8, 1.5, 4.0, 2.8],
            'jockey': ['Jockey A', 'Jockey B', 'Jockey C', 'Jockey A', 'Jockey D'] * 2,
            'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 1', 'Trainer 3', 'Trainer 2'] * 2,
            'position': [0, 1, 2, 0, 1, 2, 0, 1, 2, 0]
        })
    
    def test_model_initialization(self):
        """Test l'initialisation du modèle"""
        assert self.model is not None
        assert self.model.model_type == "random_forest"
        assert not self.model.is_trained
    
    def test_prepare_features(self):
        """Test la préparation des features"""
        features = self.model.prepare_features(self.sample_data)
        
        assert isinstance(features, pd.DataFrame)
        assert len(features) == len(self.sample_data)
        assert len(self.model.feature_columns) > 0
    
    def test_train_model(self):
        """Test l'entraînement du modèle"""
        features = self.model.prepare_features(self.sample_data)
        X = features.drop('position', axis=1) if 'position' in features.columns else features
        y = self.sample_data['position']
        
        metrics = self.model.train(X, y)
        
        assert isinstance(metrics, dict)
        assert 'accuracy' in metrics
        assert self.model.is_trained
        assert 0 <= metrics['accuracy'] <= 1
    
    def test_predict_without_training(self):
        """Test la prédiction sans entraînement"""
        features = self.model.prepare_features(self.sample_data)
        X = features.drop('position', axis=1) if 'position' in features.columns else features
        
        with pytest.raises(ValueError, match="Le modèle doit être entraîné"):
            self.model.predict(X)
    
    def test_predict_after_training(self):
        """Test la prédiction après entraînement"""
        features = self.model.prepare_features(self.sample_data)
        X = features.drop('position', axis=1) if 'position' in features.columns else features
        y = self.sample_data['position']
        
        # Entraîner le modèle
        self.model.train(X, y)
        
        # Faire des prédictions
        predictions = self.model.predict(X)
        
        assert isinstance(predictions, np.ndarray)
        assert len(predictions) == len(X)
    
    def test_save_and_load_model(self):
        """Test la sauvegarde et le chargement du modèle"""
        import tempfile
        import os
        
        # Entraîner le modèle
        features = self.model.prepare_features(self.sample_data)
        X = features.drop('position', axis=1) if 'position' in features.columns else features
        y = self.sample_data['position']
        self.model.train(X, y)
        
        # Sauvegarder
        with tempfile.NamedTemporaryFile(suffix='.pkl', delete=False) as tmp_file:
            tmp_file.close()  # Fermer le fichier avant de l'utiliser
            self.model.save_model(tmp_file.name)
            
            # Créer un nouveau modèle et charger
            new_model = PredictionModel("random_forest")
            new_model.load_model(tmp_file.name)
            
            assert new_model.is_trained
            assert new_model.model_type == self.model.model_type
            
            # Nettoyer
            try:
                os.unlink(tmp_file.name)
            except PermissionError:
                # Sur Windows, parfois le fichier est encore verrouillé
                pass

class TestStatisticsAnalyzer:
    """Tests pour l'analyseur de statistiques"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.analyzer = StatisticsAnalyzer()
        self.sample_data = pd.DataFrame({
            'date': pd.date_range('2024-01-01', periods=100, freq='D'),
            'jockey': ['Jockey A', 'Jockey B', 'Jockey C'] * 33 + ['Jockey A'],
            'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 3'] * 33 + ['Trainer 1'],
            'odds': np.random.uniform(1.5, 10.0, 100),
            'position': np.random.randint(1, 11, 100),
            'track': ['Track A', 'Track B'] * 50,
            'distance': np.random.uniform(1000, 3000, 100)
        })
    
    def test_analyzer_initialization(self):
        """Test l'initialisation de l'analyseur"""
        assert self.analyzer is not None
        assert self.analyzer.data is None
    
    def test_load_data(self):
        """Test le chargement de données"""
        self.analyzer.load_data(self.sample_data)
        
        assert self.analyzer.data is not None
        assert len(self.analyzer.data) == len(self.sample_data)
    
    def test_calculate_basic_stats(self):
        """Test le calcul des statistiques de base"""
        self.analyzer.load_data(self.sample_data)
        stats = self.analyzer.calculate_basic_stats()
        
        assert isinstance(stats, dict)
        assert 'total_races' in stats
        assert 'total_horses' in stats
        assert 'odds' in stats
    
    def test_analyze_jockey_performance(self):
        """Test l'analyse des performances des jockeys"""
        self.analyzer.load_data(self.sample_data)
        results = self.analyzer.analyze_jockey_performance()
        
        assert isinstance(results, dict)
        assert 'jockey_performance' in results
        assert 'summary' in results
    
    def test_analyze_trainer_performance(self):
        """Test l'analyse des performances des entraîneurs"""
        self.analyzer.load_data(self.sample_data)
        results = self.analyzer.analyze_trainer_performance()
        
        assert isinstance(results, dict)
        assert 'trainer_performance' in results
        assert 'summary' in results
    
    def test_analyze_odds_accuracy(self):
        """Test l'analyse de la précision des cotes"""
        self.analyzer.load_data(self.sample_data)
        results = self.analyzer.analyze_odds_accuracy()
        
        assert isinstance(results, dict)
        assert 'correlation' in results
        assert 'mean_absolute_error' in results
    
    def test_generate_report(self):
        """Test la génération du rapport complet"""
        self.analyzer.load_data(self.sample_data)
        report = self.analyzer.generate_report()
        
        assert isinstance(report, dict)
        assert 'timestamp' in report
        assert 'basic_stats' in report
        assert 'jockey_analysis' in report
        assert 'trainer_analysis' in report

# Tests d'intégration
class TestIntegration:
    """Tests d'intégration"""
    
    def test_full_pipeline(self):
        """Test le pipeline complet"""
        # Test simplifié du pipeline
        # Collecte de données
        collector = RaceDataCollector()
        race_data = collector.collect_race_data("2024-01-15")
        
        # Vérifier que la collecte fonctionne
        assert isinstance(race_data, pd.DataFrame)
        assert len(race_data) > 0
        
        # Traitement des données
        processor = DataProcessor()
        cleaned_data = processor.clean_race_data(race_data)
        
        # Vérifier que le nettoyage fonctionne
        assert isinstance(cleaned_data, pd.DataFrame)
        
        # Création de features
        features_data = processor.create_features(cleaned_data)
        
        # Vérifier que la création de features fonctionne
        assert isinstance(features_data, pd.DataFrame)
        
        # Analyse statistique
        analyzer = StatisticsAnalyzer()
        analyzer.load_data(features_data)
        report = analyzer.generate_report()
        
        # Vérifier que l'analyse fonctionne
        assert isinstance(report, dict)
        assert 'basic_stats' in report
        
        # Test du modèle avec des données simples
        simple_data = pd.DataFrame({
            'odds': [3.5, 2.1, 4.2, 1.8, 5.0],
            'position': [1, 2, 3, 1, 2]
        })
        
        model = PredictionModel("random_forest")
        features = model.prepare_features(simple_data)
        X = features.drop('position', axis=1) if 'position' in features.columns else features
        y = simple_data['position']
        
        if not X.empty and not y.empty:
            metrics = model.train(X, y)
            predictions = model.predict(X)
            
            # Vérifications finales
            assert len(predictions) == len(X)
            assert isinstance(metrics, dict)
            assert 'accuracy' in metrics

if __name__ == "__main__":
    pytest.main([__file__, "-v"])