# Système Question-Réponse Géospatial : Évaluation de l'Architecture RAG Hybride (LLM + Tool-Use) - Phase 4

Ce projet démontre la nécessité d'intégrer des outils de calcul spécialisés pour atteindre une **précision absolue** sur les requêtes géospatiales.

L'objectif de cette phase était d'implémenter et d'évaluer une **Architecture RAG Hybride (Router)**, en mesurant l'apport du **calcul spatial précis (Tool-Use)** pour répondre aux requêtes de distance, de direction et de proximité.

##  Principe de l'Architecture Hybride

Le LLM, jouant le rôle d'**Agent-Routeur**, prend la décision critique :
1.  Si la requête est factuelle ou simple (e.g., "Quelle est la population de Paris?"), elle est traitée par le RAG (Récupération et Synthèse textuelle).
2.  Si la requête est spatiale et nécessite un calcul précis (e.g., "Distance entre A et B?"), elle est **déléguée** au **Module Spatial (Tool-Use)** pour garantir la vérité numérique.

---

##  Module Spatial Implémenté (Tool-Use)

Le **Module Spatial** est le cœur de l'approche hybride. Il utilise des formules géodésiques précises (`geopy` et Haversine) sur une base de données de 20 villes françaises pour fournir des réponses exactes.

| Fonction Spatiale | Rôle | Précision Garantie |
| :--- | :--- | :--- |
| `distance_km` | Calcul de la distance géodésique (au centième près) entre deux villes. | Absolue (0.00 km d'erreur moyenne) |
| `direction_cardinale_calc` | Conversion de l'azimut en direction cardinale (N, SE, O, etc.). | 100% d'Accuracy Cardinale |
| `cities_within_radius` | Filtrage des villes dans un rayon donné. | Exactitude des listes |
| `k_nearest_neighbors` | Détermination des `k` villes les plus proches. | Exactitude des listes |

---

##  Synthèse des Résultats d'Évaluation (50 Questions)

L'évaluation comparative sur 50 requêtes géospatiales démontre un avantage net pour l'architecture Hybride.

### Comparaison des Métriques de Précision

| Métrique | LLM Seul (Baseline) | RAG Texte Seul | **RAG Hybride (Router)** |
| :--- | :--- | :--- | :--- |
| **Erreur Moyenne de Distance** (km) | 289.48 | 337.12 | **0.00** |
| **Accuracy Cardinale** | 80.00% | 85.00% | **100.00%** |
| **Accuracy Générale** (50 Q) | 32.00% | 38.00% | **80.00%** |

### Impact Quantifié du Tool-Use (vs RAG Texte Seul)

L'intégration du module spatial a conduit à une amélioration drastique des métriques de précision :

* **Réduction de l'Erreur de Distance :** L'erreur moyenne est réduite de **100%** (passant de 337.12 km à 0.00 km) sur les questions de distance.
* **Amélioration de l'Accuracy Générale :** Le gain est de **+42.00 points** de pourcentage, soit une amélioration relative de **+110.53%**.



---

##  Conclusion

Pour les tâches nécessitant des calculs précis basés sur des données factuelles, l'approche **RAG Hybride (LLM + Tool-Use)** est la **seule solution** pour garantir une **précision absolue et une vérité numérique irréfutable**. L'LLM doit agir comme un routeur et déléguer le calcul au module spécialisé.

