# 03 – Spécifications fonctionnelles et techniques

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Expression du besoin

<!-- 5-8 lignes : problème, pour qui, valeur attendue. -->
[À compléter]

## 2. Utilisateurs (personas)

| Persona | Profil | Besoin principal | Fonctionnalités utilisées |
|---|---|---|---|
| **Agent ARS** | Ingénieur sanitaire, suit ~[N] sites | Prioriser les contrôles, anticiper les épisodes | Alertes ML, tableau de bord, RAG |
| **Gestionnaire de baignade** (commune) | Élu ou responsable des plages | Décider d'une fermeture préventive | Score de risque du jour, procédure (RAG) |
| **Analyste / décideur régional** | Suivi de la politique de l'eau | Bilan de saison, sites à améliorer | Tableau de bord |
| *(option)* **Baigneur** | Grand public | Savoir si la baignade est sûre | Consultation simplifiée |

## 3. Cas d'utilisation

| ID | Acteur | Cas d'utilisation | Description |
|---|---|---|---|
| CU1 | Agent ARS | Consulter le risque du jour | Liste des sites classés par probabilité de contamination |
| CU2 | Gestionnaire | Obtenir la conduite à tenir | Question en langage naturel → réponse sourcée (RAG) |
| CU3 | Analyste | Analyser la saison | Tableau de bord filtrable (région, type d'eau, site, période) |
| CU4 | Agent ARS | Comprendre une alerte | Explication des variables qui pèsent le plus (pluie 48 h, débit…) |
| CU5 | Administrateur | Relancer les pipelines | Exécution orchestrée, journaux, contrôle qualité |

<!-- Option : insérer un diagramme de cas d'utilisation. -->

## 4. Exigences fonctionnelles

| ID | Exigence | Priorité | Critère d'acceptation |
|---|---|---|---|
| EF1 | Collecter automatiquement les prélèvements, la météo, l'hydrométrie et les documents | Must | Exécution complète sans intervention manuelle |
| EF2 | Contrôler la qualité des données (doublons, valeurs manquantes, unités, cohérence) | Must | Rapport qualité généré à chaque exécution |
| EF3 | Calculer un score de risque de non-conformité par site et par jour | Must | Probabilité entre 0 et 1 et niveau (faible / moyen / élevé) |
| EF4 | Expliquer le score (variables importantes) | Should | Affichage des 3 facteurs principaux |
| EF5 | Répondre aux questions réglementaires avec citation des sources | Must | Document et page affichés pour chaque réponse |
| EF6 | Afficher les KPI avec filtres | Must | ≥ [6] KPI, ≥ [4] filtres |
| EF7 | Interface de démonstration intégrant les 3 composantes | Should | Parcours de démo de bout en bout |
| EF8 | [À compléter] | | |

## 5. Exigences non fonctionnelles

| ID | Catégorie | Exigence | Mesure |
|---|---|---|---|
| ENF1 | Performance | Réponse du RAG en moins de [10] s | Temps mesuré sur le jeu de test |
| ENF2 | Reproductibilité | Environnement reproductible | `docker compose up` sur une machine vierge |
| ENF3 | Traçabilité | Source et date d'extraction conservées pour chaque donnée | Colonnes `source`, `ingested_at` |
| ENF4 | Sécurité | Aucun secret dans le dépôt | `.env` non versionné |
| ENF5 | Maintenabilité | Code modulaire, documenté, testé | Couverture des tests ≥ [50] % |
| ENF6 | Fiabilité | Reprise en cas d'échec d'un pipeline | Nouvelles tentatives et journalisation |

## 6. Règles métier

<!-- ⚠️ Vérifier chaque valeur dans la directive 2006/7/CE et le Code de la santé publique, puis citer l'article. -->

| ID | Règle | Source |
|---|---|---|
| RM1 | Un prélèvement est **non conforme** s'il dépasse le seuil défini pour *E. coli* ou les entérocoques intestinaux, selon le type d'eau (mer ou eau douce) | [À préciser : texte et article] |
| RM2 | Classement annuel du site (excellent / bon / suffisant / insuffisant) calculé sur les 4 dernières saisons, par percentiles | Directive 2006/7/CE, annexes I et II |
| RM3 | Au moins 4 prélèvements par saison, intervalle maximal d'1 mois | Directive 2006/7/CE, annexe IV |
| RM4 | Seuils de risque ML : faible < [0,3] ≤ moyen < [0,6] ≤ élevé | Choix projet, à calibrer |
| RM5 | Le score ML est une **aide à la décision** : il ne remplace pas un prélèvement officiel | Choix projet |

## 7. Contraintes et hypothèses

- **Contraintes :** [délai du projet, budget nul ou limité, données publiques uniquement, machines de l'équipe]
- **Hypothèses :** [la pluie et le débit expliquent une part significative des contaminations ; la station la plus proche est représentative du site]

## 8. Choix technologiques

| Besoin | Choix | Alternatives étudiées | Justification |
|---|---|---|---|
| Orchestration | [Prefect] | Airflow, Dagster | [Légèreté, Python natif, interface intégrée] |
| Stockage | [PostgreSQL + pgvector] | DuckDB, Qdrant | [Un seul moteur pour l'analytique et les vecteurs] |
| ML | [scikit-learn, LightGBM, MLflow] | XGBoost | [ ] |
| RAG | [LlamaIndex, `bge-m3`, Mistral] | LangChain, OpenAI | [Bon support du français, option locale] |
| BI | [Power BI] | Superset, Metabase | [ ] |
| Interface | [Streamlit] | Gradio, Dash | [ ] |

## 9. Critères d'acceptation globaux

- [ ] Les 8 points de démonstration du cahier des charges sont couverts.
- [ ] Les pipelines s'exécutent de bout en bout depuis un environnement vierge.
- [ ] Le modèle dépasse la règle de référence (« pluie > seuil ») sur le rappel et le F2.
- [ ] Chaque réponse du RAG affiche ses sources.
- [ ] Chaque KPI a un objectif métier et une formule de calcul.
