# Routes API pour les courses

from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
from datetime import datetime, date
import pandas as pd
from src.data_collectors.race_collector import RaceDataCollector
from src.data_processors.data_processor import DataProcessor
from src.db.session import SessionLocal
from src.db.models import Race, Track, Entry, Horse, Jockey, Trainer

router = APIRouter()

# Instances globales
collector = RaceDataCollector()
processor = DataProcessor()

@router.get("/")
async def get_races(
    date: Optional[str] = Query(None, description="Date de la course (YYYY-MM-DD)"),
    track: Optional[str] = Query(None, description="Nom de l'hippodrome"),
    bet_type: Optional[str] = Query(None, description="Type de pari: quinte, quarte, tierce"),
    page: int = Query(1, ge=1, description="Numéro de page (>=1)"),
    page_size: int = Query(20, ge=1, le=200, description="Taille de page"),
    sort_by: Optional[str] = Query("date", description="Champ de tri: date"),
    sort_dir: Optional[str] = Query("desc", description="Sens de tri: asc|desc"),
):
    """
    Récupère la liste des courses (DB si disponible, sinon fallback collecteur)
    """
    try:
        # 1) Essayer via la base SQLite
        with SessionLocal() as db:
            query = db.query(Race)
            if date:
                try:
                    target_date = datetime.strptime(date, "%Y-%m-%d").date()
                    query = query.filter(Race.date == target_date)
                except ValueError:
                    raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez YYYY-MM-DD")
            if bet_type:
                query = query.filter(Race.bet_type == bet_type.strip().lower())
            if track:
                # Filtrer via jointure sur Track
                query = query.join(Track, isouter=True).filter(Track.name == track)

            # Tri
            if sort_by == "date":
                if sort_dir == "asc":
                    query = query.order_by(Race.date.asc())
                else:
                    query = query.order_by(Race.date.desc())
            else:
                query = query.order_by(Race.date.desc())

            # Pagination
            total = query.count()
            items = query.offset((page - 1) * page_size).limit(page_size).all()

            if items:
                data = []
                for r in items:
                    data.append({
                        "race_internal_id": r.id,
                        "race_id": r.external_id,
                        "date": r.date.isoformat() if r.date else None,
                        "distance": r.distance,
                        "surface": r.surface,
                        "bet_type": r.bet_type,
                        "track": r.track.name if r.track else None
                    })
                return {
                    "success": True,
                    "data": data,
                    "count": len(data),
                    "total": total,
                    "page": page,
                    "page_size": page_size,
                    "source": "db"
                }

        # 2) Fallback collecteur (ancien comportement)
        if date:
            race_data = collector.collect_race_data(date, track)
        else:
            today = datetime.now().strftime("%Y-%m-%d")
            race_data = collector.collect_race_data(today, track)
        
        # Filtrer par type de pari si demandé
        if bet_type and 'bet_type' in race_data.columns:
            bt = str(bet_type).strip().lower()
            race_data = race_data[race_data['bet_type'].astype(str).str.lower() == bt]
        
        # Pagination simple côté DataFrame
        total = len(race_data)
        start = (page - 1) * page_size
        end = start + page_size
        race_data = race_data.iloc[start:end]
        
        return {
            "success": True,
            "data": race_data.to_dict('records'),
            "count": len(race_data),
            "total": total,
            "page": page,
            "page_size": page_size,
            "source": "collector"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des courses: {str(e)}")

@router.get("/{race_id}")
async def get_race_details(race_id: str):
    """
    Récupère les détails d'une course spécifique (DB si possible)
    """
    try:
        with SessionLocal() as db:
            race = db.query(Race).filter(Race.external_id == race_id).first()
            if race:
                details = {
                    "race_id": race.external_id,
                    "date": race.date.isoformat() if race.date else None,
                    "track": race.track.name if race.track else None,
                    "distance": race.distance,
                    "surface": race.surface,
                    "bet_type": race.bet_type,
                    "entries_count": db.query(Entry).filter(Entry.race_id == race.id).count(),
                }
                return {"success": True, "data": details, "source": "db"}
        
        # Fallback exemple
        race_details = {
            "race_id": race_id,
            "date": "2024-01-15",
            "track": "Hippodrome de ParisLongchamp",
            "distance": 2000,
            "surface": "turf",
            "bet_type": None,
            "horses": []
        }
        
        return {"success": True, "data": race_details, "source": "collector"}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération de la course: {str(e)}")

@router.get("/{race_id}/horses")
async def get_race_horses(race_id: str):
    """
    Récupère la liste des chevaux d'une course (DB si possible)
    """
    try:
        with SessionLocal() as db:
            race = db.query(Race).filter(Race.external_id == race_id).first()
            if race:
                q = (
                    db.query(Entry, Horse, Jockey, Trainer)
                    .join(Horse, Entry.horse_id == Horse.id)
                    .join(Jockey, Entry.jockey_id == Jockey.id, isouter=True)
                    .join(Trainer, Entry.trainer_id == Trainer.id, isouter=True)
                    .filter(Entry.race_id == race.id)
                )
                rows = q.all()
                data = []
                for entry, horse, jockey, trainer in rows:
                    data.append({
                        "horse_id": horse.id,
                        "horse_name": horse.name,
                        "jockey": jockey.name if jockey else None,
                        "trainer": trainer.name if trainer else None,
                        "odds": entry.odds,
                        "position": entry.position,
                    })
                return {"success": True, "data": data, "race_id": race_id, "source": "db"}
        
        # Fallback de démonstration
        horses_data = pd.DataFrame({
            'horse_id': ['H001', 'H002', 'H003'],
            'name': ['Cheval A', 'Cheval B', 'Cheval C'],
            'jockey': ['Jockey 1', 'Jockey 2', 'Jockey 3'],
            'trainer': ['Entraîneur 1', 'Entraîneur 2', 'Entraîneur 3'],
            'odds': [3.5, 2.1, 4.2],
            'weight': [58.5, 59.0, 57.5]
        })
        
        return {
            "success": True,
            "data": horses_data.to_dict('records'),
            "race_id": race_id,
            "source": "collector"
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des chevaux: {str(e)}")

@router.get("/historical/{start_date}/{end_date}")
async def get_historical_races(
    start_date: str,
    end_date: str,
    limit: int = Query(100, description="Nombre maximum de courses à retourner")
):
    """
    Récupère les courses historiques sur une période
    """
    try:
        # Validation des dates
        try:
            datetime.strptime(start_date, "%Y-%m-%d")
            datetime.strptime(end_date, "%Y-%m-%d")
        except ValueError:
            raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez YYYY-MM-DD")
        
        # Fallback collector (historique non encore branché DB)
        historical_data = collector.collect_historical_data(start_date, end_date)
        
        # Limiter le nombre de résultats
        if len(historical_data) > limit:
            historical_data = historical_data.head(limit)
        
        return {
            "success": True,
            "data": historical_data.to_dict('records') if not historical_data.empty else [],
            "count": len(historical_data),
            "period": f"{start_date} to {end_date}"
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de la récupération des données historiques: {str(e)}")