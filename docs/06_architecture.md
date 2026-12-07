# 06 – Architecture de la solution

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | 07/12/2026 | Équipe | Template |
| 0.2 | 07/12/2026 | Ariel | Proposition (partie données construite, ML / RAG / interface à préciser par Mathis et Fabrice) |

---

## 1. Vue d'ensemble

```mermaid
flowchart TB
    subgraph Sources
        S1[(S1 Prélèvements<br/>CSV data.gouv)]
        S2[(S2 Météo-France<br/>CSV.gz data.gouv)]
        S3[(S3 Hub'Eau<br/>API JSON)]
        S4[(S4 Profils de baignade<br/>HTML / PDF)]
        S5[(S5 Corpus PDF<br/>réglementation)]
    end

    subgraph Orchestration["Orchestration – Prefect"]
        ING[Ingestion] --> BRZ[(Bronze<br/>fichiers bruts)]
        BRZ --> CLN[Nettoyage + contrôle qualité] --> SLV[(Silver)]
        SLV --> FE[Rattachement stations + variables] --> GLD[(Gold)]
    end

    S1 & S2 & S3 --> ING
    S1 -- liens des profils --> S4
    S4 --> ING

    subgraph ML["Machine Learning"]
        TRAIN[Entraînement] --> REG[(MLflow<br/>registre)]
        REG --> PRED[Prédiction quotidienne]
    end

    subgraph RAG["RAG"]
        EXT[Extraction et découpage] --> EMB[Embeddings] --> VDB[(pgvector)]
        VDB --> RET[Recherche] --> LLM[LLM + citations]
    end

    S5 --> EXT
    BRZ -- profils PDF --> EXT
    GLD -- features_prelevement --> TRAIN
    GLD -- features_site_jour --> PRED
    PRED -- fait_prediction --> GLD
    GLD --> BI[Tableau de bord BI]
    GLD --> APP[Interface Streamlit]
    LLM --> APP
    BI --> APP
```

## 2. Composants

| Composant | Rôle | Technologie | Entrées | Sorties |
|---|---|---|---|---|
| Ingestion | Téléchargement des sources, nouvelles tentatives sur erreur | Python, httpx, BeautifulSoup | CSV, API, HTML | Bronze (fichiers + métadonnées) |
| Transformation | Typage, harmonisation, jointures, variables | pandas | Bronze | Silver, Gold (Parquet + Postgres) |
| Contrôle qualité | Contrôles bloquants et alertes, rapport JSON | Python (module maison) | Silver, Gold | `data/qualite/` |
| Orchestrateur | Planification, nouvelles tentatives, journaux, interface web | Prefect 3 | – | Exécutions planifiées |
| Base de données | Stockage analytique et vectoriel | PostgreSQL 16 + pgvector | – | Schémas `raw`, `silver`, `gold`, `rag` |
| Suivi ML | Expériences et registre de modèles | MLflow | – | Modèle en production |
| Modèle ML | Entraînement et prédiction | scikit-learn, LightGBM | Gold | `gold.fait_prediction` |
| RAG | Indexation et génération | à préciser par Fabrice (LlamaIndex, `bge-m3`, Mistral pressentis) | PDF | Réponses sourcées |
| BI | Tableau de bord | Power BI (utilisateur `bi_reader`) | Vues `gold` | Rapports |
| Interface | Démonstration intégrée | Streamlit | Gold, RAG, BI | – |

## 3. Flux de données

| Flux | Source → Destination | Fréquence | Mode | Volume |
|---|---|---|---|---|
| F1 | S1 prélèvements → Bronze | Hebdomadaire en saison (+ historique 2020-2025) | Batch | ~3,5 Mo par saison et par fichier |
| F2 | S2 météo → Bronze | Quotidien | Batch (fichier départemental remplacé) | ~10 à 50 Mo compressés par département |
| F3 | S3 Hub'Eau → Bronze | Quotidien (10 derniers jours) | Batch incrémental, API paginée | ~100 stations × 1 valeur par jour |
| F4 | S4 profils → Bronze | Hebdomadaire en saison | Batch, 1 requête toutes les 2 s | 1 profil par site de la région |
| F5 | PDF → index vectoriel | À l'ajout de documents | Batch | quelques milliers de segments |
| F6 | Gold → modèle → `fait_prediction` | Quotidien | Batch | 1 ligne par site de la région et par jour |

## 4. Pipelines et orchestration

| Flow Prefect | Étapes | Planification | Dépend de | État |
|---|---|---|---|---|
| `ingest_daily` | S2 météo, S3 Hub'Eau | Tous les jours à 06:00 | – | Codé |
| `ingest_seasonal` | S1 prélèvements, puis S4 profils | Lundi 05:00 | – | Codé |
| `transform` | Bronze → Silver → Gold, contrôles qualité | Tous les jours à 07:30 | ingest_* | Codé |
| `backfill` | Historique complet puis `transform` | Manuel | – | Codé |
| `predict` | Score de risque par site | Après `transform` | modèle en production | S13 (Mathis + Ariel) |
| `train` | Réentraînement et évaluation | Fin de saison / manuel | Gold | P5 |
| `index_docs` | Extraction, découpage, embeddings | Manuel / à l'ajout | – | P5 (Fabrice + Ariel) |

Chaque tâche d'ingestion est relancée 2 fois en cas d'échec (pause de 60 s) ; chaque requête HTTP est elle-même retentée 4 fois avec attente croissante sur erreur réseau, 429 ou 5xx.

## 5. Interactions entre ML, RAG et BI

1. Le **ML** lit `gold.features_site_jour` et écrit ses prédictions dans `gold.fait_prediction`, que la **BI** exploite (alertes, performance du modèle).
2. Quand un site est en risque élevé, l'**interface** pré-remplit une question au **RAG** (« Procédure en cas de risque de contamination pour [site] ? ») ; le profil du site, récupéré par le pipeline S4, fait partie du corpus.
3. La **BI** compare prédictions et prélèvements réels (`features_prelevement`) → suivi de la dérive → décision de réentraînement (`train`).

## 6. Sécurité

| Sujet | Mesure |
|---|---|
| Secrets | `.env` non versionné (`.gitignore`), `.env.example` fourni, hook `detect-private-key` (pre-commit), secrets GitHub pour la CI si besoin |
| Accès à la base | Utilisateur applicatif pour les pipelines ; `bi_reader` en lecture seule sur `gold` ; base exposée sur le poste local uniquement |
| IA générative | Prompt système restrictif, aucune donnée personnelle (il n'y en a pas dans les sources), journalisation des requêtes |
| Scraping | Liens fournis par S1 seulement, `robots.txt` vérifié, 1 requête toutes les 2 s, User-Agent identifiable, aucune republication |
| Dépendances | Versions figées (`requirements.txt`), CI à chaque pull request |

## 7. Déploiement

```mermaid
flowchart LR
    subgraph Docker Compose
        DB[(db : postgres 16 + pgvector)]
        PF[prefect-server :4200]
        WK[worker : flows Prefect]
        MLF[mlflow :5000]
        ST[streamlit - P5]
        OL[ollama - option]
    end
    WK --> DB
    WK --> PF
    WK --> MLF
    ST --> DB
    ST --> OL
```

- **Environnement cible :** poste local de chaque membre (Docker Desktop) ; même configuration pour la démo.
- **Lancement :** `docker compose up -d` (la base crée ses schémas et l'utilisateur `bi_reader` au premier démarrage).
- **CI :** GitHub Actions, `ruff` + `pytest` à chaque pull request et à chaque push sur `main` / `dev`.

## 8. Choix d'architecture et alternatives

| Décision | Choix | Alternative écartée | Raison |
|---|---|---|---|
| Base unique analytique + vecteurs | PostgreSQL + pgvector | Qdrant séparé | Une seule brique à maintenir, SQL pour la BI, volume faible |
| Traitement par lots | Batch quotidien | Kafka, flux continu | Sources quotidiennes ou annuelles, aucun besoin de temps réel |
| Orchestrateur | Prefect 3 | Airflow, Dagster | Flows en Python pur, installation légère, interface claire (comparatif détaillé dans le 07) |
| Bronze en fichiers | Fichiers bruts + `.meta.json` | Tables `raw.*` | Garde le fichier exact de la source (encodage, compression), rejouable |
| Silver / Gold en double | Parquet + Postgres | Postgres seul | Chacun peut travailler sans base ; Postgres pour la BI et l'interface |
| Rattachement des stations | Plus proche voisin avec distance maximale | Modèle hydrologique amont / aval | Simple et explicable ; à améliorer avec le code du cours d'eau si le temps le permet |
