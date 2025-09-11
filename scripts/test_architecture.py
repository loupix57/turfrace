#!/usr/bin/env python3
"""
Script d'exemple pour tester l'architecture TurfRace
"""

import sys
from pathlib import Path

# Ajouter le dossier src au path Python
sys.path.append(str(Path(__file__).parent.parent / "src"))

from data_collectors.race_collector import RaceDataCollector
from models.prediction_model import PredictionModel
import pandas as pd

def main():
    print("=== Test de l'architecture TurfRace ===")
    
    # Test du collecteur de données
    print("\n1. Test du collecteur de données...")
    collector = RaceDataCollector()
    race_data = collector.collect_race_data("2024-01-15")
    print(f"Données collectées : {len(race_data)} lignes")
    print(race_data.head())
    
    # Test du modèle de prédiction
    print("\n2. Test du modèle de prédiction...")
    model = PredictionModel("random_forest")
    
    # Préparation des données d'exemple pour l'entraînement
    sample_data = pd.DataFrame({
        'odds': [3.5, 2.1, 4.2, 1.8, 5.0, 2.5, 3.8, 1.5, 4.0, 2.8],
        'jockey': ['Jockey A', 'Jockey B', 'Jockey C', 'Jockey A', 'Jockey D', 
                   'Jockey B', 'Jockey C', 'Jockey A', 'Jockey D', 'Jockey B'],
        'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 1', 'Trainer 3', 'Trainer 2',
                    'Trainer 1', 'Trainer 2', 'Trainer 3', 'Trainer 1', 'Trainer 2'],
        'position': [0, 1, 2, 0, 1, 2, 0, 1, 2, 0]  # Classes équilibrées
    })
    
    # Préparation des features
    features = model.prepare_features(sample_data)
    print(f"Features préparées : {features.shape}")
    
    # Entraînement du modèle
    X = features.drop('position', axis=1) if 'position' in features.columns else features
    y = sample_data['position']
    
    print(f"Features X : {X.shape}")
    print(f"Target y : {y.shape}")
    print(f"Classes uniques dans y : {y.unique()}")
    print("Début de l'entraînement...")
    
    try:
        metrics = model.train(X, y)
        print(f"Précision du modèle : {metrics['accuracy']:.3f}")
        
        # Test de prédiction
        predictions = model.predict(X)
        print(f"Prédictions : {predictions}")
        
        print("\n=== Architecture testée avec succès ! ===")
    except Exception as e:
        print(f"Erreur lors de l'entraînement : {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()