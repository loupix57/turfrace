# Déploiement Docker sur Raspberry Pi 2B+

## Prérequis
- Raspberry Pi 2B+ (ARMv7)
- Docker et docker-compose installés
- Accès SSH au RPi

## Fichiers
- `Dockerfile` (base arm32v7/python)
- `.dockerignore`
- `docker-compose.yml`

## Déploiement
Sur le Raspberry Pi:

1. Cloner le repo
```
git clone https://github.com/votre-username/TurfRace.git
cd TurfRace
```

2. Construire l'image (peut prendre du temps sur RPi2)
```
sudo docker compose build
```

3. Initialiser les dossiers data
```
mkdir -p data
mkdir -p data/raw
mkdir -p data/processed
mkdir -p data/models
```

4. Lancer l'API
```
sudo docker compose up -d
```

5. Vérifier
```
sudo docker ps
```
Visiter `http://<ip_du_rpi>:8000` et `http://<ip_du_rpi>:8000/docs`.

## Mise à jour
1. `git pull`
2. `sudo docker compose build`
3. `sudo docker compose up -d`

## Ingestion quotidienne (option)
- Créer un conteneur séparé ou exécuter périodiquement une commande dans le conteneur `api`:
```
sudo docker exec -it turfrace_api python -c "from src.ingestion.pipeline import IngestionPipeline; import datetime; print('rows:', IngestionPipeline().run(date=datetime.date.today().isoformat()))"
```
Planifier avec `cron` (adapter le chemin) sans opérateurs chaînés:
```
crontab -e
```
Entrée exemple (tous les jours à 08h05):
```
5 8 * * * /usr/bin/docker exec turfrace_api python -c "from src.ingestion.pipeline import IngestionPipeline; import datetime; print('rows:', IngestionPipeline().run(date=datetime.date.today().isoformat()))" >> /home/pi/turfrace_ingestion.log 2>&1
```

## Notes
- Le build Python/ML sur RPi2 peut être long. Envisager des wheels précompilés ou réduire les dépendances au strict nécessaire en prod si besoin.
- SQLite est monté en volume `./data`, persistant sur l'hôte.