# 09 – Rapport de tests et d'évaluation

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Stratégie de test

| Niveau | Objet | Outil | Responsable |
|---|---|---|---|
| Tests unitaires | Fonctions de transformation, variables, utilitaires | pytest | [ ] |
| Tests de données | Schémas, plages, unicité, fraîcheur | [pandera / Great Expectations] | [ ] |
| Tests d'intégration | Pipelines de bout en bout sur un échantillon | pytest + Docker | [ ] |
| Évaluation ML | Performance, robustesse, interprétabilité | scikit-learn, MLflow, SHAP | [ ] |
| Évaluation RAG | Qualité des recherches et des réponses | RAGAS + évaluation humaine | [ ] |
| Tests fonctionnels | Cas d'utilisation CU1-CU5 | Scénarios manuels | [ ] |

## 2. Validation des flux de données

| Contrôle | Table | Résultat attendu | Résultat obtenu | ✅/❌ |
|---|---|---|---|---|
| Nombre de lignes cohérent avec la source | prelevement | ≈ [ ] | [ ] | |
| Aucun doublon | prelevement | 0 | [ ] | |
| Valeurs manquantes des variables clés | gold.features | < [5] % | [ ] | |
| Sites rattachés à une station | site_baignade | > [95] % | [ ] | |
| Ré-exécution identique (reproductibilité) | toutes | Même résultat | [ ] | |

## 3. Évaluation du modèle ML

### 3.1 Protocole
- **Découpage temporel :** entraînement [2020-2023] · validation [2024] · test [2025]. **Pas de découpage aléatoire**, pour éviter que le modèle « voie le futur ».
- **Proportion de la classe positive :** [ ] % → métriques adaptées au déséquilibre.
- **Référence :** règle « pluie sur 48 h > [X] mm ».

### 3.2 Résultats

| Modèle | Rappel | Précision | F2 | AUC-PR | AUC-ROC | Fausses alertes |
|---|---|---|---|---|---|---|
| Référence (règle de pluie) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Régression logistique | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Random Forest | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| LightGBM | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

<!-- Insérer : matrice de confusion, courbe précision-rappel, choix du seuil de décision. -->

### 3.3 Interprétation
- **Variables les plus importantes (SHAP) :** [ ]
- **Analyse des erreurs :** [types de sites ou de situations mal prédits]
- **Performance par segment** (mer / eau douce, région) : [ ]

## 4. Évaluation du système RAG

### 4.1 Protocole
- **Jeu de référence :** [30-50] questions rédigées par l'équipe, avec réponse attendue et document source.
- **Catégories :** réglementation · seuils · procédures · profils de sites · questions hors sujet (le système doit refuser de répondre).

### 4.2 Résultats

| Configuration | Fidélité | Pertinence de la réponse | Précision du contexte | Rappel du contexte | Source correcte | Latence |
|---|---|---|---|---|---|---|
| v1 – recherche vectorielle naïve | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| v2 – recherche hybride + reclassement | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

### 4.3 Exemples commentés
| Question | Réponse obtenue (résumé) | Source | Jugement |
|---|---|---|---|
| [ ] | [ ] | [ ] | ✅ / ⚠️ / ❌ |

## 5. Cohérence des KPI

| KPI | Valeur dans le tableau de bord | Valeur recalculée (SQL / notebook) | Écart | ✅/❌ |
|---|---|---|---|---|
| Taux de conformité [année] | [ ] | [ ] | [ ] | |
| Nombre de sites « insuffisants » | [ ] | [ ] (comparé au bilan officiel) | [ ] | |
| [ ] | | | | |

## 6. Tests fonctionnels

| ID | Cas d'utilisation | Scénario | Résultat attendu | Obtenu | ✅/❌ |
|---|---|---|---|---|---|
| TF1 | CU1 | Afficher le risque du jour pour la région X | Liste triée par probabilité | [ ] | |
| TF2 | CU2 | Poser une question réglementaire | Réponse et sources | [ ] | |
| TF3 | CU3 | Filtrer le tableau de bord par type d'eau | KPI mis à jour | [ ] | |
| TF4 | CU5 | Relancer un pipeline en échec | Nouvelle tentative et journalisation | [ ] | |

## 7. Limites identifiées et pistes d'amélioration

| Limite | Impact | Piste d'amélioration |
|---|---|---|
| Prélèvements espacés → peu de données par site | [ ] | [ ] |
| Pas de données sur les débordements de réseaux | [ ] | [ ] |
| [ ] | [ ] | [ ] |
