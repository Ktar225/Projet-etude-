# pipelines/ – Data Engineering (Ariel)

Ingestion des sources, couches Bronze / Silver / Gold, contrôles qualité, orchestration Prefect.

| Dossier / fichier | Rôle |
|---|---|
| `ingestion/sante.py` | S1 – prélèvements, liste des sites, caractéristiques (data.gouv.fr) |
| `ingestion/meteo.py` | S2 – Météo-France quotidien (pluie, températures) par département |
| `ingestion/hubeau.py` | S3 – Hub'Eau Hydrométrie (stations, débits moyens journaliers) |
| `ingestion/scraping.py` | S4 – profils de baignade (liens fournis par S1), pour le corpus RAG |
| `transform/silver.py` | Bronze → Silver : typage, règles T1, T2, T7 |
| `transform/gold.py` | Silver → Gold : rattachement des stations (T3), variables (T4), cible (T5) |
| `quality/checks.py` | Contrôles qualité, rapport dans `data/qualite/` |
| `flows.py` | Flows Prefect et ligne de commande |

```bash
python -m pipelines.flows backfill     # historique complet : S1, S2, S3 puis transform
python -m pipelines.flows transform    # recalcul Silver + Gold depuis le Bronze existant
```

Sans réseau, déposer les fichiers à la main dans `data/bronze/<source>/<AAAA-MM-JJ>/`
(noms attendus : `resultats_2025.csv`, `sites_2025.csv`, `caracteristiques_2025.csv`).
