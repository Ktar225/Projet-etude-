# 04 – Modèle de données

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Inventaire des sources

| ID | Source | Fournisseur | Catégorie | Format / accès | Fréquence | Volume estimé | Licence | Justification métier |
|---|---|---|---|---|---|---|---|---|
| S1 | Données de rapportage de la saison balnéaire | Ministère de la Santé (data.gouv.fr) | Structurée | CSV / XLSX | Annuelle | ~34 000 prélèvements / an | Licence Ouverte 2.0 | Variable cible |
| S2 | Données climatologiques | Météo-France | Structurée | CSV / API | Quotidienne | [ ] | Licence Ouverte | Pluie = principal facteur de contamination |
| S3 | Hydrométrie | Hub'Eau | Semi-structurée | API REST / JSON | Quotidienne | [ ] | Licence Ouverte | Débit en amont des sites d'eau douce |
| S4 | Fiches des sites de baignade | baignades.sante.gouv.fr | Web | HTML (scraping) | Saisonnière | [ ] | [À vérifier] | Compléments et repli de S1 |
| S5 | Corpus réglementaire | EUR-Lex, Légifrance, ARS | Non structurée | PDF | Ponctuelle | [ ] documents | [ ] | Corpus RAG |

## 2. Organisation du stockage (Bronze / Silver / Gold)

| Couche | Contenu | Format / schéma | Règles |
|---|---|---|---|
| **Bronze** | Données brutes telles qu'extraites | Fichiers bruts + `raw.*` | Aucune transformation, horodatage d'ingestion |
| **Silver** | Données nettoyées, typées, harmonisées | `silver.*` | Unités homogènes, codes normalisés, dédoublonnage |
| **Gold** | Tables prêtes à l'emploi | `gold.*` (schéma en étoile + table de variables ML) | Agrégations, jointures site ↔ stations |

## 3. Dictionnaire de données (extrait)

<!-- Compléter une fois les colonnes réelles de S1 vérifiées. -->

| Table | Champ | Type | Description | Exemple | Source | Règle de qualité |
|---|---|---|---|---|---|---|
| site_baignade | `site_id` | VARCHAR | Identifiant national du site | [ ] | S1 | Unique, non nul |
| site_baignade | `nom_site` | VARCHAR | Nom du site | [ ] | S1 | Non nul |
| site_baignade | `type_eau` | ENUM | Mer / eau douce | `mer` | S1 | Valeur dans la liste |
| site_baignade | `latitude`, `longitude` | FLOAT | Coordonnées WGS84 | [ ] | S1 / S4 | Situées en France |
| prelevement | `prelevement_id` | VARCHAR | Identifiant du prélèvement | [ ] | S1 | Unique |
| prelevement | `date_prelevement` | DATE | Date du prélèvement | [ ] | S1 | Pendant la saison |
| prelevement | `e_coli` | FLOAT | *E. coli* (UFC ou NPP / 100 mL) | [ ] | S1 | ≥ 0, gestion des « < seuil de détection » |
| prelevement | `enterocoques` | FLOAT | Entérocoques (UFC ou NPP / 100 mL) | [ ] | S1 | ≥ 0 |
| prelevement | `non_conforme` | BOOL | **Cible ML** (calculée selon RM1) | `true` | Calculé | – |
| meteo_jour | `station_id`, `date`, `pluie_mm`, `temp_max` | – | Mesures quotidiennes | [ ] | S2 | Pluie ≥ 0 |
| hydro_jour | `station_hydro_id`, `date`, `debit_m3s` | – | Débit moyen quotidien | [ ] | S3 | ≥ 0 |
| document | `doc_id`, `titre`, `source_url`, `type_doc` | – | Métadonnées du corpus | [ ] | S5 | – |
| chunk | `chunk_id`, `doc_id`, `page`, `texte`, `embedding` | – | Segments indexés | [ ] | S5 | – |

## 4. Modèle conceptuel (opérationnel)

```mermaid
erDiagram
    SITE_BAIGNADE ||--o{ PRELEVEMENT : "fait l'objet de"
    SITE_BAIGNADE }o--|| STATION_METEO : "rattaché à"
    SITE_BAIGNADE }o--o| STATION_HYDRO : "rattaché à"
    STATION_METEO ||--o{ METEO_JOUR : mesure
    STATION_HYDRO ||--o{ HYDRO_JOUR : mesure
    SITE_BAIGNADE ||--o{ PREDICTION : "reçoit"
    DOCUMENT ||--o{ CHUNK : "découpé en"
    SITE_BAIGNADE }o--o{ DOCUMENT : "décrit par (profil)"
```

## 5. Modèle analytique (schéma en étoile pour la BI)

```mermaid
erDiagram
    FAIT_PRELEVEMENT }o--|| DIM_SITE : ""
    FAIT_PRELEVEMENT }o--|| DIM_DATE : ""
    FAIT_PRELEVEMENT }o--|| DIM_METEO_CONTEXTE : ""
    FAIT_PREDICTION }o--|| DIM_SITE : ""
    FAIT_PREDICTION }o--|| DIM_DATE : ""
    DIM_SITE }o--|| DIM_GEOGRAPHIE : ""
```

| Table | Grain | Mesures / attributs |
|---|---|---|
| `fait_prelevement` | 1 ligne = 1 prélèvement | e_coli, enterocoques, non_conforme, pluie_72h, debit |
| `fait_prediction` | 1 ligne = 1 site × 1 jour | probabilité, niveau de risque, alerte, vérité terrain si disponible |
| `dim_site` | 1 ligne = 1 site | nom, type d'eau, classement, commune |
| `dim_geographie` | commune → département → région | – |
| `dim_date` | 1 ligne = 1 jour | jour, mois, saison, jour férié, vacances |

## 6. Règles de transformation

| ID | Règle | Couche |
|---|---|---|
| T1 | Conversion des valeurs « < X » en valeur numérique (X/2 ou seuil de détection, à justifier) | Silver |
| T2 | Normalisation des identifiants de sites entre années et sources | Silver |
| T3 | Rattachement de chaque site à la station météo la plus proche (≤ [20] km) et à la station hydrométrique en amont | Gold |
| T4 | Calcul des cumuls de pluie sur 24, 48 et 72 h et de la variation de débit | Gold |
| T5 | Calcul de la cible `non_conforme` selon RM1 | Gold |
| T6 | [À compléter] | |

## 7. Contrôle qualité

| Contrôle | Table | Seuil d'alerte | Outil |
|---|---|---|---|
| Taux de valeurs manquantes | toutes | > [10] % | [pandera / Great Expectations] |
| Doublons | prelevement | > 0 | SQL |
| Valeurs hors plage | meteo_jour, hydro_jour | > 0 | [ ] |
| Sites sans station rattachée | site_baignade | > [5] % | [ ] |
