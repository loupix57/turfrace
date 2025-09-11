# Ingestion quotidienne - Windows Task Scheduler

## Pré-requis
- Miniconda/Anaconda installé
- Environnement `turfrace` déjà créé

## Script à exécuter
Utiliser le script PowerShell suivant:

- `scripts/daily_ingestion.ps1`

Ce script:
- active l'environnement `turfrace`
- initialise la DB (création des tables si besoin)
- lance l'ingestion pour la date du jour

## Planification (Task Scheduler)
1. Ouvrir le Planificateur de tâches
2. Créer une tâche de base
3. Déclencheur: Quotidien, à l'heure souhaitée
4. Action: Démarrer un programme
   - Programme/Script: `powershell.exe`
   - Arguments: `-ExecutionPolicy Bypass -File "C:\chemin\vers\scripts\daily_ingestion.ps1"`
   - Démarrer dans: `C:\Users\...\TurfRace`

## Remarques
- Ne pas utiliser `&&` ni `|` dans les commandes, exécuter une commande par ligne
- Vérifier que `conda activate turfrace` fonctionne dans PowerShell (profil conda initialisé)
- Pour tester à la main:
  - Ouvrir PowerShell
  - `conda activate turfrace`
  - `python -c "from src.db.init_db import init_db; init_db()"`
  - `python -c "from src.ingestion.pipeline import IngestionPipeline; print('rows:', IngestionPipeline().run(date='2024-01-15'))"`