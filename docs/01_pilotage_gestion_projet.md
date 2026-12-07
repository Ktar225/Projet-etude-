# 01 – Document de pilotage et de gestion de projet

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Contexte et objectifs

<!-- 5-6 lignes max. Reprendre la problématique de la note de cadrage. -->
**Contexte :** [À compléter]

| Objectif | Indicateur de réussite | Cible |
|---|---|---|
| O1 – Ingérer automatiquement ≥ 3 sources hétérogènes | Pipelines orchestrés exécutables de bout en bout | 100 % des sources |
| O2 – Détecter les prélèvements non conformes | Rappel sur le jeu de test temporel | ≥ [0,70] |
| O3 – Répondre aux questions réglementaires avec citation | Fidélité RAGAS (*faithfulness*) | ≥ [0,80] |
| O4 – Piloter la qualité des baignades | Tableau de bord avec ≥ [6] KPI justifiés | Livré |

## 2. Périmètre

| Inclus | Exclu |
|---|---|
| [Saisons 2020-2025, France ; démo sur la région X] | [Temps réel, application mobile, autres paramètres sanitaires] |
| [À compléter] | [À compléter] |

## 3. Parties prenantes

| Partie prenante | Rôle / intérêt | Attentes | Niveau d'implication |
|---|---|---|---|
| Tutrice (Z. LAMRI) | Commanditaire pédagogique | Respect du cahier des charges | Validation des jalons |
| ARS (utilisateur cible) | Contrôle sanitaire | Anticiper les contaminations | Persona |
| Communes / gestionnaires de baignade | Décision de fermeture | Aide à la décision simple | Persona |
| Baigneurs / grand public | Usagers | Information fiable | Persona |
| Équipe projet | Réalisation | [À compléter] | Forte |

## 4. Organisation de l'équipe

L'équipe compte **3 membres**. Chacun porte **un bloc technique principal**, **une responsabilité transverse** et **ses livrables documentaires**. La charge visée est d'environ **⅓ chacun** (~23 jours-homme, à ajuster).

| Membre | Rôle | Bloc technique | Responsabilité transverse | Livrables pilotés | Suppléant |
|---|---|---|---|---|---|
| **A** – Ariel | Data Engineer & architecte | Axe 1 : ingestion des 4 sources tabulaires et web, Bronze/Silver/Gold, contrôle qualité, orchestration | Infra (Docker Compose), Git, CI | 04 Modèle de données · 06 Architecture · 08 Dossier technique | Mathis |
| **B** – Mathis | Data Scientist & BI | Axe 2 : modèle ML (EDA, variables, entraînement, SHAP, MLflow) + Axe 4 : modèle en étoile, KPI, tableau de bord | Données Gold « prêtes à l'emploi » (avec Ariel) | 05 Roadmap IA · 09 Tests et évaluation | Fabrice |
| **C** – Fabrice | IA générative & chef de projet | Axe 3 : RAG (corpus, indexation, génération, évaluation RAGAS) + interface Streamlit intégrée | Scrum Master : backlog, sprints, suivi, risques | 01 Pilotage · 02 Risques · 03 Spécifications · 10 Rapport final | Ariel |

**Livrables partagés :** le 07 (état de l'art) et le 09 (tests) sont rédigés à trois, chacun sur sa partie ; le pilote assemble et harmonise.

### Estimation de la charge (jours-homme, indicatif)

| Tâche | Ariel (A) | Mathis (B) | Fabrice (C) |
|---|---|---|---|
| Ingestion S1-S4 (CSV, API, scraping) | 7 | | |
| Bronze → Silver → Gold, contrôle qualité | 6 | | |
| Orchestration Prefect, Docker, CI | 4 | | |
| Rattachement site ↔ stations, variables (pluie 72 h, débit) | 1 | 4 | |
| Modèle ML (référence, comparaison, déséquilibre, SHAP, MLflow) | | 8 | |
| BI (modèle en étoile, KPI, tableau de bord) | | 6 | |
| RAG (corpus PDF, extraction, index, prompt, citations) | | | 7 |
| Évaluation RAG (jeu de questions, RAGAS) | | | 3 |
| Interface Streamlit intégrée | | | 4 |
| Gestion de projet (rituels, suivi, risques) | | | 3 |
| Livrables pilotés | 4 | 3 | 5 |
| Parts du 07 et du 09 | 1 | 2 | 1 |
| **Total** | **23** | **23** | **23** |

### Matrice RACI
*R = Réalise · A = Approuve · C = Consulté · I = Informé*

| Activité | Ariel (A) | Mathis (B) | Fabrice (C) |
|---|---|---|---|
| Cadrage et spécifications (03) | C | C | A/R |
| Pipelines de données | A/R | C | I |
| Variables ML (features) | R | A/R | I |
| Modèle ML | C | A/R | I |
| Système RAG | C (ingestion du corpus) | I | A/R |
| Tableau de bord BI | C | A/R | C |
| Interface intégrée | C | C | A/R |
| Architecture (06) | A/R | C | C |
| État de l'art (07) | R | R | A/R |
| Tests (09) | R | A/R | R |
| Rapport final et soutenance (10) | R | R | A/R |

### Règles de fonctionnement
- **Binômes de relecture :** Ariel ↔ Mathis (données → ML), Mathis ↔ Fabrice (prédictions → interface), Fabrice ↔ Ariel (corpus → pipelines). Chaque pull request est relue par le binôme.
- **Points de contact critiques :** schéma de la couche Gold figé par Ariel et Mathis en fin de conception ; format des prédictions figé par Mathis et Fabrice avant l'intégration.
- **Démarrage en parallèle :** Mathis travaille d'abord sur un extrait CSV téléchargé à la main et Fabrice sur une dizaine de PDF, sans attendre les pipelines d'Ariel.

## 5. Méthodologie

<!-- Justifier le choix : Scrum, Kanban ou hybride. -->
- **Approche :** [Scrum hybride – sprints de 2 semaines]
- **Cérémonies :** [planification de sprint, point hebdomadaire, revue et rétrospective en fin de sprint]
- **Outils :** GitHub Projects (backlog, kanban), Git (branches `main` / `dev` / `feature/*`, pull requests relues), [Discord / Teams]
- **Définition de « Terminé » :** code relu et fusionné, testé, documenté, démontrable.

## 6. Planning et jalons

| Phase | Contenu | Début | Fin | Jalon / livrable |
|---|---|---|---|---|
| P1 – Cadrage | Besoin, périmètre, parties prenantes | [ ] | [ ] | J1 – Sujet validé, livrables 01-02 |
| P2 – État de l'art | Marché, biblio, benchmark | [ ] | [ ] | J2 – Livrable 07 |
| P3 – Conception | Spécifications, architecture, modèle de données | [ ] | [ ] | J3 – Livrables 03-04-05-06 |
| P4 – Data Engineering | Collecte, Bronze/Silver/Gold, orchestration | [ ] | [ ] | J4 – Pipelines opérationnels |
| P5 – IA et BI | ML, RAG, KPI, tableau de bord, intégration | [ ] | [ ] | J5 – MVP intégré |
| P6 – Tests | Validation, évaluation, améliorations | [ ] | [ ] | J6 – Livrable 09 |
| P7 – Restitution | Documentation, démo, soutenance | [ ] | [ ] | J7 – Livrables 08-10 |

<!-- Insérer un diagramme de Gantt (capture d'écran ou mermaid). -->
```mermaid
gantt
    dateFormat  YYYY-MM-DD
    title Planning prévisionnel
    section Cadrage
    P1 Cadrage           :p1, 2026-12-08, 14d
    P2 État de l'art     :p2, after p1, 14d
    section Conception
    P3 Conception        :p3, after p2, 14d
    section Réalisation
    P4 Data Engineering  :p4, after p3, 28d
    P5 ML / RAG / BI     :p5, after p4, 35d
    section Finalisation
    P6 Tests             :p6, after p5, 14d
    P7 Restitution       :p7, after p6, 14d
```

## 7. Backlog et estimation des charges

| ID | Epic / user story | Priorité (MoSCoW) | Estimation (pts ou j/h) | Dépend de | Sprint |
|---|---|---|---|---|---|
| E1 | Ingestion des prélèvements sanitaires | Must | [ ] | – | [ ] |
| E2 | Ingestion météo et hydrométrie | Must | [ ] | – | [ ] |
| E3 | Corpus PDF et scraping | Must | [ ] | – | [ ] |
| E4 | Modèle de non-conformité | Must | [ ] | E1, E2 | [ ] |
| E5 | Assistant RAG | Must | [ ] | E3 | [ ] |
| E6 | Tableau de bord KPI | Must | [ ] | E1, E4 | [ ] |
| E7 | Interface de démo intégrée | Should | [ ] | E4, E5, E6 | [ ] |

**Charge totale estimée :** [ ] jours-homme · **Capacité de l'équipe :** [ ] jours-homme

## 8. Suivi de l'avancement

| Sprint | Dates | Objectif | Réalisé | Écarts / blocages | Vélocité |
|---|---|---|---|---|---|
| S1 | [ ] | [ ] | [ ] | [ ] | [ ] |
| S2 | [ ] | [ ] | [ ] | [ ] | [ ] |

## 9. Gestion des changements

| ID | Date | Changement demandé | Impact (délai, périmètre) | Décision | Validé par |
|---|---|---|---|---|---|
| CH1 | [ ] | [ex. passage de la prévision J+1 à l'estimation du jour] | [ ] | [ ] | [ ] |

## 10. Bilan (à remplir en fin de projet)

- **Objectifs atteints :** [ ]
- **Écarts planning / charge :** [ ]
- **Ce qui a bien fonctionné / à améliorer :** [ ]
