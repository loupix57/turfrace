# Roadmap et TODO TurfRace

## TODO priorisé

- API - stats SQLite: récents, agrégats, tendances
- API - filtres avancés: recherche partielle hippodrome, surface, plage de distance
- API - doc pagination/tri: clarifier `page`, `page_size`, `sort_by`, `sort_dir`
- Scraping réel PMU/Geny/Equidia: respect robots, UA, throttling
- Scraping - sélecteurs/parsers robustes: courses, partants, résultats
- DB - index SQL utiles: `date`, `bet_type`, `track_id`
- ETL - nettoyage/normalisation: cohérence noms, unités, types
- Ingestion quotidienne: script + doc planification Windows (sans && ni |)
- ML - features enrichies: historique cheval/jockey/entraîneur, terrain, distance
- ML - pipeline entraînement: scripts, configs, stockage métriques
- ML - registry modèle: versionning, sauvegarde/chargement standardisé
- UI Streamlit: filtres par `bet_type`, comparateur de chevaux, picks
- API - auth + rate limiting: clé simple et limites basiques
- Logging/monitoring: centraliser logs ingestion/API, latences, erreurs
- CI GitHub Actions: lint, unit tests, API tests
- Docs: README détaillé (API, env, scripts, exemples)
- Endpoints export: CSV/Parquet pour courses, prédictions
- Webhooks/notifications: nouvelles courses (optionnel)
- Sécurité: revue UA, robots, secrets, périmètres

## Roadmap proposée

### Semaine 1
- API stats SQLite (agrégats, tendances basiques)
- Index DB + ETL cleaning
- Doc pagination/tri

### Semaine 2
- Scraping réel PMU/Geny avec parsers robustes
- Ingestion quotidienne planifiée
- Tests API supplémentaires

### Semaine 3
- ML features enrichies + pipeline entraînement
- Registry modèle + métriques
- UI Streamlit v1 avec filtres et visualisations

### Semaine 4
- Auth + rate limiting
- Exports CSV/Parquet
- CI GitHub Actions, logging/monitoring
- Docs finalisation et sécurité