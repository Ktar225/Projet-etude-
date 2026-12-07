# 07 – Rapport d'étude et d'état de l'art

> Projet : Prévision de la qualité des eaux de baignade – M2 BDAI 2026-2027 – Sup de Vinci
> **Longueur cible : 3-4 pages**

| Version | Date | Rédacteur(s) | Statut |
|---|---|---|---|
| 0.1 | [JJ/MM/AAAA] | [Nom] | Brouillon |

---

## 1. Le secteur et ses enjeux

<!-- 10-15 lignes, chiffres sourcés. -->
- **Cadre réglementaire :** directive européenne 2006/7/CE, transposée dans le Code de la santé publique ; contrôle sanitaire assuré par les ARS.
- **Chiffres clés :** [nombre de sites en France ; ~34 000 prélèvements par an ; part des sites de qualité excellente (74,2 % en 2024 selon le bilan national)] – *à vérifier et sourcer*.
- **Enjeux :** santé publique (gastro-entérites, infections), économie touristique, image des communes, label Pavillon Bleu, impact du changement climatique (pluies intenses plus fréquentes).
- **Causes des contaminations :** débordements de réseaux d'eaux usées, ruissellement agricole, assainissement individuel défaillant, faune.

## 2. Comment le problème est traité aujourd'hui

<!-- Décrire le processus actuel : prélèvement → laboratoire → résultat sous 24-72 h → décision. Limites. -->
[À compléter]

## 3. Solutions existantes (benchmark)

<!-- Vérifier chaque solution et ajouter les sources. -->

| Solution | Acteur | Type | Fonctionnalités | Atouts | Limites |
|---|---|---|---|---|---|
| baignades.sante.gouv.fr | Ministère de la Santé | Portail public | Résultats et classement des sites | Officiel, exhaustif | Résultats a posteriori, aucune anticipation |
| Gestion active / profils de baignade | Communes, ARS | Procédure | Fermetures préventives après fortes pluies | Réactif | Règles empiriques, hétérogènes |
| Virtual Beach | US EPA | Logiciel de modélisation | Modèles statistiques de prévision par plage | Approche éprouvée | Outil de bureau, contexte américain |
| Programmes de prévision de plages (ex. Chicago) | Collectivités US | Modèle prédictif | Prévision quotidienne *E. coli* | Proche de notre approche | [ ] |
| Swim Guide | Water Rangers / ONG | Application | Information grand public | Couverture internationale | Pas de prédiction propre |
| [Solutions commerciales de capteurs ou de prévision] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Surfrider Foundation | ONG | Analyses citoyennes | Prélèvements complémentaires | Sensibilisation | Ponctuel |

## 4. Approches technologiques

### 4.1 Prédiction de la contamination
| Approche | Principe | Avantages | Limites | Références |
|---|---|---|---|---|
| Règles seuils (pluie > X mm) | Empirique | Simple, explicable | Imprécis, nombreuses fausses alertes | [ ] |
| Régression linéaire / logistique | Statistique | Interprétable, référence de Virtual Beach | Relations non linéaires mal captées | [ ] |
| Arbres de décision boostés (gradient boosting, Random Forest) | ML | Performants sur données tabulaires | Moins interprétables (→ SHAP) | [ ] |
| Modèles hydrologiques à base physique | Simulation | Précis localement | Lourds, propres à chaque site | [ ] |
| Mesures rapides (qPCR) | Biologie | Résultat en quelques heures | Coût, équipement | [ ] |

### 4.2 RAG
| Approche | Avantages | Limites |
|---|---|---|
| RAG naïf (recherche vectorielle seule) | Simple | Précision limitée sur les références juridiques |
| Recherche hybride (BM25 + vecteurs) + reclassement | Meilleure précision sur les termes exacts (articles, seuils) | Plus de composants |
| Ajustement fin (*fine-tuning*) d'un LLM | Style maîtrisé | Coûteux, pas de citation des sources |

### 4.3 Comparatif des outils
| Besoin | Options comparées | Critères | Retenu |
|---|---|---|---|
| Orchestration | Airflow / Prefect / Dagster | Courbe d'apprentissage, poids, interface | **Prefect** : flows en Python pur (décorateurs), un seul conteneur serveur, nouvelles tentatives et planification intégrées. Airflow est la référence en entreprise mais lourd à installer (scheduler, webserver, base, DAG en fichiers) pour 6 flows ; Dagster est très bon pour le lignage des données mais plus long à prendre en main (*assets*, ressources) |
| Stockage | PostgreSQL / DuckDB + Parquet | SQL, accès concurrent, BI, vecteurs | **PostgreSQL** pour la BI, l'interface et le RAG (accès simultanés, utilisateurs, pgvector) ; **Parquet** en complément pour l'analyse hors base. DuckDB, excellent en analyse locale, gère mal plusieurs clients simultanés et n'a pas de connecteur Power BI natif |
| Base vectorielle | pgvector / Qdrant / Chroma | Intégration, performance, simplicité | **pgvector** : même base que les données, requêtes SQL mêlant filtres et vecteurs, aucune brique de plus. Qdrant est plus performant à grande échelle (millions de vecteurs), inutile pour quelques milliers de segments ; Chroma est simple mais ajoute un second stockage à sauvegarder |
| LLM | Mistral / GPT / Llama via Ollama | Qualité en français, coût, confidentialité | [ ] |
| BI | Power BI / Superset / Metabase | Interactivité, licence, intégration | [ ] |

## 5. Recherche bibliographique

<!-- 5 à 10 références : articles scientifiques sur la prédiction de qualité des eaux de baignade, rapports EEA / ARS, documentation RAG. Format APA ou IEEE. -->
1. [Auteur, année. Titre. Revue / éditeur. DOI / URL]
2. [ ]
3. [ ]

**Synthèse :** [que dit la littérature sur les variables les plus explicatives (pluie, débit, ensoleillement, marée) et sur les performances observées ?]

## 6. Positionnement et valeur ajoutée

| Question du cahier des charges | Réponse |
|---|---|
| Quelles solutions existent ? | [Synthèse §3] |
| Comment les organisations traitent-elles le problème ? | [Synthèse §2] |
| Quelles technologies sont utilisées ? | [Synthèse §4] |
| Avantages et limites des solutions existantes ? | [ ] |
| **Valeur ajoutée de notre solution ?** | [Anticipation à l'échelle nationale avec des données ouvertes, explicabilité, assistant réglementaire intégré, suivi de la performance par KPI] |

## 7. Justification des choix

[Synthèse en 5-8 lignes des choix qui découlent de cette étude.]
