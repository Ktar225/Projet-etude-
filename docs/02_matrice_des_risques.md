# 02 – Matrice des risques

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 2-3 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Méthode d'évaluation

- **Probabilité (P)** : 1 = rare · 2 = possible · 3 = probable · 4 = quasi certain
- **Impact (I)** : 1 = mineur · 2 = modéré · 3 = majeur · 4 = critique (compromet un axe obligatoire)
- **Criticité (C) = P × I** : 🟢 1-4 faible · 🟠 5-8 moyenne · 🔴 9-16 élevée
- Revue de la matrice : **à chaque fin de sprint**.

## 2. Registre des risques

<!-- Les lignes pré-remplies sont des propositions : ajuster P/I et compléter les responsables. -->

| ID | Catégorie | Risque | P | I | C | Mesure préventive | Plan de mitigation (si le risque survient) | Responsable | Statut |
|---|---|---|---|---|---|---|---|---|---|
| R1 | Technique / données | Le fichier « résultats d'analyses » ne contient pas les valeurs par prélèvement | 1 | 4 | 🟢 4 | Vérification dès la semaine 1 (action A1) | Scraping de baignades.sante.gouv.fr ; jeux de l'Agence européenne de l'environnement | [ ] | ✅ Clos le 07/12/2026 : données par prélèvement confirmées (2020-2025) |
| R2 | Technique / ML | Très peu de cas non conformes (classes déséquilibrées) → modèle peu performant | 4 | 3 | 🔴 12 | Choix de métriques adaptées (rappel, F2, AUC-PR) | Pondération des classes, sur-échantillonnage, ajustement du seuil | [ ] | Ouvert |
| R3 | Technique / données | Prélèvements espacés (2-4 semaines) → peu d'observations par site | 4 | 2 | 🟠 8 | Reformuler la cible (estimation du jour même) ; modèle global multi-sites | Agrégation par type de site | [ ] | Ouvert |
| R4 | Technique / données | Rattachement site ↔ station météo / hydrométrique approximatif | 3 | 2 | 🟠 6 | Règle de distance maximale, contrôle manuel d'un échantillon | Exclure les sites mal couverts | [ ] | Ouvert |
| R5 | Technique | Changement de format ou indisponibilité d'une API (Hub'Eau, Météo-France) | 2 | 3 | 🟠 6 | Mise en cache des extractions dans la couche Bronze | Rejeu depuis le cache | [ ] | Ouvert |
| R6 | Technique / IA générative | Hallucinations du LLM, réponses non fondées | 3 | 3 | 🔴 9 | Citations obligatoires, consigne « répondre uniquement à partir du contexte » | Seuil de similarité ; réponse « je ne sais pas » | [ ] | Ouvert |
| R7 | Financier | Coût des appels au LLM ou quotas dépassés | 2 | 2 | 🟢 4 | Modèle local (Ollama) en secours, cache des réponses | Basculer sur le modèle local | [ ] | Ouvert |
| R8 | Organisationnel | Retard sur un axe qui bloque les autres (dépendances) | 3 | 3 | 🔴 9 | Jeux de données « bouchons » pour avancer en parallèle | Re-priorisation du backlog | [ ] | Ouvert |
| R9 | Humain | Indisponibilité d'un membre (stage, maladie) | 2 | 3 | 🟠 6 | Binômes, documentation continue, suppléants (RACI) | Redistribution des tâches | [ ] | Ouvert |
| R10 | Réglementaire | Non-respect des conditions d'utilisation lors du scraping | 2 | 2 | 🟢 4 | Lecture des conditions et du `robots.txt`, limitation du rythme des requêtes | Utiliser uniquement les données ouvertes | [ ] | Ouvert |
| R11 | Réglementaire | Mauvaise interprétation des seuils sanitaires → message trompeur | 2 | 3 | 🟠 6 | Validation des seuils sur les textes officiels | Avertissement « outil d'aide, ne remplace pas l'ARS » | [ ] | Ouvert |
| R12 | Sécurité | Fuite de clés API (commit d'un `.env`) | 2 | 3 | 🟠 6 | `.gitignore`, `.env.example`, détection de secrets | Révocation et rotation des clés | [ ] | Ouvert |
| R13 | [ ] | [À compléter] | | | | | | | |

> **RGPD :** les données utilisées ne contiennent **pas de données personnelles** (sites, mesures, météo). Le risque RGPD est faible ; il est surveillé si des données d'usagers étaient ajoutées.

## 3. Cartographie

<!-- Placer les ID des risques dans la grille. -->

| Probabilité ↓ / Impact → | 1 Mineur | 2 Modéré | 3 Majeur | 4 Critique |
|---|---|---|---|---|
| **4 Quasi certain** | | R3 | R2 | |
| **3 Probable** | | R4 | R6, R8 | |
| **2 Possible** | | R7, R10 | R5, R9, R11, R12 | R1 |
| **1 Rare** | | | | |

## 4. Suivi

| Date de revue | Risques nouveaux | Risques clos | Évolutions notables |
|---|---|---|---|
| [ ] | [ ] | [ ] | [ ] |
