# Configuration de l'application TurfRace

import os
from pathlib import Path
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Chemins du projet
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
MODELS_DIR = DATA_DIR / "models"

# Configuration de la base de données
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///data/turfrace.db")

# Configuration des APIs externes
API_KEYS = {
    "genybet": os.getenv("GENYBET_API_KEY"),
    "pmu": os.getenv("PMU_API_KEY"),
    "equidia": os.getenv("EQUIDIA_API_KEY")
}

# Configuration du logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = PROJECT_ROOT / "logs" / "turfrace.log"

# Configuration des modèles ML
MODEL_CONFIG = {
    "xgboost": {
        "n_estimators": 100,
        "max_depth": 6,
        "learning_rate": 0.1
    },
    "random_forest": {
        "n_estimators": 100,
        "max_depth": 10,
        "random_state": 42
    }
}

# Créer les dossiers nécessaires
for directory in [DATA_DIR, RAW_DATA_DIR, PROCESSED_DATA_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)