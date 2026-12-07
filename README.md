# Prévision de la qualité des eaux de baignade

> Projet d'étude M2 BDAI 2026-2027 – Sup de Vinci – Tutrice : Zineb LAMRI

Solution Data & IA qui estime chaque jour le risque de contamination bactérienne des sites de baignade, à partir de la pluie, du débit des cours d'eau et de l'historique des contrôles sanitaires. Elle outille la décision de fermeture préventive grâce à un assistant réglementaire (RAG) et à un tableau de bord de pilotage.

## Composantes

| Axe | Contenu |
|---|---|
| Data Engineering | Ingestion des prélèvements (ministère de la Santé), de la météo (Météo-France), de l'hydrométrie (Hub'Eau), scraping, corpus PDF ; architecture en couches Bronze / Silver / Gold ; orchestration |
| Machine Learning | Classification « prélèvement non conforme » à partir des conditions des 72 h précédentes |
| RAG | Assistant documentaire sur la réglementation et les profils de baignade, avec citation des sources |
| BI | KPI de conformité, fermetures, performance du modèle |

## Documentation

| # | Livrable | Fichier |
|---|---|---|
| 0 | Note de cadrage (choix du sujet) | [docs/00_note_de_cadrage.md](docs/00_note_de_cadrage.md) |
| 1 | Document de pilotage et de gestion de projet | [docs/01_pilotage_gestion_projet.md](docs/01_pilotage_gestion_projet.md) |
| 2 | Matrice des risques | [docs/02_matrice_des_risques.md](docs/02_matrice_des_risques.md) |
| 3 | Spécifications fonctionnelles et techniques | [docs/03_specifications.md](docs/03_specifications.md) |
| 4 | Modèle de données | [docs/04_modele_de_donnees.md](docs/04_modele_de_donnees.md) |
| 5 | Roadmap IA | [docs/05_roadmap_ia.md](docs/05_roadmap_ia.md) |
| 6 | Architecture de la solution | [docs/06_architecture.md](docs/06_architecture.md) |
| 7 | Rapport d'étude et d'état de l'art | [docs/07_etat_de_l_art.md](docs/07_etat_de_l_art.md) |
| 8 | Dossier technique | [docs/08_dossier_technique.md](docs/08_dossier_technique.md) |
| 9 | Rapport de tests et d'évaluation | [docs/09_rapport_tests_evaluation.md](docs/09_rapport_tests_evaluation.md) |
| 10 | Rapport final et soutenance | [docs/10_rapport_final.md](docs/10_rapport_final.md) |

> Chaque livrable fait **2 à 4 pages maximum**. Les commentaires `<!-- ... -->` donnent les consignes de rédaction et sont à supprimer une fois la section remplie. Les mentions `[À compléter]` signalent les champs à renseigner.

## Équipe

| Membre | Rôle principal | Livrables pilotés |
|---|---|---|
| Ariel | Data Engineer & architecte (Axe 1, infra) | 04 · 06 · 08 |
| Mathis | Data Scientist & BI (Axes 2 et 4) | 05 · 09 |
| Fabrice | IA générative & chef de projet (Axe 3, interface) | 01 · 02 · 03 · 10 |

Détail de la répartition : [docs/01_pilotage_gestion_projet.md](docs/01_pilotage_gestion_projet.md#4-organisation-de-léquipe).

👉 **Qui fait quoi, étape par étape : [docs/feuille_de_route_equipe.md](docs/feuille_de_route_equipe.md)**

## Démarrage rapide

```bash
git clone https://github.com/Ktar225/Projet-etude-.git && cd Projet-etude-
cp .env.example .env            # renseigner les mots de passe et DEPARTEMENTS
docker compose up -d db prefect-server mlflow
# Postgres : localhost:5432 · Prefect : http://localhost:4200 · MLflow : http://localhost:5000

python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt && pre-commit install
pytest                           # tests (sans réseau)
python -m pipelines.flows backfill   # remplit Bronze, Silver et Gold
```

### Sous Windows

Installer [Docker Desktop](https://www.docker.com/products/docker-desktop/) (moteur WSL 2), [Git for Windows](https://git-scm.com/download/win) et Python **3.12 ou 3.13** depuis [python.org](https://www.python.org/downloads/windows/) (cocher « Add python.exe to PATH » ; éviter 3.14, trop récent pour certaines dépendances). Puis, dans PowerShell :

```powershell
git clone https://github.com/Ktar225/Projet-etude-.git; cd Projet-etude-
copy .env.example .env           # puis : notepad .env (mots de passe, DEPARTEMENTS)
docker compose up -d db prefect-server mlflow

py -3.13 -m venv .venv
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned   # une seule fois, si l'activation est refusée
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
pytest
$env:PREFECT_API_URL = "http://localhost:4200/api"
python -m pipelines.flows backfill
```

Détails : [docs/08_dossier_technique.md](docs/08_dossier_technique.md).

## Structure du dépôt

```
.
├── docs/            # Livrables documentaires
├── data/            # Données locales (non versionnées)
├── pipelines/       # Ingestion, transformation, orchestration
├── ml/              # Notebooks et code du modèle
├── rag/             # Indexation et assistant documentaire
├── bi/              # Requêtes, modèle analytique, tableau de bord
├── app/             # Interface de démonstration
├── tests/
├── docker-compose.yml
└── .env.example
```
