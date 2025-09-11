# Script PowerShell - Ingestion quotidienne TurfRace
# Usage: exécuter via le planificateur de tâches Windows

# Activer conda env turfrace
conda activate turfrace

# Lancer ingestion de la date du jour
$today = Get-Date -Format "yyyy-MM-dd"
python -c "from src.db.init_db import init_db; init_db()"
python -c "from src.ingestion.pipeline import IngestionPipeline; print('rows:', IngestionPipeline().run(date='$today'))"