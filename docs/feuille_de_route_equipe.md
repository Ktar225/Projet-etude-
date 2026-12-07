# Feuille de route de l'équipe – Qui fait quoi, étape par étape

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> Équipe : **Ariel** (Data Engineering) · **Mathis** (ML & BI) · **Fabrice** (RAG & gestion de projet)
> Document de travail interne – à tenir à jour par Fabrice (chef de projet)

| Version | Date | Rédacteur | Statut |
|---|---|---|---|
| 1.0 | 07/12/2026 | Équipe | En vigueur |

---

## Comment lire ce document

- Le projet suit **7 phases** (celles du cahier des charges), découpées en **semaines S1 à S19**. Les semaines sont indicatives : Fabrice les cale sur les vraies dates de rendu.
- Pour chaque phase, chacun a **sa liste de tâches à cocher**, ce qu'il **produit**, et le **critère de « terminé »**.
- Les encadrés 🔗 **Synchronisation** signalent les moments où deux personnes doivent se mettre d'accord avant de continuer.
- Les cases `[ ]` peuvent être cochées directement dans GitHub (`[x]`).

### Vue d'ensemble

| Phase | Semaines | Ariel | Mathis | Fabrice |
|---|---|---|---|---|
| P1 – Cadrage | S1-S2 | Socle technique du dépôt, comptes API | Seuils sanitaires, première exploration | Tableau de suivi, pilotage, risques, validation tutrice |
| P2 – État de l'art | S3-S4 | Comparatif des outils data | Bibliographie ML | Benchmark du marché, RAG, assemblage du 07 |
| P3 – Conception | S5-S6 | Modèle de données, architecture | Cible, KPI, roadmap IA | Spécifications, maquettes |
| P4 – Data Engineering | S7-S10 | **Tous les pipelines** | Analyse exploratoire, variables, vues BI | Corpus et premier prototype RAG |
| P5 – IA et BI | S11-S15 | Prédiction quotidienne, intégration | **Modèle ML + tableau de bord** | **RAG complet + interface** |
| P6 – Tests | S16-S17 | Tests des données | Évaluation du modèle et des KPI | Évaluation du RAG, tests fonctionnels |
| P7 – Restitution | S18-S19 | Dossier technique, démo partie data | Démo ML et BI | Rapport final, soutenance |

### Ce que tout le monde fait, chaque semaine

- [ ] Point d'équipe hebdomadaire (30 min) : fait / à faire / blocages.
- [ ] Mettre à jour ses tickets sur le tableau GitHub Projects.
- [ ] Travailler sur une branche `feature/<ticket>-<description>`, jamais directement sur `main`.
- [ ] Relire les pull requests de son binôme sous 48 h (Ariel ↔ Mathis, Mathis ↔ Fabrice, Fabrice ↔ Ariel).
- [ ] Renseigner son nom dans l'en-tête « Rédacteur(s) » des livrables qu'on modifie.
- [ ] Fin de sprint (toutes les 2 semaines) : revue + rétrospective de 45 min, mise à jour de la matrice des risques.

---

## Phase 1 – Cadrage (S1-S2)

### Ariel
1. [ ] Cloner le dépôt, créer la branche `dev` et protéger `main` (pull request obligatoire, 1 relecture).
2. [ ] Créer l'arborescence cible : `pipelines/`, `ml/`, `rag/`, `bi/`, `app/`, `tests/` (avec un `README.md` court dans chaque dossier).
3. [ ] Écrire un premier `docker-compose.yml` avec **PostgreSQL + pgvector** et vérifier la connexion.
4. [ ] Mettre en place l'environnement Python (`requirements.txt` ou `uv`), `ruff` + `pre-commit`.
5. [ ] **Action A3** : créer les comptes (portail API Météo-France, clé LLM si API distante) et compléter `.env.example` – **sans jamais committer `.env`**.
6. [ ] **Action A2** : lire les conditions d'utilisation et le `robots.txt` de baignades.sante.gouv.fr ; tester l'accès à 3 fiches de site.
7. [ ] Vérifier que l'API Hub'Eau Hydrométrie répond (référentiel des stations + débits quotidiens).

**Produit :** dépôt structuré, base qui démarre avec `docker compose up -d`, comptes créés.
**Terminé quand :** Mathis et Fabrice peuvent cloner et lancer la base en moins de 10 minutes.

### Mathis
1. [ ] **Action A2 bis** : trouver dans les textes officiels (Code de la santé publique, arrêtés d'application de la directive 2006/7/CE, instructions ministérielles) les **seuils de non-conformité par prélèvement** pour *E. coli* et entérocoques, en eau douce et en eau de mer. Noter la référence exacte (texte + article).
2. [ ] Mettre à jour la règle métier **RM1** du livrable 03 avec ces seuils (en accord avec Fabrice).
3. [ ] Télécharger à la main le CSV « résultats d'analyses 2025 » et la « liste des sites », faire une **première exploration** dans un notebook `ml/notebooks/00_decouverte.ipynb` : volumes, distributions, part de non-conformes par type d'eau.
4. [ ] Lister les questions ouvertes sur les données (codage des limites de détection, prélèvements de pré-saison, etc.).

**Produit :** seuils sourcés, notebook de découverte.
**Terminé quand :** la cible du modèle peut être calculée sans ambiguïté.

### Fabrice
1. [ ] Créer le tableau **GitHub Projects** (colonnes : Backlog / À faire / En cours / En relecture / Terminé) et y saisir les **epics E1 à E7** du livrable 01, puis les découper en tickets.
2. [ ] Fixer les **vraies dates** des jalons J1 à J7 et du calendrier de sprints, puis mettre à jour le Gantt du livrable 01.
3. [ ] Remplir le **livrable 01** (contexte, objectifs, périmètre, parties prenantes, méthode).
4. [ ] Remplir le **livrable 02** : revoir les probabilités et impacts des risques avec l'équipe, attribuer un responsable à chacun.
5. [ ] **Action A4** : organiser le choix de la **région de démonstration** (critères : mélange mer / eau douce, nombre de sites, couverture des stations météo et hydro).
6. [ ] **Action A5** : présenter la note de cadrage à la tutrice et consigner ses retours.

**Produit :** livrables 01 et 02 en v1, backlog complet, sujet validé.
**Terminé quand :** chaque membre a ses tickets des 2 sprints suivants. C'est le **jalon J1**.

> 🔗 **Synchronisation fin S2 (équipe)** : validation de la région de démo, des seuils (Mathis) et du planning (Fabrice).

---

## Phase 2 – Recherche et état de l'art (S3-S4)

Le livrable **07** est rédigé à trois. **Fabrice pilote et assemble.**

### Ariel – partie « outils data » du 07
1. [ ] Comparer les orchestrateurs **Airflow / Prefect / Dagster** (installation, courbe d'apprentissage, interface, adapté ou non à un petit projet).
2. [ ] Comparer les options de stockage **PostgreSQL / DuckDB** et de base vectorielle **pgvector / Qdrant / Chroma**.
3. [ ] Rédiger le tableau « Comparatif des outils » (§4.3 du 07) avec le choix argumenté.

### Mathis – partie « approches ML » du 07
1. [ ] Rechercher **5 références minimum** sur la prédiction de la qualité des eaux de baignade (modèles statistiques type Virtual Beach de l'EPA, programmes de prévision de plages, articles scientifiques sur pluie / débit / *E. coli*).
2. [ ] Remplir le tableau §4.1 (règles seuils, régression logistique, gradient boosting, modèles hydrologiques, mesures rapides).
3. [ ] Rédiger la synthèse bibliographique (§5) : quelles variables expliquent le mieux les contaminations, quelles performances sont obtenues.

### Fabrice – marché, RAG et assemblage
1. [ ] Décrire le secteur et ses chiffres clés (§1) et le processus actuel des ARS et des communes (§2).
2. [ ] Remplir le **benchmark des solutions existantes** (§3) : portail officiel, gestion active des communes, Virtual Beach, Swim Guide, Surfrider, solutions commerciales.
3. [ ] Rédiger la partie **approches RAG** (§4.2) : RAG naïf, recherche hybride, reclassement, fine-tuning.
4. [ ] Rédiger le **positionnement et la valeur ajoutée** (§6) et assembler le livrable final (3-4 pages).

**Terminé quand :** le livrable 07 est complet, relu par les trois, avec toutes ses sources citées. C'est le **jalon J2**.

---

## Phase 3 – Conception (S5-S6)

### Ariel
1. [ ] Compléter le **livrable 04** : inventaire des sources, dictionnaire de données (déjà partiellement rempli), règles de transformation T1-T6, contrôles qualité.
2. [ ] Définir la **méthode de rattachement site ↔ stations** : station météo la plus proche (distance maximale à fixer, ex. 20 km) ; station hydrométrique la plus proche sur le même cours d'eau pour les rivières et lacs.
3. [ ] Compléter le **livrable 06** : schéma d'architecture, composants, flux F1-F6, planification des pipelines, sécurité, déploiement.

### Mathis
1. [ ] Formaliser la **cible ML** : définition exacte de `non_conforme`, prélèvements exclus (manquants, pré-saison ou non – à décider), découpage temporel (entraînement 2020-2023 / validation 2024 / test 2025).
2. [ ] Lister les **variables candidates** : pluie cumulée 24/48/72 h, débit et variation de débit, température, type d'eau, mois, historique du site (taux de non-conformité passé, classement), etc.
3. [ ] Définir les **KPI** avec, pour chacun, l'objectif métier, la formule et la source (au moins 6). Exemples : taux de conformité, nombre de sites « insuffisants », jours de fermeture, rappel du modèle, taux de fausses alertes.
4. [ ] Compléter le **livrable 05** (Roadmap IA).

### Fabrice
1. [ ] Compléter le **livrable 03** : personas, cas d'utilisation CU1-CU5, exigences fonctionnelles et non fonctionnelles, règles métier (avec Mathis), choix technologiques (avec Ariel), critères d'acceptation.
2. [ ] Concevoir le RAG : liste des types de documents, stratégie de découpage, modèle d'embedding, LLM (API ou local), format des citations.
3. [ ] Dessiner les **maquettes de l'interface Streamlit** (papier ou Figma) : carte des risques du jour, fiche d'un site, assistant, accès au tableau de bord.

> 🔗 **Synchronisation fin S5 – Ariel + Mathis : contrat de la couche Gold.** Ils figent ensemble les tables et colonnes de `gold.features_prelevement` (une ligne par prélèvement avec ses variables) et `gold.features_site_jour` (une ligne par site et par jour, pour la prédiction quotidienne). **Toute modification ultérieure passe par les deux.**
>
> 🔗 **Synchronisation fin S6 – Mathis + Fabrice : contrat des prédictions.** Ils figent le format de `gold.fait_prediction` : `site_id`, `date`, `probabilite`, `niveau_risque`, `top_facteurs`, `version_modele`.

**Terminé quand :** les livrables 03, 04, 05 et 06 sont en v1 et les deux contrats sont écrits dans le 04. C'est le **jalon J3**.

---

## Phase 4 – Réalisation de la chaîne Data Engineering (S7-S10)

### Ariel – construit tous les pipelines

**Ingestion (couche Bronze)** – un module par source dans `pipelines/ingestion/` :
1. [ ] `sante.py` : télécharger les CSV de prélèvements, de liste des sites et de caractéristiques 2020-2025 depuis l'API data.gouv (encodage Latin-1, séparateur `;`). Gérer le fichier 2020, qui n'a pas les colonnes « statut du résultat ».
2. [ ] `meteo.py` : récupérer les données quotidiennes de Météo-France (pluie, températures) pour les départements concernés et la période 2020-2025, plus le référentiel des stations (coordonnées).
3. [ ] `hubeau.py` : interroger l'API Hub'Eau Hydrométrie (référentiel des stations + débits moyens quotidiens), avec gestion de la pagination et des limites.
4. [ ] `scraping.py` : récupérer les fiches et profils des sites via les liens du fichier « caractéristiques », avec une pause entre les requêtes. Enregistrer les PDF ou pages dans un dossier que Fabrice utilisera.
5. [ ] Chaque ligne Bronze garde sa **source** et sa **date d'ingestion** (`source`, `ingested_at`).

**Nettoyage et harmonisation (couche Silver)** – `pipelines/transform/` :
6. [ ] Typage : dates `JJ/MM/AAAA` → DATE, virgules décimales → points, codes département sur 3 caractères.
7. [ ] Harmonisation des identifiants de sites entre années (colonne « précédent code » de la liste des sites).
8. [ ] Dédoublonnage, exclusion des « valeurs manquantes », marquage des « limites de détection ».

**Données prêtes à l'emploi (couche Gold)** :
9. [ ] Rattachement de chaque site à sa station météo et à sa station hydrométrique (méthode définie en P3).
10. [ ] Création des tables du **contrat Gold**, avec les jointures site ↔ météo ↔ hydro. Mathis y ajoute ses variables calculées.

**Qualité, orchestration, tests** :
11. [ ] Contrôles qualité automatiques (`pipelines/quality/`, avec pandera ou Great Expectations) et rapport généré à chaque exécution.
12. [ ] Flows **Prefect** : `ingest_daily`, `ingest_seasonal`, `transform`, avec planification, nouvelles tentatives et journaux.
13. [ ] Tests `pytest` des fonctions de transformation et **CI GitHub Actions** (lint + tests à chaque pull request).
14. [ ] Ajouter les services Prefect et MLflow au `docker-compose.yml`.

**Terminé quand :** sur une machine vierge, `docker compose up` puis le lancement des flows remplit les trois couches sans intervention. C'est le **jalon J4**.

### Mathis – prépare le ML et la BI en parallèle
1. [ ] Notebook `ml/notebooks/01_eda.ipynb` : analyse exploratoire complète 2020-2025 (d'abord sur les CSV téléchargés à la main, puis sur Silver quand il est prêt) : saisonnalité, différences par type d'eau et par région, sites à répétition, lien visuel entre pluie et non-conformité.
2. [ ] Choisir le **codage des limites de détection** (valeur du seuil, ou moitié du seuil) et le justifier.
3. [ ] Coder `ml/features.py` : cumuls de pluie 24/48/72 h, variation de débit, historique du site **calculé uniquement avec les données passées** (sinon le modèle « triche »).
4. [ ] Implémenter la **règle de référence** (« pluie 48 h > X mm » → non conforme) et mesurer ses scores : c'est la barre à battre.
5. [ ] Écrire les **vues SQL du schéma en étoile** pour la BI (`bi/`) : `fait_prelevement`, `dim_site`, `dim_date`, `dim_geographie`.

**Terminé quand :** la référence est mesurée et la table de variables se reconstruit automatiquement depuis Gold.

### Fabrice – construit le corpus et un premier RAG
1. [ ] Constituer le **corpus** (`rag/corpus/` ou script de téléchargement) :
   - directive 2006/7/CE (EUR-Lex) ;
   - articles du Code de la santé publique sur les eaux de baignade (Légifrance) et arrêtés d'application ;
   - bilans nationaux de la qualité des eaux de baignade (ministère de la Santé) ;
   - bilans des ARS de la région de démo ;
   - profils de baignade des sites de la région de démo (récupérés par le scraping d'Ariel).
2. [ ] Créer la table des métadonnées des documents (titre, source, URL, date, type).
3. [ ] Coder `rag/index.py` : extraction du texte (PyMuPDF), découpage en segments avec numéro de page, embeddings (`bge-m3`), stockage dans pgvector.
4. [ ] Coder un premier `rag/query.py` : recherche des passages proches puis génération de la réponse avec citations.
5. [ ] Rédiger un **jeu de 40 questions de référence** avec la réponse attendue et le document source (réglementation, seuils, procédures, profils de sites, plus quelques questions hors sujet).
6. [ ] Animer les sprints, tenir le tableau de suivi, mettre à jour le suivi d'avancement du livrable 01.

**Terminé quand :** le RAG répond à 10 questions de test en citant le bon document.

---

## Phase 5 – Développement des composants IA et BI (S11-S15)

### Mathis – modèle ML puis tableau de bord

**Modèle (S11-S13)** :
1. [ ] Entraîner et comparer : **régression logistique**, **Random Forest**, **LightGBM**, avec découpage temporel (entraînement 2020-2023, validation 2024, test 2025 – **jamais de découpage aléatoire**).
2. [ ] Gérer le déséquilibre (~2 % de positifs) : pondération des classes ou sur-échantillonnage, puis **ajustement du seuil de décision** pour maximiser le F2 (priorité au rappel).
3. [ ] Suivre toutes les expériences dans **MLflow** (paramètres, métriques, modèle) et enregistrer le modèle retenu dans le registre.
4. [ ] **Interprétation** avec SHAP : importance globale des variables et explication de prédictions individuelles (les 3 facteurs principaux).
5. [ ] Coder `ml/predict.py` : charger le modèle et produire une prédiction par site et par jour dans `gold.fait_prediction` (format du contrat).

> 🔗 **Synchronisation S13 – Mathis + Ariel** : brancher `predict.py` dans le flow Prefect quotidien `predict`.

**Tableau de bord (S13-S15)** :
6. [ ] Connecter **Power BI** (ou Superset) aux vues Gold, avec un utilisateur en **lecture seule** créé par Ariel.
7. [ ] Construire les pages :
   - **Vue d'ensemble** : taux de conformité, classement des sites, évolution par saison ;
   - **Sites** : carte, historique d'un site, sites à problème ;
   - **Performance du modèle** : rappel, fausses alertes, prédictions comparées aux prélèvements réels.
8. [ ] Ajouter les **filtres** (région, département, type d'eau, saison, site) et calculer les KPI selon les formules définies en P3.
9. [ ] Rédiger 3 à 5 **recommandations métier** tirées des KPI et du modèle.

**Terminé quand :** le modèle bat la règle de référence sur le jeu de test 2025, et le tableau de bord affiche au moins 6 KPI filtrables.

### Fabrice – RAG complet puis interface intégrée

**RAG (S11-S13)** :
1. [ ] Écrire le **prompt système** : répondre uniquement à partir des passages fournis, citer document + page, répondre « je ne sais pas » si l'information est absente.
2. [ ] Ajouter la **recherche hybride** (mots-clés BM25 + vecteurs) et un **reclassement** des passages, utiles pour les numéros d'articles et les seuils.
3. [ ] Évaluer avec **RAGAS** sur le jeu de 40 questions (v1 naïve, puis v2 améliorée) et garder la meilleure configuration.

**Interface Streamlit (S13-S15)** – `app/` :
4. [ ] Page **« Risque du jour »** : carte et liste des sites de la région de démo, triés par probabilité (lit `gold.fait_prediction`).
5. [ ] Page **« Fiche site »** : historique, niveau de risque, 3 facteurs principaux, et un bouton **« Que faire ? »** qui pose automatiquement la question au RAG avec le contexte du site.
6. [ ] Page **« Assistant »** : questions libres, réponses avec sources cliquables.
7. [ ] Lien ou intégration du **tableau de bord** de Mathis.
8. [ ] Avertissement permanent : « outil d'aide à la décision, ne remplace pas le contrôle sanitaire officiel ».

**Terminé quand :** le parcours complet « pluie → alerte → procédure → suivi KPI » fonctionne dans l'interface. C'est le **jalon J5 (MVP intégré)**.

### Ariel – intégration et industrialisation
1. [ ] Flow **`predict`** quotidien (avec Mathis) et flow **`index_docs`** pour indexer de nouveaux documents (avec Fabrice).
2. [ ] Flow **`train`** (réentraînement manuel ou en fin de saison).
3. [ ] Utilisateurs de base de données distincts (lecture seule pour la BI et l'interface).
4. [ ] Ajouter le service Streamlit (et Ollama si LLM local) au `docker-compose.yml`, et vérifier que **toute la solution démarre avec une seule commande**.
5. [ ] Corriger les problèmes de données remontés par Mathis et Fabrice.

---

## Phase 6 – Tests, validation et amélioration (S16-S17)

Le livrable **09** est rédigé à trois. **Mathis pilote et assemble.**

### Ariel
1. [ ] Remplir la section **« Validation des flux de données »** du 09 : nombre de lignes par rapport aux sources, doublons, valeurs manquantes, sites rattachés, reproductibilité (deux exécutions = même résultat).
2. [ ] Test d'installation **sur une machine vierge** (celle de Fabrice ou de Mathis) en suivant uniquement le README.
3. [ ] Mesurer la couverture des tests et compléter les tests manquants.

### Mathis
1. [ ] Remplir la section **« Évaluation du modèle »** : tableau comparatif, matrice de confusion, courbe précision-rappel, choix du seuil, importance des variables, analyse des erreurs, performance par type d'eau et par région.
2. [ ] Remplir la section **« Cohérence des KPI »** : recalculer chaque KPI en SQL ou en notebook et le comparer au tableau de bord et au **bilan national officiel**.
3. [ ] Assembler le livrable 09, rédiger les **limites et pistes d'amélioration**.

### Fabrice
1. [ ] Remplir la section **« Évaluation du RAG »** : scores RAGAS v1 / v2, exemples commentés (bonnes réponses, erreurs, refus de répondre).
2. [ ] Dérouler les **tests fonctionnels** TF1-TF4 sur l'interface et consigner les résultats.
3. [ ] Faire la **dernière revue de la matrice des risques** et prioriser les corrections du dernier sprint.

**Terminé quand :** le livrable 09 est complet et tous les bugs bloquants sont corrigés. C'est le **jalon J6**.

---

## Phase 7 – Finalisation et restitution (S18-S19)

### Ariel
1. [ ] Finaliser le **livrable 08** (dossier technique) : organisation du dépôt, installation, variables d'environnement, commandes, pipelines, conventions.
2. [ ] Relire et mettre à jour les livrables **04** et **06** avec ce qui a été **réellement** construit.
3. [ ] Préparer les **parties 1 à 4 de la démo** : sources, collecte, stockage Bronze/Silver/Gold, interface Prefect avec un flow lancé en direct.

### Mathis
1. [ ] Mettre à jour le **livrable 05** (roadmap IA) avec les résultats et les perspectives.
2. [ ] Préparer les **parties 5 et 7 de la démo** : prédiction du jour avec explication, tableau de bord et analyse des KPI.
3. [ ] Fournir à Fabrice les chiffres clés pour le rapport final (scores du modèle, KPI marquants, recommandations).

### Fabrice
1. [ ] Rédiger le **livrable 10** (rapport final) à partir des contributions de chacun.
2. [ ] Mettre à jour les livrables **01** (bilan, suivi réel), **02** (statut final des risques) et **03** si besoin.
3. [ ] Préparer le **support de soutenance** et le **scénario de démo** (parties 6 et 8 : RAG et parcours intégré), avec le minutage.
4. [ ] Enregistrer une **vidéo de la démo complète** en secours.
5. [ ] Organiser **2 répétitions** de la soutenance avec chronomètre.

**Terminé quand :** les 10 livrables sont dans le dépôt en version finale, la démo tourne sans accroc, la répétition tient dans le temps imparti. C'est le **jalon J7**.

---

## Récapitulatif des points de synchronisation

| Quand | Qui | Sujet | Résultat attendu |
|---|---|---|---|
| Fin S2 | Équipe + tutrice | Validation du cadrage | Sujet, région de démo, seuils, planning validés |
| Fin S5 | Ariel + Mathis | Contrat de la couche Gold | Tables et colonnes figées dans le 04 |
| Fin S6 | Mathis + Fabrice | Contrat des prédictions | Format de `fait_prediction` figé |
| S8 | Ariel + Fabrice | Corpus PDF | Scraping des profils livré à Fabrice |
| S13 | Ariel + Mathis | Prédiction quotidienne | `predict.py` branché dans Prefect |
| S15 | Équipe | MVP intégré | Parcours complet démontrable |
| S17 | Équipe | Gel des fonctionnalités | Plus de nouvelles fonctionnalités, seulement des corrections |
| S19 | Équipe | Répétition générale | Soutenance prête |

## Récapitulatif des livrables

| # | Livrable | Pilote | Contributeurs | Version 1 | Version finale |
|---|---|---|---|---|---|
| 01 | Pilotage et gestion de projet | Fabrice | – | S2 | S19 |
| 02 | Matrice des risques | Fabrice | Tous | S2 | S19 |
| 03 | Spécifications | Fabrice | Mathis (règles métier), Ariel (techno) | S6 | S18 |
| 04 | Modèle de données | Ariel | Mathis (Gold) | S6 | S18 |
| 05 | Roadmap IA | Mathis | Fabrice (RAG) | S6 | S18 |
| 06 | Architecture | Ariel | Tous | S6 | S18 |
| 07 | État de l'art | Fabrice | Ariel (outils), Mathis (ML) | S4 | S18 |
| 08 | Dossier technique | Ariel | Tous (leur partie du code) | S10 | S19 |
| 09 | Tests et évaluation | Mathis | Ariel (données), Fabrice (RAG, fonctionnels) | S17 | S18 |
| 10 | Rapport final et soutenance | Fabrice | Tous | S18 | S19 |
