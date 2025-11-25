#  Système Question-Réponse Géospatial : Évaluation de l'Architecture RAG Hybride (LLM + Tool-Use) - Phase 4

Cette phase du projet a pour objectif d'implémenter et d'évaluer une **Architecture RAG Hybride (Router)**, en mesurant l'apport du calcul spatial précis (**Tool-Use**) pour répondre aux requêtes géospatiales, comparativement aux approches purement textuelles (LLM Seul et RAG Texte Seul).

---

##  Le Problème de la Précision Géospatiale

Les phases précédentes ont montré que les LLMs seuls échouent massivement sur les calculs spatiaux précis (distance, direction, proximité). La solution implémentée ici est de transformer le LLM en **Agent-Routeur** capable de déléguer ces tâches au module externe spécialisé.

---

##  Le Module Spatial (Tool-Use)

Le **Module Spatial** est un ensemble de fonctions Python basées sur des bibliothèques de géodésie (`geopy`) pour garantir une **vérité numérique absolue** sur les calculs. Il opère sur une base de données de 20 villes françaises.

| Fonction Spatiale | Description | Précision Garantie |
| :--- | :--- | :--- |
| `distance_km` | Calcule la distance géodésique (au centième près) entre deux villes. | Kilomètres |
| `direction_cardinale_calc` | Convertit l'azimut entre deux villes en une direction cardinale (N, SE, O, etc.). | Précision angulaire |
| `cities_within_radius` | Liste les villes se trouvant dans un rayon spécifié autour d'une ville centrale. | Calcul séquentiel + Filtrage |
| `k_nearest_neighbors` | Détermine les `k` villes les plus proches d'une ville centrale. | Calcul séquentiel + Tri |

---

## 📈 Méthodologie et Corpus de Test

Le benchmark a été réalisé sur un **corpus de 50 questions Gold Standard** englobant tous les types de requêtes spatiales.

| Catégorie | Nombre de Questions |
| :--- | :--- |
| Distance | 20 |
| Direction (Cardinal) | 20 |
| Proximité (Rayon / KNN) | 10 |
| **Total** | 50 |

**Trois architectures ont été simulées et évaluées :**

* **LLM Seul (Baseline) :** Tentative de réponse sans contexte factuel.
* **RAG Texte Seul :** Utilise un contexte textuel (coordonnées, population) mais n'a pas accès à un outil de calcul.
* **RAG Hybride (Router) :** Le LLM identifie la nature spatiale de la requête et la délègue à l'outil spatial pour un calcul précis. (Simulation d'un routeur parfait).

---

##  Résultats Clés : L'Apport du Tool-Use

L'intégration du module de calcul a transformé la performance sur les tâches spatiales, validant l'architecture hybride.

### Comparaison des Métriques de Précision

| Métrique | LLM Seul (Baseline) | RAG Texte Seul | **RAG Hybride (Router)** |
| :--- | :--- | :--- | :--- |
| Erreur Moyenne de Distance (km) | 289.48 | 337.12 | **0.00** |
| Accuracy Cardinale | 80.00% | 85.00% | **100.00%** |
| Accuracy Générale (50 Q) | 32.00% | 38.00% | **80.00%** |

### Impact Quantifié sur la Précision

| Mesure | Résultat |
| :--- | :--- |
| Réduction de l'Erreur de Distance (vs RAG Texte Seul) | **100%** |
| Amélioration de l'Accuracy Générale (vs RAG Texte Seul) | **+42.00 points de pourcentage** |
| Amélioration Relative (vs RAG Texte Seul) | **+110.53%** |

---

##  Conclusion Finale

Cette phase démontre que pour les tâches critiques nécessitant des calculs précis basés sur des données factuelles (comme la géolocalisation) :

* L'approche **RAG Hybride (LLM + Tool-Use)** est non seulement supérieure, mais est l'**unique solution viable** pour atteindre une **précision absolue et une vérité numérique irréfutable**.
* Le LLM reprend son rôle idéal de **raisonneur et de générateur de texte**, en s'appuyant sur l'outil spécialisé pour l'exactitude des données.
