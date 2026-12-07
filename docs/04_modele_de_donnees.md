# 04 – Modèle de données

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | 07/12/2026 | Équipe | Template |
| 0.2 | 07/12/2026 | Ariel | Proposition, contrat Gold à valider avec Mathis (fin S5) |

---

## 1. Inventaire des sources

| ID | Source | Fournisseur | Catégorie | Format / accès | Fréquence | Volume estimé | Licence | Justification métier |
|---|---|---|---|---|---|---|---|---|
| S1 | Données de rapportage de la saison balnéaire | Ministère de la Santé (data.gouv.fr) | Structurée | 3 CSV par saison (résultats, liste des sites, caractéristiques), Latin-1, « ; » | Annuelle | ~34 000 prélèvements et ~3 400 sites par an, ~200 000 lignes sur 2020-2025 | Licence Ouverte 2.0 | Variable cible, description des sites |
| S2 | Données climatologiques de base quotidiennes | Météo-France (data.gouv.fr) | Structurée | `.csv.gz` par département et période, lot « RR-T-Vent » | Quotidienne (2 dernières années), mensuelle avant | 1 ligne par station et par jour, ~200 000 lignes pour 4 départements sur 2020-2025 | Licence Ouverte 2.0 | La pluie est le premier facteur de contamination |
| S3 | Hydrométrie | Hub'Eau (API v2) | Semi-structurée | API REST / JSON paginée (`referentiel/stations`, `obs_elab`, grandeur `QmnJ`) | Quotidienne | 50 à 150 stations par région, 1 débit par jour | Licence Ouverte 2.0 | Crues en amont des baignades d'eau douce |
| S4 | Profils de baignade | baignades.sante.gouv.fr | Web | HTML et PDF, liens fournis par S1 | Ponctuelle | 1 profil par site de la région de démo | Pas de licence ouverte affichée : usage limité au projet (note de cadrage, A2) | Sources de pollution par site, corpus RAG |
| S5 | Corpus réglementaire | EUR-Lex, Légifrance, ARS | Non structurée | PDF | Ponctuelle | 20 à 50 documents | Textes officiels | Corpus RAG (Fabrice) |

## 2. Organisation du stockage (Bronze / Silver / Gold)

| Couche | Contenu | Emplacement | Règles |
|---|---|---|---|
| **Bronze** | Fichiers bruts tels que téléchargés | `data/bronze/<source>/<AAAA-MM-JJ>/` + un `.meta.json` par fichier (URL, date d'ingestion, taille) | Aucune transformation, jamais modifié, rejouable |
| **Silver** | Données nettoyées, typées, harmonisées | Parquet `data/silver/` + schéma Postgres `silver` | Unités homogènes (mm, °C, m³/s), identifiants normalisés, dédoublonnage, exclusions tracées, colonnes `fichier_source` et `ingere_le` |
| **Gold** | Tables prêtes pour le ML et la BI | Parquet `data/gold/` + schéma Postgres `gold` | Rattachement des stations, variables sans fuite d'information, cible |

Le Parquet permet de travailler sans base (notebooks). Postgres sert la BI (utilisateur `bi_reader` en lecture seule sur `gold`) et le RAG (pgvector, schéma `rag`).

## 3. Dictionnaire de données (extrait)

<!-- Colonnes S1 vérifiées sur les fichiers 2025. Les intitulés varient selon les saisons : le code les repère par mots-clés (pipelines/transform/silver.py). -->

| Table | Champ | Type | Description | Exemple | Source | Règle de qualité |
|---|---|---|---|---|---|---|
| silver.site_baignade | `site_id` | VARCHAR(17) | Code unique du site | `FR10175056D075001` | S1 « Code unique d'identification du site de baignade » | Unique (bloquant) |
| | `nom_site`, `code_insee`, `commune`, `departement` | VARCHAR | Nom et commune ; département déduit du code INSEE si absent | `01010`, `01` | S1 liste des sites | INSEE sur 5 caractères |
| | `type_eau` | ENUM | Eau côtière / Eau de transition / Lac / Rivière | `Lac` | S1 | ≤ 10 % manquant |
| | `longitude`, `latitude` | FLOAT | ETRS 89 (≈ WGS84) | `5.8119` | S1 | En France |
| | `classement`, `url_profil` | INT, VARCHAR | Classement de la saison (1-4), lien du profil | `1` | S1 caractéristiques | – |
| silver.prelevement | `prelevement_id` | VARCHAR | Site + date | `FR10175056D075001_2025-07-11` | Calculée | Unique (bloquant) |
| | `date_prelevement`, `saison` | DATE, INT | Date (JJ/MM/AAAA à la source) | `2025-07-11` | S1 | Date lisible |
| | `e_coli`, `enterocoques` | FLOAT | UFC ou NPP / 100 mL | `249` | S1 | ≥ 0 |
| | `ec_sous_ld`, `ei_sous_ld` | BOOL | Sous la limite de détection (T1) | `true` | Calculé | – |
| | `statut_prelevement`, `est_pre_saison` | VARCHAR, BOOL | Pré-saison, pollution à court terme, recontrôle… | – | S1 | – |
| silver.meteo_jour | `station_id`, `date`, `pluie_mm`, `temp_min`, `temp_max` | VARCHAR(8), DATE, FLOAT | RR, TN, TX | `29019001` | S2 | Pluie 0-500 mm, T -30-50 °C |
| silver.hydro_jour | `station_hydro_id`, `date`, `debit_m3s` | VARCHAR, DATE, FLOAT | Débit moyen journalier (publié en l/s, converti) | `2.5` | S3 | ≥ 0 |
| gold.site_station | `site_id`, `station_id`, `distance_meteo_km`, `station_hydro_id`, `distance_hydro_km` | – | Rattachement T3 | – | Calculé | ≤ 5 % sans station météo |

## 4. Contrat de la couche Gold (à figer avec Mathis, fin S5)

Deux tables, mêmes variables. Toute modification passe par Ariel et Mathis.

| Table | Grain | Usage |
|---|---|---|
| `gold.features_prelevement` | 1 prélèvement | Entraînement et évaluation du modèle |
| `gold.features_site_jour` | 1 site × 1 jour de saison (juin-septembre) | Prédiction quotidienne (`predict`) |

| Colonne | Type | Définition | Présente dans |
|---|---|---|---|
| `site_id`, `type_eau`, `departement`, `latitude`, `longitude` | – | Description du site | les deux |
| `date_prelevement` / `date` | DATE | Jour du prélèvement / jour prédit | resp. |
| `station_id`, `distance_meteo_km`, `station_hydro_id`, `distance_hydro_km` | – | Stations rattachées (T3) | les deux |
| `pluie_24h`, `pluie_48h`, `pluie_72h` | FLOAT (mm) | Cumuls connus le matin du jour (T4) | les deux |
| `pluie_7j`, `temp_max_veille` | FLOAT | Pluie des 7 jours précédents, Tmax de la veille | les deux |
| `debit_veille`, `debit_var_72h`, `debit_relatif` | FLOAT | Débit de la veille, variation sur 3 jours, rapport à la médiane de la station | les deux (eau douce) |
| `mois`, `jour_annee`, `saison` | INT | Calendrier | les deux |
| `taux_nc_saisons_prec` | FLOAT | Taux de non-conformité du site sur les saisons antérieures (T6) | les deux |
| `e_coli`, `enterocoques`, `*_sous_ld`, `statut_prelevement`, `est_pre_saison` | – | Résultats bruts | features_prelevement |
| `non_conforme` | BOOL | **Cible** (T5) | features_prelevement |

**Contrat des prédictions** (Mathis + Fabrice, fin S6) : `gold.fait_prediction` (`site_id`, `date`, `probabilite`, `niveau_risque`, `top_facteurs`, `version_modele`).

## 5. Modèles conceptuel et analytique

```mermaid
erDiagram
    SITE_BAIGNADE ||--o{ PRELEVEMENT : "fait l'objet de"
    SITE_BAIGNADE }o--o| STATION_METEO : "rattaché à (≤ 20 km)"
    SITE_BAIGNADE }o--o| STATION_HYDRO : "rattaché à (eau douce, ≤ 15 km)"
    STATION_METEO ||--o{ METEO_JOUR : mesure
    STATION_HYDRO ||--o{ HYDRO_JOUR : mesure
    SITE_BAIGNADE ||--o{ PREDICTION : "reçoit"
    DOCUMENT ||--o{ CHUNK : "découpé en"
    SITE_BAIGNADE }o--o{ DOCUMENT : "décrit par (profil)"
```

Schéma en étoile de la BI (vues SQL écrites par Mathis dans `bi/`, à partir des tables ci-dessus) : `fait_prelevement` (1 prélèvement), `fait_prediction` (1 site × 1 jour), `dim_site`, `dim_date`, `dim_geographie` (commune → département → région).

## 6. Règles de transformation

| ID | Règle | Couche |
|---|---|---|
| T1 | Valeurs sous la limite de détection (« <15 » ou statut « Limite de détection ») remplacées par **la moitié du seuil**, avec indicateur `*_sous_ld`. Choix final : Mathis (P4) ; sans effet sur la cible, ces valeurs étant loin des seuils | Silver |
| T2 | Identifiants de site en majuscules sans espaces ; anciens codes remplacés grâce à la colonne « précédent code » de la liste des sites ; intitulés de colonnes repérés par mots-clés (le fichier 2020 n'a pas les statuts du résultat) | Silver |
| T3 | Station météo la plus proche à **≤ 20 km** ; station hydrométrique la plus proche à **≤ 15 km**, pour les lacs et rivières. Approximation de « même cours d'eau, en amont » ; amélioration possible avec le code du cours d'eau (BD TOPAGE) | Gold |
| T4 | Le cumul RR du jour J couvre J 06 h → J+1 06 h UTC. Pour un prélèvement du matin de J : `pluie_24h` = RR(J-1), `pluie_48h` = RR(J-1) + RR(J-2), `pluie_72h` = + RR(J-3). Débit : valeur de la veille | Gold |
| T5 | `non_conforme` : *E. coli* > 1 000 ou entérocoques > 370 (eau côtière et de transition) ; *E. coli* > 1 800 ou entérocoques > 660 (eau douce). **Seuils provisoires** (RM1, action A2 bis de Mathis), dans `pipelines/config.py` | Gold |
| T6 | Historique du site calculé sur les **saisons antérieures uniquement** | Gold |
| T7 | Exclusions : date illisible, « prélèvement manquant », double « valeur manquante » ; doublon site + date → dernière ligne gardée | Silver |

## 7. Contrôle qualité

Codé dans `pipelines/quality/checks.py`, rapport JSON dans `data/qualite/` à chaque exécution. Un contrôle bloquant en échec arrête le pipeline.

| Contrôle | Tables | Seuil d'alerte | Bloquant |
|---|---|---|---|
| Doublons sur la clé | prelevement, site_baignade, meteo_jour, hydro_jour, features_prelevement | > 0 | Oui |
| Valeurs négatives ou hors plage | prelevement, meteo_jour, hydro_jour, site_baignade (coordonnées) | > 0 | Non |
| Valeurs manquantes | site_baignade (type d'eau, coordonnées), features_prelevement (`pluie_72h`) | > 10 % | Non |
| Prélèvements sans site connu | prelevement | > 5 % | Non |
| Sites sans station météo | site_station | > 5 % | Non |
