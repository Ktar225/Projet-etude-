# 10 – Rapport final et soutenance

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages** (+ support de présentation séparé)

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Synthèse

<!-- ~10 lignes : problème, solution, résultats chiffrés clés. Doit pouvoir être lu seul. -->
[À compléter]

**Résultats clés :**
| Indicateur | Résultat |
|---|---|
| Sources intégrées | [5] sources, [4] catégories |
| Volume traité | [ ] prélèvements, [ ] sites, [ ] documents |
| Modèle ML | Rappel [ ] · F2 [ ] (référence : [ ]) |
| RAG | Fidélité [ ] · sources correctes [ ] % |
| Tableau de bord | [ ] KPI, [ ] pages |

## 2. Rappel du besoin et des objectifs

| Objectif | Atteint ? | Commentaire |
|---|---|---|
| O1 – Ingestion de ≥ 3 sources | ✅ / ⚠️ / ❌ | [ ] |
| O2 – Détection des non-conformités | | [ ] |
| O3 – Assistant réglementaire sourcé | | [ ] |
| O4 – Pilotage par les KPI | | [ ] |

## 3. Solution réalisée

<!-- Reprendre le schéma d'architecture simplifié (livrable 06). -->
- **Data Engineering :** [ ]
- **Machine Learning :** [ ]
- **RAG :** [ ]
- **BI :** [ ]
- **Enchaînement des blocs :** [ ]

## 4. Résultats et recommandations métier

<!-- Ce que les KPI et le modèle nous apprennent, et les recommandations aux ARS / communes. -->
| Constat | Recommandation |
|---|---|
| [ex. X % des non-conformités surviennent après > Y mm de pluie en 48 h] | [ex. Fermeture préventive systématique au-delà de ce seuil pour les sites de type Z] |
| [ ] | [ ] |

## 5. Difficultés rencontrées

| Difficulté | Solution apportée | Enseignement |
|---|---|---|
| [ ] | [ ] | [ ] |

## 6. Bilan

- **Gestion de projet :** [respect du planning, méthode, outils]
- **Bilan technique :** [ ]
- **Bilan individuel / d'équipe :** [ ]

## 7. Perspectives

- [Prévision J+1 à partir des prévisions météo]
- [Intégration des données des stations d'épuration]
- [Alertes automatiques aux gestionnaires]
- [ ]

---

## Annexe – Déroulé de la soutenance

**Durée :** [ ] min de présentation + [ ] min de questions

| Temps | Partie | Intervenant |
|---|---|---|
| [2] min | Contexte et problématique | [ ] |
| [3] min | État de l'art et valeur ajoutée | [ ] |
| [3] min | Architecture et gestion de projet | [ ] |
| [10] min | **Démonstration** | [ ] |
| [2] min | Résultats, recommandations, perspectives | [ ] |

### Scénario de démonstration (8 points du cahier des charges)

| # | Point attendu | Ce que l'on montre |
|---|---|---|
| 1 | Origine et diversité des sources | Inventaire des 5 sources et des 4 catégories |
| 2 | Collecte et intégration | Exécution d'un flow d'ingestion en direct |
| 3 | Organisation et stockage | Couches Bronze / Silver / Gold dans la base |
| 4 | Pipelines et orchestration | Interface Prefect : planification, journaux |
| 5 | Prédiction ML | Risque du jour sur la région de démo et explication SHAP |
| 6 | Interrogation du RAG avec sources | « Que faire si le site X est à risque ? » → réponse sourcée |
| 7 | Tableau de bord et KPI | Filtres, analyse de saison, performance du modèle |
| 8 | Enchaînement des composantes | Parcours complet : pluie → alerte → procédure → suivi KPI |

**Plan B en cas de problème technique :** [vidéo enregistrée de la démo, captures d'écran]
