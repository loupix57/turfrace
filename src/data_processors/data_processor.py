# Processeur de données pour TurfRace

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class DataProcessor:
    """Processeur de données pour nettoyer et transformer les données de courses"""
    
    def __init__(self):
        self.cleaned_data = None
        self.feature_columns = []
    
    def clean_race_data(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Nettoie les données brutes de courses
        
        Args:
            data: DataFrame avec les données brutes
        
        Returns:
            DataFrame nettoyé
        """
        logger.info("Début du nettoyage des données")
        
        if data.empty:
            logger.warning("Aucune donnée à nettoyer")
            return data
        
        cleaned_data = data.copy()
        
        # Nettoyer les noms de colonnes
        cleaned_data.columns = cleaned_data.columns.str.strip().str.lower()
        
        # Nettoyer les données textuelles
        text_columns = ['horse_name', 'jockey', 'trainer', 'track']
        for col in text_columns:
            if col in cleaned_data.columns:
                cleaned_data[col] = cleaned_data[col].astype(str).str.strip()
                cleaned_data[col] = cleaned_data[col].str.replace(r'\s+', ' ', regex=True)
        
        # Nettoyer les cotes (odds)
        if 'odds' in cleaned_data.columns:
            cleaned_data['odds'] = pd.to_numeric(cleaned_data['odds'], errors='coerce')
            # Remplacer les valeurs aberrantes
            cleaned_data['odds'] = cleaned_data['odds'].clip(lower=1.0, upper=100.0)
        
        # Nettoyer les positions
        if 'position' in cleaned_data.columns:
            cleaned_data['position'] = pd.to_numeric(cleaned_data['position'], errors='coerce')
            # Remplacer les positions invalides par NaN
            cleaned_data['position'] = cleaned_data['position'].where(
                (cleaned_data['position'] >= 1) & (cleaned_data['position'] <= 20),
                np.nan
            )
        
        # Nettoyer les poids
        if 'weight' in cleaned_data.columns:
            cleaned_data['weight'] = pd.to_numeric(cleaned_data['weight'], errors='coerce')
            # Remplacer les poids aberrants
            cleaned_data['weight'] = cleaned_data['weight'].clip(lower=40.0, upper=80.0)
        
        # Nettoyer les distances
        if 'distance' in cleaned_data.columns:
            cleaned_data['distance'] = pd.to_numeric(cleaned_data['distance'], errors='coerce')
            # Remplacer les distances aberrantes
            cleaned_data['distance'] = cleaned_data['distance'].clip(lower=800, upper=4000)
        
        # Supprimer les lignes avec trop de valeurs manquantes
        threshold = len(cleaned_data.columns) * 0.5  # 50% des colonnes
        cleaned_data = cleaned_data.dropna(thresh=threshold)
        
        logger.info(f"Données nettoyées : {len(cleaned_data)} lignes conservées")
        
        self.cleaned_data = cleaned_data
        return cleaned_data
    
    def create_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Crée des features supplémentaires pour l'analyse
        
        Args:
            data: DataFrame nettoyé
        
        Returns:
            DataFrame avec les nouvelles features
        """
        logger.info("Création des features supplémentaires")
        
        if data.empty:
            return data
        
        features_data = data.copy()
        
        # Features basées sur les cotes
        if 'odds' in features_data.columns:
            features_data['odds_log'] = np.log(features_data['odds'])
            features_data['odds_rank'] = features_data['odds'].rank()
            features_data['odds_normalized'] = (features_data['odds'] - features_data['odds'].min()) / (features_data['odds'].max() - features_data['odds'].min())
        
        # Features basées sur les positions
        if 'position' in features_data.columns:
            features_data['is_winner'] = (features_data['position'] == 1).astype(int)
            features_data['is_top3'] = (features_data['position'] <= 3).astype(int)
            features_data['is_top5'] = (features_data['position'] <= 5).astype(int)
        
        # Features basées sur les poids
        if 'weight' in features_data.columns:
            features_data['weight_normalized'] = (features_data['weight'] - features_data['weight'].min()) / (features_data['weight'].max() - features_data['weight'].min())
        
        # Features basées sur les distances
        if 'distance' in features_data.columns:
            features_data['distance_category'] = pd.cut(
                features_data['distance'],
                bins=[0, 1200, 1600, 2000, 2400, float('inf')],
                labels=['court', 'moyen-court', 'moyen', 'long', 'très-long']
            )
        
        # Encodage des variables catégorielles
        categorical_columns = ['jockey', 'trainer', 'track', 'surface']
        for col in categorical_columns:
            if col in features_data.columns:
                # Encodage par fréquence
                freq_encoding = features_data[col].value_counts().to_dict()
                features_data[f'{col}_freq'] = features_data[col].map(freq_encoding)
                
                # Encodage one-hot pour les catégories les plus fréquentes
                top_categories = features_data[col].value_counts().head(10).index
                for category in top_categories:
                    features_data[f'{col}_{category}'] = (features_data[col] == category).astype(int)
        
        # Features temporelles si date disponible
        if 'date' in features_data.columns:
            features_data['date'] = pd.to_datetime(features_data['date'], errors='coerce')
            features_data['year'] = features_data['date'].dt.year
            features_data['month'] = features_data['date'].dt.month
            features_data['day_of_week'] = features_data['date'].dt.dayofweek
            features_data['is_weekend'] = (features_data['day_of_week'] >= 5).astype(int)
        
        # Supprimer les colonnes originales catégorielles pour éviter les fuites de données
        features_data = features_data.drop(columns=categorical_columns, errors='ignore')
        
        logger.info(f"Features créées : {features_data.shape[1]} colonnes")
        
        return features_data
    
    def calculate_statistics(self, data: pd.DataFrame) -> Dict:
        """
        Calcule des statistiques descriptives
        
        Args:
            data: DataFrame avec les données
        
        Returns:
            Dictionnaire avec les statistiques
        """
        logger.info("Calcul des statistiques descriptives")
        
        if data.empty:
            return {}
        
        stats = {
            'total_records': len(data),
            'columns': list(data.columns),
            'missing_values': data.isnull().sum().to_dict(),
            'data_types': data.dtypes.astype(str).to_dict()
        }
        
        # Statistiques numériques
        numeric_columns = data.select_dtypes(include=[np.number]).columns
        if len(numeric_columns) > 0:
            stats['numeric_stats'] = data[numeric_columns].describe().to_dict()
        
        # Statistiques catégorielles
        categorical_columns = data.select_dtypes(include=['object']).columns
        if len(categorical_columns) > 0:
            stats['categorical_stats'] = {}
            for col in categorical_columns:
                stats['categorical_stats'][col] = {
                    'unique_values': data[col].nunique(),
                    'most_frequent': data[col].mode().iloc[0] if not data[col].mode().empty else None,
                    'frequency': data[col].value_counts().head(5).to_dict()
                }
        
        return stats
    
    def detect_outliers(self, data: pd.DataFrame, columns: List[str] = None) -> pd.DataFrame:
        """
        Détecte les valeurs aberrantes
        
        Args:
            data: DataFrame avec les données
            columns: Liste des colonnes à analyser
        
        Returns:
            DataFrame avec les outliers marqués
        """
        logger.info("Détection des valeurs aberrantes")
        
        if data.empty:
            return data
        
        outlier_data = data.copy()
        
        if columns is None:
            columns = data.select_dtypes(include=[np.number]).columns.tolist()
        
        for col in columns:
            if col in outlier_data.columns:
                Q1 = outlier_data[col].quantile(0.25)
                Q3 = outlier_data[col].quantile(0.75)
                IQR = Q3 - Q1
                
                lower_bound = Q1 - 1.5 * IQR
                upper_bound = Q3 + 1.5 * IQR
                
                outlier_data[f'{col}_outlier'] = (
                    (outlier_data[col] < lower_bound) | 
                    (outlier_data[col] > upper_bound)
                ).astype(int)
        
        return outlier_data
    
    def prepare_for_ml(self, data: pd.DataFrame, target_column: str = 'position') -> Tuple[pd.DataFrame, pd.Series]:
        """
        Prépare les données pour l'apprentissage automatique
        
        Args:
            data: DataFrame avec les données
            target_column: Nom de la colonne cible
        
        Returns:
            Tuple (features, target)
        """
        logger.info("Préparation des données pour le ML")
        
        if data.empty:
            return pd.DataFrame(), pd.Series()
        
        # Séparer les features et la target
        if target_column in data.columns:
            target = data[target_column]
            features = data.drop(columns=[target_column])
        else:
            target = pd.Series()
            features = data
        
        # Supprimer les colonnes non numériques
        features = features.select_dtypes(include=[np.number])
        
        # Remplacer les valeurs manquantes
        features = features.fillna(features.median())
        
        # Supprimer les lignes avec des NaN restants
        valid_indices = features.dropna().index
        features = features.loc[valid_indices]
        if not target.empty:
            target = target.loc[valid_indices]
        
        # Supprimer les colonnes avec une variance nulle
        features = features.loc[:, features.var() != 0]
        
        self.feature_columns = features.columns.tolist()
        
        logger.info(f"Données préparées pour ML : {features.shape[0]} échantillons, {features.shape[1]} features")
        
        return features, target
    
    def export_processed_data(self, filepath: str, format: str = 'csv'):
        """
        Exporte les données traitées
        
        Args:
            filepath: Chemin de sauvegarde
            format: Format d'export ('csv', 'parquet', 'json')
        """
        if self.cleaned_data is None:
            logger.warning("Aucune donnée traitée à exporter")
            return
        
        try:
            if format.lower() == 'csv':
                self.cleaned_data.to_csv(filepath, index=False)
            elif format.lower() == 'parquet':
                self.cleaned_data.to_parquet(filepath, index=False)
            elif format.lower() == 'json':
                self.cleaned_data.to_json(filepath, orient='records', indent=2)
            else:
                raise ValueError(f"Format non supporté : {format}")
            
            logger.info(f"Données exportées vers {filepath}")
        
        except Exception as e:
            logger.error(f"Erreur lors de l'export : {e}")
            raise