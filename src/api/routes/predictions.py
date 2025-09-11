# Routes API pour les prédictions

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional, Dict, Any
import pandas as pd
import numpy as np
from src.models.prediction_model import PredictionModel
from src.data_collectors.race_collector import RaceDataCollector
from src.data_processors.data_processor import DataProcessor

router = APIRouter()

# Instances globales
model = PredictionModel("random_forest")
collector = RaceDataCollector()
processor = DataProcessor()

@router.get("/")
async def get_predictions(
    race_id: Optional[str] = Query(None, description="ID de la course"),
    date: Optional[str] = Query(None, description="Date de la course (YYYY-MM-DD)"),
    model_type: str = Query("random_forest", description="Type de modèle à utiliser")
):
    """
    Génère des prédictions pour une course
    """
    try:
        # Changer le type de modèle si nécessaire
        if model_type != model.model_type:
            model.model_type = model_type
            model.is_trained = False
        
        # Récupérer les données de la course
        if race_id:
            # Récupérer depuis la base de données (à implémenter)
            race_data = pd.DataFrame({
                'odds': [3.5, 2.1, 4.2, 1.8, 5.0],
                'jockey': ['Jockey A', 'Jockey B', 'Jockey C', 'Jockey A', 'Jockey D'],
                'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 1', 'Trainer 3', 'Trainer 2'],
                'horse_name': ['Cheval A', 'Cheval B', 'Cheval C', 'Cheval D', 'Cheval E']
            })
        elif date:
            race_data = collector.collect_race_data(date)
        else:
            raise HTTPException(status_code=400, detail="Vous devez fournir soit race_id soit date")
        
        # Préparer les features
        features = model.prepare_features(race_data)
        
        # Si le modèle n'est pas entraîné, l'entraîner avec des données d'exemple
        if not model.is_trained:
            # Données d'entraînement d'exemple
            training_data = pd.DataFrame({
                'odds': [3.5, 2.1, 4.2, 1.8, 5.0, 2.5, 3.8, 1.5, 4.0, 2.8] * 5,
                'jockey': ['Jockey A', 'Jockey B', 'Jockey C', 'Jockey A', 'Jockey D'] * 5,
                'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 1', 'Trainer 3', 'Trainer 2'] * 5,
                'position': [0, 1, 2, 0, 1, 2, 0, 1, 2, 0] * 5
            })
            
            X_train = model.prepare_features(training_data)
            y_train = training_data['position']
            model.train(X_train, y_train)
        
        # Faire les prédictions
        predictions = model.predict(features)
        probabilities = model.predict_proba(features)
        
        # Formater les résultats
        results = []
        for i, (horse_name, pred, prob) in enumerate(zip(race_data['horse_name'], predictions, probabilities)):
            results.append({
                'horse_name': horse_name,
                'predicted_position': int(pred),
                'confidence': float(max(prob)),
                'probabilities': {
                    f'position_{j}': float(prob[j]) for j in range(len(prob))
                },
                'odds': float(race_data.iloc[i]['odds'])
            })
        
        # Trier par position prédite
        results.sort(key=lambda x: x['predicted_position'])
        
        return {
            "success": True,
            "race_id": race_id or f"race_{date}",
            "model_type": model_type,
            "predictions": results,
            "total_horses": len(results)
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la génération des prédictions: {str(e)}")

@router.post("/train")
async def train_model(
    model_type: str = Query("random_forest", description="Type de modèle à entraîner"),
    start_date: Optional[str] = Query(None, description="Date de début des données d'entraînement"),
    end_date: Optional[str] = Query(None, description="Date de fin des données d'entraînement")
):
    """
    Entraîne le modèle de prédiction
    """
    try:
        # Changer le type de modèle
        model.model_type = model_type
        model.is_trained = False
        
        # Récupérer les données d'entraînement
        if start_date and end_date:
            training_data = collector.collect_historical_data(start_date, end_date)
        else:
            # Utiliser des données d'exemple
            training_data = pd.DataFrame({
                'odds': [3.5, 2.1, 4.2, 1.8, 5.0, 2.5, 3.8, 1.5, 4.0, 2.8] * 10,
                'jockey': ['Jockey A', 'Jockey B', 'Jockey C', 'Jockey A', 'Jockey D'] * 10,
                'trainer': ['Trainer 1', 'Trainer 2', 'Trainer 1', 'Trainer 3', 'Trainer 2'] * 10,
                'position': [0, 1, 2, 0, 1, 2, 0, 1, 2, 0] * 10
            })
        
        # Préparer les features
        X = model.prepare_features(training_data)
        y = training_data['position']
        
        # Entraîner le modèle
        metrics = model.train(X, y)
        
        return {
            "success": True,
            "model_type": model_type,
            "training_samples": len(training_data),
            "accuracy": metrics['accuracy'],
            "message": "Modèle entraîné avec succès"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'entraînement: {str(e)}")

@router.get("/model/status")
async def get_model_status():
    """
    Retourne le statut du modèle actuel
    """
    return {
        "success": True,
        "model_type": model.model_type,
        "is_trained": model.is_trained,
        "feature_columns": model.feature_columns if hasattr(model, 'feature_columns') else []
    }

@router.post("/model/save")
async def save_model(filepath: str = Query("data/models/model.pkl", description="Chemin de sauvegarde")):
    """
    Sauvegarde le modèle entraîné
    """
    try:
        if not model.is_trained:
            raise HTTPException(status_code=400, detail="Le modèle doit être entraîné avant d'être sauvegardé")
        
        model.save_model(filepath)
        
        return {
            "success": True,
            "filepath": filepath,
            "message": "Modèle sauvegardé avec succès"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la sauvegarde: {str(e)}")

@router.post("/model/load")
async def load_model(filepath: str = Query("data/models/model.pkl", description="Chemin du modèle à charger")):
    """
    Charge un modèle sauvegardé
    """
    try:
        model.load_model(filepath)
        
        return {
            "success": True,
            "filepath": filepath,
            "model_type": model.model_type,
            "message": "Modèle chargé avec succès"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du chargement: {str(e)}")