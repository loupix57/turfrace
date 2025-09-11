# Module de statistiques pour TurfRace

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime, timedelta
from scipy import stats
import matplotlib.pyplot as plt
import seaborn as sns

logger = logging.getLogger(__name__)

class StatisticsAnalyzer:
    """Analyseur de statistiques pour les courses hippiques"""
    
    def __init__(self):
        self.data = None
        self.statistics_cache = {}
    
    def load_data(self, data: pd.DataFrame):
        """Charge les données pour l'analyse"""
        self.data = data.copy()
        logger.info(f"Données chargées : {len(self.data)} enregistrements")
    
    def calculate_basic_stats(self) -> Dict:
        """Calcule les statistiques de base"""
        if self.data is None or self.data.empty:
            return {}
        
        stats = {
            'total_races': len(self.data),
            'total_horses': len(self.data),
            'date_range': {
                'start': str(self.data['date'].min()) if 'date' in self.data.columns else None,
                'end': str(self.data['date'].max()) if 'date' in self.data.columns else None
            }
        }
        
        # Statistiques sur les cotes
        if 'odds' in self.data.columns:
            stats['odds'] = {
                'mean': float(self.data['odds'].mean()),
                'median': float(self.data['odds'].median()),
                'std': float(self.data['odds'].std()),
                'min': float(self.data['odds'].min()),
                'max': float(self.data['odds'].max()),
                'q25': float(self.data['odds'].quantile(0.25)),
                'q75': float(self.data['odds'].quantile(0.75))
            }
        
        # Statistiques sur les positions
        if 'position' in self.data.columns:
            position_dist = self.data['position'].value_counts().sort_index()
            stats['position_distribution'] = {
                f'position_{pos}': int(count) for pos, count in position_dist.items()
            }
            
            # Taux de victoire par cote
            if 'odds' in self.data.columns:
                odds_bins = pd.cut(self.data['odds'], bins=5, labels=['Très favori', 'Favori', 'Moyen', 'Défavori', 'Très défavori'])
                win_rates = self.data.groupby(odds_bins)['position'].apply(lambda x: (x == 1).mean())
                stats['win_rate_by_odds'] = {
                    category: float(rate) for category, rate in win_rates.items()
                }
        
        return stats
    
    def analyze_jockey_performance(self, jockey_name: str = None) -> Dict:
        """Analyse les performances des jockeys"""
        if self.data is None or 'jockey' not in self.data.columns:
            return {}
        
        if jockey_name:
            jockey_data = self.data[self.data['jockey'] == jockey_name]
            if jockey_data.empty:
                return {'error': f'Aucune donnée trouvée pour le jockey {jockey_name}'}
        else:
            jockey_data = self.data
        
        # Statistiques par jockey
        jockey_stats = jockey_data.groupby('jockey').agg({
            'position': ['count', lambda x: (x == 1).sum(), lambda x: (x <= 3).sum()],
            'odds': 'mean'
        }).round(3)
        
        jockey_stats.columns = ['total_races', 'wins', 'top3_finishes', 'avg_odds']
        jockey_stats['win_rate'] = (jockey_stats['wins'] / jockey_stats['total_races'] * 100).round(2)
        jockey_stats['top3_rate'] = (jockey_stats['top3_finishes'] / jockey_stats['total_races'] * 100).round(2)
        
        # Trier par taux de victoire
        jockey_stats = jockey_stats.sort_values('win_rate', ascending=False)
        
        return {
            'jockey_performance': jockey_stats.head(20).to_dict('index'),
            'summary': {
                'total_jockeys': len(jockey_stats),
                'best_win_rate': float(jockey_stats['win_rate'].max()),
                'avg_win_rate': float(jockey_stats['win_rate'].mean())
            }
        }
    
    def analyze_trainer_performance(self, trainer_name: str = None) -> Dict:
        """Analyse les performances des entraîneurs"""
        if self.data is None or 'trainer' not in self.data.columns:
            return {}
        
        if trainer_name:
            trainer_data = self.data[self.data['trainer'] == trainer_name]
            if trainer_data.empty:
                return {'error': f'Aucune donnée trouvée pour l\'entraîneur {trainer_name}'}
        else:
            trainer_data = self.data
        
        # Statistiques par entraîneur
        trainer_stats = trainer_data.groupby('trainer').agg({
            'position': ['count', lambda x: (x == 1).sum(), lambda x: (x <= 3).sum()],
            'odds': 'mean'
        }).round(3)
        
        trainer_stats.columns = ['total_horses', 'wins', 'top3_finishes', 'avg_odds']
        trainer_stats['win_rate'] = (trainer_stats['wins'] / trainer_stats['total_horses'] * 100).round(2)
        trainer_stats['top3_rate'] = (trainer_stats['top3_finishes'] / trainer_stats['total_horses'] * 100).round(2)
        
        # Trier par taux de victoire
        trainer_stats = trainer_stats.sort_values('win_rate', ascending=False)
        
        return {
            'trainer_performance': trainer_stats.head(20).to_dict('index'),
            'summary': {
                'total_trainers': len(trainer_stats),
                'best_win_rate': float(trainer_stats['win_rate'].max()),
                'avg_win_rate': float(trainer_stats['win_rate'].mean())
            }
        }
    
    def analyze_odds_accuracy(self) -> Dict:
        """Analyse la précision des cotes"""
        if self.data is None or 'odds' not in self.data.columns or 'position' not in self.data.columns:
            return {}
        
        # Calculer les probabilités implicites des cotes
        self.data['implied_probability'] = 1 / self.data['odds']
        
        # Calculer les probabilités réelles de victoire
        odds_bins = pd.cut(self.data['odds'], bins=10)
        real_probabilities = self.data.groupby(odds_bins)['position'].apply(lambda x: (x == 1).mean())
        implied_probabilities = self.data.groupby(odds_bins)['implied_probability'].mean()
        
        # Calculer la corrélation
        correlation = np.corrcoef(real_probabilities, implied_probabilities)[0, 1]
        
        # Calculer l'erreur moyenne
        mae = np.mean(np.abs(real_probabilities - implied_probabilities))
        
        return {
            'correlation': float(correlation),
            'mean_absolute_error': float(mae),
            'odds_accuracy': {
                'odds_range': [str(interval) for interval in real_probabilities.index],
                'real_probability': [float(p) for p in real_probabilities],
                'implied_probability': [float(p) for p in implied_probabilities]
            }
        }
    
    def analyze_track_bias(self) -> Dict:
        """Analyse les biais des hippodromes"""
        if self.data is None or 'track' not in self.data.columns:
            return {}
        
        track_stats = self.data.groupby('track').agg({
            'position': ['count', lambda x: (x == 1).sum()],
            'odds': 'mean'
        }).round(3)
        
        track_stats.columns = ['total_races', 'wins', 'avg_odds']
        track_stats['win_rate'] = (track_stats['wins'] / track_stats['total_races'] * 100).round(2)
        
        # Analyser les positions moyennes par hippodrome
        position_stats = self.data.groupby('track')['position'].agg(['mean', 'std']).round(2)
        track_stats = track_stats.join(position_stats)
        
        return {
            'track_performance': track_stats.to_dict('index'),
            'summary': {
                'total_tracks': len(track_stats),
                'most_competitive': track_stats.loc[track_stats['mean'].idxmax()].name,
                'least_competitive': track_stats.loc[track_stats['mean'].idxmin()].name
            }
        }
    
    def analyze_distance_impact(self) -> Dict:
        """Analyse l'impact de la distance sur les performances"""
        if self.data is None or 'distance' not in self.data.columns:
            return {}
        
        # Créer des catégories de distance
        distance_bins = pd.cut(self.data['distance'], bins=5, labels=['Très court', 'Court', 'Moyen', 'Long', 'Très long'])
        
        distance_stats = self.data.groupby(distance_bins).agg({
            'position': ['count', 'mean', lambda x: (x == 1).sum()],
            'odds': 'mean'
        }).round(3)
        
        distance_stats.columns = ['total_races', 'avg_position', 'wins', 'avg_odds']
        distance_stats['win_rate'] = (distance_stats['wins'] / distance_stats['total_races'] * 100).round(2)
        
        return {
            'distance_impact': distance_stats.to_dict('index'),
            'summary': {
                'best_distance': distance_stats.loc[distance_stats['win_rate'].idxmax()].name,
                'worst_distance': distance_stats.loc[distance_stats['win_rate'].idxmin()].name
            }
        }
    
    def calculate_correlation_matrix(self) -> Dict:
        """Calcule la matrice de corrélation"""
        if self.data is None:
            return {}
        
        # Sélectionner seulement les colonnes numériques
        numeric_data = self.data.select_dtypes(include=[np.number])
        
        if numeric_data.empty:
            return {}
        
        correlation_matrix = numeric_data.corr()
        
        return {
            'correlation_matrix': correlation_matrix.to_dict(),
            'strong_correlations': self._find_strong_correlations(correlation_matrix)
        }
    
    def _find_strong_correlations(self, corr_matrix: pd.DataFrame, threshold: float = 0.7) -> List[Dict]:
        """Trouve les corrélations fortes"""
        strong_correlations = []
        
        for i in range(len(corr_matrix.columns)):
            for j in range(i+1, len(corr_matrix.columns)):
                corr_value = corr_matrix.iloc[i, j]
                if abs(corr_value) >= threshold:
                    strong_correlations.append({
                        'variable1': corr_matrix.columns[i],
                        'variable2': corr_matrix.columns[j],
                        'correlation': float(corr_value)
                    })
        
        return strong_correlations
    
    def generate_report(self) -> Dict:
        """Génère un rapport complet d'analyse"""
        logger.info("Génération du rapport d'analyse")
        
        report = {
            'timestamp': datetime.now().isoformat(),
            'basic_stats': self.calculate_basic_stats(),
            'jockey_analysis': self.analyze_jockey_performance(),
            'trainer_analysis': self.analyze_trainer_performance(),
            'odds_accuracy': self.analyze_odds_accuracy(),
            'track_bias': self.analyze_track_bias(),
            'distance_impact': self.analyze_distance_impact(),
            'correlations': self.calculate_correlation_matrix()
        }
        
        return report
    
    def export_report(self, filepath: str, format: str = 'json'):
        """Exporte le rapport d'analyse"""
        report = self.generate_report()
        
        try:
            if format.lower() == 'json':
                import json
                with open(filepath, 'w', encoding='utf-8') as f:
                    json.dump(report, f, indent=2, ensure_ascii=False)
            elif format.lower() == 'csv':
                # Exporter les statistiques principales en CSV
                basic_stats = report['basic_stats']
                if 'odds' in basic_stats:
                    odds_df = pd.DataFrame([basic_stats['odds']])
                    odds_df.to_csv(filepath, index=False)
            else:
                raise ValueError(f"Format non supporté : {format}")
            
            logger.info(f"Rapport exporté vers {filepath}")
        
        except Exception as e:
            logger.error(f"Erreur lors de l'export du rapport : {e}")
            raise