# 08 – Dossier technique

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages** (le détail est dans le code et ses fichiers README)

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Organisation du dépôt

```
.
├── docs/                 # Livrables documentaires
├── pipelines/
│   ├── ingestion/        # Un module par source (sante.py, meteo.py, hubeau.py, scraping.py)
│   ├── transform/        # Bronze → Silver → Gold
│   ├── quality/          # Contrôles qualité
│   └── flows.py          # Flows Prefect
├── ml/
│   ├── notebooks/        # Analyse exploratoire, expérimentations
│   ├── features.py
│   ├── train.py
│   └── predict.py
├── rag/
│   ├── corpus/           # PDF (ou script de téléchargement)
│   ├── index.py          # Extraction, découpage, embeddings
│   ├── query.py          # Recherche et génération
│   └── eval/             # Jeu de questions et évaluation RAGAS
├── bi/                   # Vues SQL, fichier .pbix ou export du tableau de bord
├── app/                  # Interface Streamlit
├── tests/
├── docker-compose.yml
├── requirements.txt
└── .env.example
```

## 2. Prérequis et installation

| Prérequis | Version |
|---|---|
| Docker / Docker Compose | [ ] |
| Python | [3.11+] |
| [Power BI Desktop] | [ ] |

```bash
git clone [URL_DU_DEPOT]
cd [projet]
cp .env.example .env        # renseigner les clés API
docker compose up -d
```

### Variables d'environnement
| Variable | Description | Obligatoire |
|---|---|---|
| `POSTGRES_URL` | Connexion à la base | Oui |
| `METEOFRANCE_API_KEY` | Clé de l'API Météo-France | [ ] |
| `LLM_API_KEY` | Clé du fournisseur de LLM (ou vide si Ollama) | [ ] |
| [ ] | [ ] | [ ] |

## 3. Exécution

| Action | Commande |
|---|---|
| Ingestion complète (historique) | `[python -m pipelines.flows --backfill]` |
| Pipeline quotidien | `[prefect deployment run ...]` |
| Entraînement du modèle | `[python -m ml.train]` |
| Indexation du corpus | `[python -m rag.index]` |
| Lancement de l'interface | `[streamlit run app/main.py]` |
| Tests | `[pytest]` |

## 4. Pipelines de données

<!-- Pour chaque source : endpoint, pagination, gestion des erreurs, format de sortie. -->
| Module | Source | Méthode | Sortie | Particularités |
|---|---|---|---|---|
| `ingestion/sante.py` | data.gouv | Téléchargement CSV | `raw.prelevements` | [encodage, séparateur] |
| `ingestion/meteo.py` | Météo-France | [ ] | `raw.meteo` | [ ] |
| `ingestion/hubeau.py` | Hub'Eau | API REST paginée | `raw.hydro` | [limites de requêtes] |
| `ingestion/scraping.py` | baignades.sante.gouv.fr | BeautifulSoup | `raw.sites_web` | [rythme limité] |

## 5. Modèle ML

- **Notebooks :** [liste et rôle de chacun]
- **Variables utilisées :** [liste]
- **Modèle retenu et hyperparamètres :** [ ]
- **Sauvegarde :** [MLflow, nom et version du modèle]
- **Utilisation :** `predict(site_id, date) -> probabilité`

## 6. Système RAG

| Paramètre | Valeur | Justification |
|---|---|---|
| Extraction PDF | [PyMuPDF / unstructured] | [ ] |
| Taille des segments / chevauchement | [512 / 64 tokens] | [ ] |
| Modèle d'embedding | [`bge-m3`] | [ ] |
| Nombre de passages récupérés (top-k) | [5] | [ ] |
| LLM | [ ] | [ ] |
| Prompt système | voir `rag/prompts.py` | – |

## 7. Business Intelligence

- **Source des données :** vues `gold.*`
- **Pages du tableau de bord :** [Vue d'ensemble · Sites · Performance du modèle · …]
- **Mesures calculées (DAX / SQL) :** [ ]

## 8. Conventions de développement

- **Branches :** `main` (stable), `dev`, `feature/<ticket>-<description>`
- **Commits :** [Conventional Commits : `feat:`, `fix:`, `docs:`…]
- **Revue :** chaque pull request est relue par au moins 1 membre.
- **Qualité du code :** [ruff, black, pre-commit]

## 9. Problèmes connus

| Problème | Contournement |
|---|---|
| [ ] | [ ] |
