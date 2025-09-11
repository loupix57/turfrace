# Routes API pour les statistiques

from fastapi import APIRouter, HTTPException, Query
from typing import Optional, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import func
from src.db.session import SessionLocal
from src.db.models import Race, Entry, Horse, Jockey, Trainer, Track

router = APIRouter()

@router.get("/")
async def get_statistics(
    start_date: Optional[str] = Query(None, description="Date de début (YYYY-MM-DD)"),
    end_date: Optional[str] = Query(None, description="Date de fin (YYYY-MM-DD)"),
    track: Optional[str] = Query(None, description="Nom de l'hippodrome"),
    bet_type: Optional[str] = Query(None, description="Type de pari"),
):
    try:
        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
        if not end_date:
            end_date = datetime.now().strftime("%Y-%m-%d")
        try:
            start = datetime.strptime(start_date, "%Y-%m-%d").date()
            end = datetime.strptime(end_date, "%Y-%m-%d").date()
        except ValueError:
            raise HTTPException(status_code=400, detail="Format de date invalide. Utilisez YYYY-MM-DD")

        with SessionLocal() as db:
            q_races = db.query(Race).filter(Race.date.between(start, end))
            if track:
                q_races = q_races.join(Track, isouter=True).filter(Track.name == track)
            if bet_type:
                q_races = q_races.filter(Race.bet_type == bet_type.strip().lower())

            race_ids = [r.id for r in q_races.all()]
            if not race_ids:
                return {"success": True, "statistics": {"period": f"{start_date} to {end_date}", "total_races": 0}}

            q_entries = db.query(Entry).filter(Entry.race_id.in_(race_ids))
            total_entries = q_entries.count()
            avg_odds = db.query(func.avg(Entry.odds)).filter(Entry.race_id.in_(race_ids)).scalar() or 0.0

            # Distribution des positions
            position_counts = db.query(Entry.position, func.count()).filter(Entry.race_id.in_(race_ids)).group_by(Entry.position).all()
            position_distribution = {int(pos): int(cnt) for pos, cnt in position_counts if pos is not None}

            # Top jockeys
            top_jockeys = (
                db.query(Jockey.name, func.count(Entry.id))
                .join(Entry, Entry.jockey_id == Jockey.id)
                .filter(Entry.race_id.in_(race_ids))
                .group_by(Jockey.name)
                .order_by(func.count(Entry.id).desc())
                .limit(10)
                .all()
            )
            top_jockeys_dict = {name: int(cnt) for name, cnt in top_jockeys if name is not None}

            # Top entraîneurs
            top_trainers = (
                db.query(Trainer.name, func.count(Entry.id))
                .join(Entry, Entry.trainer_id == Trainer.id)
                .filter(Entry.race_id.in_(race_ids))
                .group_by(Trainer.name)
                .order_by(func.count(Entry.id).desc())
                .limit(10)
                .all()
            )
            top_trainers_dict = {name: int(cnt) for name, cnt in top_trainers if name is not None}

            stats = {
                "period": f"{start_date} to {end_date}",
                "total_races": len(race_ids),
                "total_entries": total_entries,
                "average_odds": float(avg_odds),
                "position_distribution": position_distribution,
                "top_jockeys": top_jockeys_dict,
                "top_trainers": top_trainers_dict,
            }

            return {"success": True, "statistics": stats}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors du calcul des statistiques: {str(e)}")

@router.get("/trends")
async def get_trends(
    days: int = Query(30, ge=1, le=365, description="Nombre de jours"),
    metric: str = Query("entries", description="Metric: entries|races")
):
    try:
        end = datetime.now().date()
        start = end - timedelta(days=days)
        with SessionLocal() as db:
            if metric == "races":
                rows = (
                    db.query(Race.date, func.count(Race.id))
                    .filter(Race.date.between(start, end))
                    .group_by(Race.date)
                    .order_by(Race.date)
                    .all()
                )
            else:
                rows = (
                    db.query(Race.date, func.count(Entry.id))
                    .join(Entry, Entry.race_id == Race.id)
                    .filter(Race.date.between(start, end))
                    .group_by(Race.date)
                    .order_by(Race.date)
                    .all()
                )
            daily = [{"date": d.isoformat(), "count": int(c)} for d, c in rows]
            return {"success": True, "trends": {"metric": metric, "daily": daily, "period": f"{start} to {end}"}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse des tendances: {str(e)}")