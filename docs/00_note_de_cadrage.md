# Note de cadrage – Choix du sujet

> **Projet d'étude M2 BDAI 2026-2027 – Sup de Vinci**
> Tutrice : Zineb LAMRI
> Document transitoire – à valider par l'équipe et la tutrice

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | 07/12/2026 | [Équipe] | Brouillon à valider |

**Équipe :** Ariel (Data Engineering) · Mathis (ML & BI) · Fabrice (RAG & gestion de projet)
**Nom de travail du projet :** *[à définir – ex. « BaignadeSûre »]*

---

## 1. Domaine et sujet retenus

**Domaine :** Environnement – Qualité de l'eau

**Sujet :** *Prévision de la qualité sanitaire des eaux de baignade et aide à la décision de fermeture préventive.*

**Problématique métier :**
Après de fortes pluies, certains sites de baignade (en mer comme en eau douce) sont contaminés par des bactéries d'origine fécale (*E. coli*, entérocoques intestinaux). Cela vient des débordements de réseaux d'assainissement, du ruissellement agricole et des crues. Or le contrôle sanitaire officiel repose sur des prélèvements **espacés de 2 à 4 semaines**, et les résultats arrivent **24 à 72 h après le prélèvement**. Entre deux contrôles, les gestionnaires de baignade (communes) et les ARS décident donc de fermer « à l'aveugle ».

> **Question centrale :** *À partir de la pluie, du débit des cours d'eau et de l'historique d'un site, peut-on estimer chaque jour la probabilité qu'une baignade soit contaminée, et outiller la décision de fermeture préventive ?*

---

## 2. Pourquoi ce sujet ? (sujets écartés)

| Sujet envisagé | Décision | Raison |
|---|---|---|
| **Qualité des eaux de baignade** | ✅ Retenu | Original (peu traité), données publiques, ML simple à cadrer, démonstration parlante (« faut-il fermer la plage aujourd'hui ? »), aucune donnée personnelle |
| Feux de forêt | ❌ Écarté | Sujet plus courant, indice de danger météo non disponible en open data historique, modèle commune × jour plus lourd |
| Qualité de l'air | ❌ Écarté | Sujet très classique, déjà couvert par Prev'Air |
| Sécheresse / restrictions d'eau | ❌ Écarté | Pertinent mais moins différenciant pour la démonstration |

---

## 3. Sources de données envisagées

| # | Source | Catégorie | Format | Usage | Statut |
|---|---|---|---|---|---|
| S1 | Ministère de la Santé – *Données de rapportage de la saison balnéaire* (data.gouv.fr) | Structurée | CSV 2020-2025 (+ XLSX 2013-2019) | Résultats de prélèvements = **variable cible** ; caractéristiques des sites | ✅ **Vérifié le 07/12/2026** (voir §3 bis) |
| S2 | Météo-France – données climatologiques quotidiennes / horaires (meteo.data.gouv.fr) | Structurée | CSV | Pluie cumulée 24/48/72 h, température, ensoleillement | ✅ Ouvert |
| S3 | Hub'Eau – API Hydrométrie | Semi-structurée | API REST / JSON | Débit et hauteur des cours d'eau en amont des sites | ✅ Ouvert |
| S4 | baignades.sante.gouv.fr | Web | Pages HTML (scraping) | Fiches des sites, historique et **repli** si S1 est incomplet | ✅ Accessible |
| S5 | Corpus réglementaire et documentaire | Non structurée | PDF | Corpus du **RAG** : directive 2006/7/CE, Code de la santé publique, bilans ARS, profils de baignade | ✅ À collecter |
| S6 | *(optionnel)* Hub'Eau Qualité des cours d'eau, Corine Land Cover, stations d'épuration (portail assainissement) | Semi-structurée / géo | JSON / SHP | Variables explicatives complémentaires | À étudier |

**Les 4 catégories exigées sont couvertes** (minimum demandé : 3) : structurée, semi-structurée, non structurée et web.

### 3 bis. Vérification de la source S1 (action A1 – faite le 07/12/2026)

Fichier analysé : `saison-balneaire-2025-resultats-danalyses.csv` (data.gouv.fr, 3,5 Mo, encodage Latin-1, séparateur `;`).

**Conclusion : ✅ les données sont par prélèvement et exploitables pour le ML.**

| Élément | Résultat |
|---|---|
| Colonnes | Saison · Région · Département · **Code unique du site** · **Date du prélèvement** · **Résultat entérocoques intestinaux** · **Résultat *E. coli*** · Statut du résultat (EI / EC) · Statut du prélèvement · Remarques |
| Volume 2025 | **33 907 prélèvements**, **3 378 sites** |
| Prélèvements par site | médiane 8 (10 % des sites : ≤ 5 ; 10 % : ≥ 19) |
| Qualité | Aucune valeur vide ; 49 « prélèvements manquants » signalés ; ~50 % des valeurs *E. coli* à la **limite de détection** (à traiter, règle T1) |
| Statuts utiles | Pré-saison (3 077), pollution à court terme (63), recontrôle (57), remplacement (56) |
| Fichiers liés | *Liste des sites* : nom, commune (code INSEE), **type d'eau** (côtière 2 038, lac 852, rivière 453, transition 54) et **coordonnées GPS** (100 % renseignées) ; *Caractéristiques* : classement et **lien vers le profil de baignade** (utile pour le scraping et le RAG) |
| Historique | Même structure de 2020 à 2025 (≈ 33 000 prélèvements / an). Le fichier 2020 n'a pas les colonnes « statut du résultat », à harmoniser. 2013-2019 en Excel. |

**Estimation de la variable cible (2025, seuils provisoires à confirmer) :** en prenant comme seuils par prélèvement *E. coli* > 1 000 / entérocoques > 370 UFC/100 mL en eau côtière et de transition, et *E. coli* > 1 800 / entérocoques > 660 en eau douce :
- **661 prélèvements non conformes, soit ≈ 2 %** → classes très déséquilibrées (risque R2 confirmé) ;
- **rivières ≈ 3,7 %**, eau côtière ≈ 2,0 %, lacs ≈ 0,9 % ;
- 494 sites touchés au moins une fois sur 3 329.

Sur 2020-2025, on peut attendre **~200 000 prélèvements et ~4 000 cas positifs**, ce qui suffit pour entraîner et évaluer un modèle.

> ⚠️ Les seuils ci-dessus sont ceux couramment utilisés par les ARS pour qualifier un prélèvement de « mauvaise qualité ». Ils restent **à vérifier dans les textes officiels** avant d'être figés dans la règle métier RM1 (livrable 03).

---

## 4. Les 4 composantes de la solution

### 4.1 Data Engineering
- Pipelines d'ingestion reproductibles et orchestrés (S1 à S5).
- Stockage en trois couches : **Bronze** (données brutes) → **Silver** (nettoyées, harmonisées) → **Gold** (prêtes pour le ML et la BI).
- Jointure spatio-temporelle : chaque site est rattaché à sa station météo et à sa station hydrométrique la plus proche ou en amont.

### 4.2 Machine Learning
- **Tâche :** classification binaire, *« le prélèvement du jour J est-il non conforme ? »*. On ne fait pas de prévision J+1 stricte, car les prélèvements sont trop espacés. On fait une **estimation du jour même (nowcasting) à partir des conditions des 72 dernières heures**, l'approche utilisée par les modèles de prévision de baignade aux États-Unis (Virtual Beach de l'EPA, programme de Chicago).
- **Variables :** pluie cumulée 24/48/72 h, débit et variation de débit, température, type d'eau (mer ou eau douce), historique du site (taux de non-conformité passé), saison, etc.
- **Algorithmes à comparer :** règle simple de référence (pluie > seuil) → régression logistique → Random Forest / LightGBM.
- **Métriques :** rappel (*recall*) et F2 en priorité (rater une contamination coûte plus cher qu'une fermeture inutile), AUC-PR, validation **temporelle**.

### 4.3 RAG
- **Corpus :** directive 2006/7/CE, articles du Code de la santé publique, instructions ministérielles, bilans annuels des ARS, profils de vulnérabilité des sites.
- **Exemples de questions :** *« Quelle est la procédure si un prélèvement dépasse le seuil ? »*, *« Quelles sont les sources de pollution identifiées pour la plage X ? »*
- Les réponses citent leurs sources (document + page). La qualité est évaluée avec RAGAS sur un jeu de questions de référence.

### 4.4 Business Intelligence
- **KPI pressentis :** taux de conformité des prélèvements, classement des sites (excellent → insuffisant), nombre de jours de fermeture, part des contaminations détectées par le modèle (rappel), taux de fausses alertes, délai d'anticipation.
- Filtres : région, département, type d'eau, saison, site.

### 4.5 Comment les composantes s'enchaînent
> **Pluie + débit** → le **modèle** signale un risque élevé sur le site X → le **RAG** fournit la procédure de fermeture et le profil de vulnérabilité du site → le **tableau de bord** suit les alertes, les fermetures et la performance du modèle par rapport aux prélèvements réels.

---

## 5. Périmètre

- **Données d'entraînement :** France entière, saisons 2020-2025 (environ 34 000 prélèvements par an au niveau national).
- **Démonstration :** zoom sur **une région** *[à choisir : Bretagne, Nouvelle-Aquitaine, Occitanie…]*, avec un mélange de sites en mer et en eau douce.
- **Hors périmètre :** prélèvements en temps réel, analyses biologiques autres que *E. coli* et entérocoques, application mobile.

---

## 6. Stack technique pressentie (à confirmer dans les spécifications)

| Brique | Choix envisagé | Alternative |
|---|---|---|
| Langage | Python 3.11+ | – |
| Orchestration | Prefect | Airflow, Dagster |
| Stockage | PostgreSQL (+ pgvector) | DuckDB + Parquet |
| Transformation | pandas / SQL (dbt en option) | Polars |
| ML | scikit-learn, LightGBM, MLflow | XGBoost |
| RAG | LlamaIndex ou LangChain, embeddings `bge-m3`, Mistral (API ou Ollama) | Qdrant, Chroma |
| Évaluation RAG | RAGAS | Évaluation manuelle |
| BI | Power BI | Superset, Metabase |
| Interface de démo | Streamlit | – |
| Infra | Docker Compose, GitHub, GitHub Projects | – |

---

## 7. Points de vigilance et actions immédiates

| # | Action | Responsable | Échéance |
|---|---|---|---|
| A1 | ~~Vérifier le CSV « résultats d'analyses 2025 »~~ → ✅ **fait le 07/12/2026**, données par prélèvement confirmées (§3 bis) | – | ✅ |
| A2 | Scraping de baignades.sante.gouv.fr : sert à **enrichir** les données (profils de baignade). 🟡 **En cours (07/12/2026)** : aucune licence ouverte ni condition propre au site trouvée (les CGU de sante.fr, site voisin, interdisent l'extraction systématique d'une partie substantielle). Périmètre retenu par prudence : seulement les liens « profil » fournis par S1 (données ouvertes), région de démo, `robots.txt` respecté, 1 requête / 2 s, pas de republication. Reste à faire : lire le `robots.txt` et les mentions légales du site, tester 3 fiches | Ariel | S2 |
| A2 bis | Confirmer les seuils de non-conformité par prélèvement dans les textes officiels (règle RM1) | Mathis | [Date] |
| A3 | Créer les comptes nécessaires (Météo-France API, clé LLM) et les stocker dans un `.env` non versionné | Ariel | [Date] |
| A4 | Choisir la région de démonstration | Équipe | [Date] |
| A5 | Valider le sujet avec la tutrice | Équipe | [Date] |

**Risques principaux :** données de prélèvement incomplètes · très peu de cas non conformes (classes déséquilibrées) · prélèvements espacés · rattachement site ↔ station approximatif · hallucinations du LLM. Le détail est dans la matrice des risques.

---

## 8. Prochaines étapes

1. Validation du sujet par la tutrice.
2. Initialisation du dépôt GitHub et du tableau de suivi (backlog).
3. Phase 1 (cadrage) et phase 2 (état de l'art) : remplissage des livrables 01, 02, 03 et 07.
4. Premier prototype d'ingestion des sources S1 à S3.
