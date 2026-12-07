# 08 – Dossier technique

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages** (le détail est dans le code et ses fichiers README)

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | 07/12/2026 | Équipe | Template |
| 0.2 | 07/12/2026 | Ariel | Partie données et infra rédigée ; sections ML, RAG et BI à compléter par Mathis et Fabrice |

---

## 1. Organisation du dépôt

```
.
├── docs/                    # Livrables documentaires + feuille de route
├── infra/postgres/init.sh   # Schémas raw/silver/gold/rag, pgvector, utilisateur bi_reader
├── pipelines/               # Axe 1 (Ariel)
│   ├── config.py            # Paramètres (.env), seuils RM1 provisoires
│   ├── storage.py           # Écriture Bronze / Silver / Gold
│   ├── ingestion/           # sante.py (S1), meteo.py (S2), hubeau.py (S3), scraping.py (S4)
│   ├── transform/           # silver.py, gold.py
│   ├── quality/checks.py    # Contrôles qualité
│   └── flows.py             # Flows Prefect + ligne de commande
├── ml/                      # Axe 2 (Mathis)
├── rag/                     # Axe 3 (Fabrice)
├── bi/                      # Axe 4 (Mathis)
├── app/                     # Interface Streamlit (Fabrice)
├── tests/                   # pytest, données synthétiques, sans réseau
├── .github/workflows/ci.yml # Lint + tests à chaque pull request
├── docker-compose.yml, Dockerfile
├── requirements.txt, requirements-dev.txt, pyproject.toml, .pre-commit-config.yaml
└── .env.example
```

## 2. Prérequis et installation

| Prérequis | Version |
|---|---|
| Docker Desktop / Docker Compose | Compose v2 |
| Python | 3.11 ou plus |
| Power BI Desktop | (BI, Mathis) |

```bash
git clone https://github.com/Ktar225/Projet-etude-.git
cd Projet-etude-
cp .env.example .env                       # mots de passe, DEPARTEMENTS
docker compose up -d db prefect-server mlflow
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pre-commit install
```

Services : Postgres `localhost:5432`, Prefect `http://localhost:4200`, MLflow `http://localhost:5000`. `docker compose up -d` lance aussi le `worker`, qui planifie les flows.

### Variables d'environnement
| Variable | Description | Obligatoire |
|---|---|---|
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | Création de la base par Docker | Oui |
| `POSTGRES_URL` | Connexion des pipelines (vide = Parquet seulement) | Non |
| `BI_READER_PASSWORD` | Mot de passe de l'utilisateur BI en lecture seule | Oui |
| `DEPARTEMENTS` | Départements de la région de démo, ex. `22,29,35,56` | Oui pour S2, S3, S4 |
| `SAISONS` | Saisons traitées (défaut 2020 à 2025) | Non |
| `DATA_DIR` | Dossier des données locales (défaut `data`) | Non |
| `S1_DATASET` | Slug du jeu S1 sur data.gouv.fr (sinon recherche automatique) | Non |
| `METEOFRANCE_API_KEY` | API Météo-France (pas nécessaire pour les fichiers data.gouv) | Non |
| `LLM_API_KEY` | Fournisseur de LLM (vide si Ollama) | RAG |

## 3. Exécution

| Action | Commande |
|---|---|
| Ingestion complète (historique) + transformation | `python -m pipelines.flows backfill` |
| Prélèvements (S1) et profils (S4) | `python -m pipelines.flows ingest-saison` |
| Météo (S2) et débits (S3) | `python -m pipelines.flows ingest-jour` |
| Recalcul Silver + Gold | `python -m pipelines.flows transform` |
| Planification (fait par le worker Docker) | `python -m pipelines.flows serve` |
| Tests et lint | `pytest` · `ruff check .` |
| Entraînement du modèle | `[python -m ml.train]` (Mathis) |
| Indexation du corpus | `[python -m rag.index]` (Fabrice) |
| Interface | `[streamlit run app/main.py]` (Fabrice) |

## 4. Pipelines de données

| Module | Source | Méthode | Sortie Bronze | Particularités |
|---|---|---|---|---|
| `ingestion/sante.py` | data.gouv.fr (S1) | API data.gouv : liste des ressources, sélection par saison et type (résultats, liste, caractéristiques) | `bronze/sante/` | Latin-1, « ; », décimales « , » ; intitulés variables selon les saisons |
| `ingestion/meteo.py` | data.gouv.fr (S2) | Ressources `QUOT_departement_XX_periode_..._RR-T-Vent` filtrées sur la période utile | `bronze/meteo/` | `.csv.gz`, toutes les stations du département |
| `ingestion/hubeau.py` | Hub'Eau v2 (S3) | `referentiel/stations` par département, puis `obs_elab` (QmnJ) par lots de 20 stations | `bronze/hydro/` (JSON) | Pagination par le lien `next`, débits en l/s |
| `ingestion/scraping.py` | baignades.sante.gouv.fr (S4) | Liens `url_profil` de S1, HTML + PDF liés | `bronze/profils/` | robots.txt, 2 s entre requêtes, région de démo seulement |

Toutes les requêtes passent par `ingestion/common.py` (User-Agent, 4 essais, attente exponentielle). Chaque fichier Bronze a un `.meta.json` (URL, date d'ingestion, taille), repris dans Silver (`fichier_source`, `ingere_le`). Les règles T1 à T7 et le contrat Gold sont décrits dans le livrable 04.

Sans réseau, on peut déposer les fichiers à la main dans `data/bronze/<source>/<AAAA-MM-JJ>/` puis lancer `transform`.

## 5. Modèle ML

<!-- Mathis -->
- **Notebooks :** [liste et rôle de chacun]
- **Variables utilisées :** colonnes de `gold.features_prelevement` (voir 04, §4) [à confirmer]
- **Modèle retenu et hyperparamètres :** [ ]
- **Sauvegarde :** [MLflow, nom et version du modèle]
- **Utilisation :** `predict(site_id, date) -> probabilité`, écrit dans `gold.fait_prediction`

## 6. Système RAG

<!-- Fabrice -->
| Paramètre | Valeur | Justification |
|---|---|---|
| Extraction PDF | [PyMuPDF / unstructured] | [ ] |
| Taille des segments / chevauchement | [512 / 64 tokens] | [ ] |
| Modèle d'embedding | [`bge-m3`] | [ ] |
| Nombre de passages récupérés (top-k) | [5] | [ ] |
| LLM | [ ] | [ ] |
| Prompt système | voir `rag/prompts.py` | – |

## 7. Business Intelligence

<!-- Mathis -->
- **Source des données :** vues sur `gold.*`, connexion `bi_reader` (lecture seule)
- **Pages du tableau de bord :** [Vue d'ensemble · Sites · Performance du modèle · …]
- **Mesures calculées (DAX / SQL) :** [ ]

## 8. Conventions de développement

- **Branches :** `main` (stable, protégée), `dev`, `feature/<ticket>-<description>`.
- **Commits :** Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`…).
- **Revue :** chaque pull request est relue par le binôme sous 48 h (Ariel ↔ Mathis, Mathis ↔ Fabrice, Fabrice ↔ Ariel).
- **Qualité du code :** `ruff` (lint + formatage) via `pre-commit` et en CI ; `pytest` en CI.
- **Données :** jamais de données ni de secrets dans Git (`data/` et `.env` sont ignorés).

## 9. Problèmes connus

| Problème | Contournement |
|---|---|
| Intitulés de colonnes S1 qui changent selon les saisons | Repérage par mots-clés (`silver.renommer`) ; à vérifier sur les 6 saisons réelles |
| Rattachement hydro au plus proche, pas forcément en amont | Distance maximale 15 km ; amélioration possible avec le code du cours d'eau |
| Seuils de non-conformité provisoires | Paramètre `SEUILS_RM1`, mis à jour après l'action A2 bis |
| Unité des débits Hub'Eau (l/s) à confirmer sur données réelles | Conversion isolée dans `silver_hydro` |
