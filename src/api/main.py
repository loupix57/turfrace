# Module principal de l'API TurfRace

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.api.routes import races, predictions, statistics

app = FastAPI(
    title="TurfRace API",
    description="API pour l'analyse et la prédiction des courses hippiques",
    version="1.0.0"
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routes
app.include_router(races.router, prefix="/api/v1/races", tags=["races"])
app.include_router(predictions.router, prefix="/api/v1/predictions", tags=["predictions"])
app.include_router(statistics.router, prefix="/api/v1/statistics", tags=["statistics"])

@app.get("/")
async def root():
    return {
        "message": "Bienvenue sur l'API TurfRace !",
        "version": "1.0.0",
        "endpoints": {
            "races": "/api/v1/races",
            "predictions": "/api/v1/predictions", 
            "statistics": "/api/v1/statistics",
            "docs": "/docs"
        }
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "TurfRace API"}

@app.get("/info")
async def api_info():
    return {
        "name": "TurfRace API",
        "description": "API pour l'analyse et la prédiction des courses hippiques",
        "version": "1.0.0",
        "features": [
            "Collecte de données de courses",
            "Prédictions basées sur ML",
            "Statistiques détaillées",
            "Analyse des tendances"
        ]
    }