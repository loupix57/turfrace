# Modèles de prédiction pour les courses hippiques

import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report
import xgboost as xgb
import joblib
from typing import Dict, List, Tuple
import logging

logger = logging.getLogger(__name__)

class PredictionModel:
    """Modèle de prédiction pour les courses hippiques"""
    
    def __init__(self, model_type: str = "xgboost"):
        self.model_type = model_type
        self.model = None
        self.feature_columns = []
        self.is_trained = False
    
    def prepare_features(self, data: pd.DataFrame) -> pd.DataFrame:
        """
        Prépare les features pour l'entraînement
        
        Args:
            data: DataFrame avec les données brutes
        
        Returns:
            DataFrame avec les features préparées
        """
        logger.info("Préparation des features")
        
        # Features de base
        features = data.copy()
        
        # Encodage des variables catégorielles
        if 'jockey' in features.columns:
            features['jockey_encoded'] = pd.Categorical(features['jockey']).codes
        
        if 'trainer' in features.columns:
            features['trainer_encoded'] = pd.Categorical(features['trainer']).codes
        
        # Features numériques
        if 'odds' in features.columns:
            features['odds_log'] = np.log(features['odds'])
        
        # Features calculées
        features['odds_rank'] = features['odds'].rank()
        
        # Sélection des colonnes de features
        feature_columns = [col for col in features.columns 
                          if col not in ['race_id', 'horse_name', 'jockey', 'trainer', 'position']]
        
        # Si 'position' est encore dans les features, on l'enlève
        if 'position' in feature_columns:
            feature_columns.remove('position')
        
        self.feature_columns = feature_columns
        return features[feature_columns]
    
    def train(self, X: pd.DataFrame, y: pd.Series) -> Dict:
        """
        Entraîne le modèle
        
        Args:
            X: Features
            y: Target (position finale)
        
        Returns:
            Dictionnaire avec les métriques d'entraînement
        """
        print(f"Entraînement du modèle {self.model_type}")
        
        # Division train/test
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        print(f"Train set: {X_train.shape}, Test set: {X_test.shape}")
        
        # Initialisation du modèle selon le type
        if self.model_type == "xgboost":
            self.model = xgb.XGBClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            )
            print("Modèle XGBoost initialisé")
        elif self.model_type == "random_forest":
            self.model = RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=42
            )
        elif self.model_type == "gradient_boosting":
            self.model = GradientBoostingClassifier(
                n_estimators=100,
                max_depth=6,
                learning_rate=0.1,
                random_state=42
            )
        
        # Encoder les classes pour qu'elles soient consécutives
        from sklearn.preprocessing import LabelEncoder
        self.label_encoder = LabelEncoder()
        print("LabelEncoder initialisé")
        y_train_encoded = self.label_encoder.fit_transform(y_train)
        y_test_encoded = self.label_encoder.transform(y_test)
        print("Classes encodées")
        
        # Entraînement
        print("Début de l'entraînement du modèle...")
        self.model.fit(X_train, y_train_encoded)
        print("Modèle entraîné")
        
        # Prédictions et métriques
        y_pred_encoded = self.model.predict(X_test)
        y_pred = self.label_encoder.inverse_transform(y_pred_encoded)
        accuracy = accuracy_score(y_test_encoded, y_pred_encoded)
        
        self.is_trained = True
        
        print(f"Modèle entraîné avec une précision de {accuracy:.3f}")
        
        return {
            'accuracy': accuracy,
            'classification_report': classification_report(y_test, y_pred)
        }
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """
        Fait des prédictions
        
        Args:
            X: Features pour la prédiction
        
        Returns:
            Prédictions
        """
        if not self.is_trained:
            raise ValueError("Le modèle doit être entraîné avant de faire des prédictions")
        
        y_pred_encoded = self.model.predict(X)
        return self.label_encoder.inverse_transform(y_pred_encoded)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """
        Retourne les probabilités de prédiction
        
        Args:
            X: Features pour la prédiction
        
        Returns:
            Probabilités de chaque classe
        """
        if not self.is_trained:
            raise ValueError("Le modèle doit être entraîné avant de faire des prédictions")
        
        return self.model.predict_proba(X)
    
    def save_model(self, filepath: str):
        """Sauvegarde le modèle"""
        if self.is_trained:
            joblib.dump({
                'model': self.model,
                'feature_columns': self.feature_columns,
                'model_type': self.model_type,
                'label_encoder': self.label_encoder
            }, filepath)
            logger.info(f"Modèle sauvegardé dans {filepath}")
    
    def load_model(self, filepath: str):
        """Charge un modèle sauvegardé"""
        model_data = joblib.load(filepath)
        self.model = model_data['model']
        self.feature_columns = model_data['feature_columns']
        self.model_type = model_data['model_type']
        self.label_encoder = model_data['label_encoder']
        self.is_trained = True
        logger.info(f"Modèle chargé depuis {filepath}")