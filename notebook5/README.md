# Integration Complet

Intégration complète des résultats des notebooks 1, 2 et 3 du projet GeoQA avec dashboard interactif et analyse comparative.

## Qu'est-ce que c'est ?

**Notebook 5** agrège les résultats de trois notebooks d'évaluation :

- **Notebook 1** : Évaluation de 3 LLMs (Mistral-7B, Gemma-7B, Llama-2-7B) sur 100 questions géographiques
- **Notebook 2** : Évaluation du Retrieval avec 4 embeddings (miniLM, mpnet, e5, tfidf)
- **Notebook 3** : Optimisation RAG avec métriques RAGAS (Faithfulness, Answer Relevancy)

## Résultats Clés

| Métrique | Notebook 1 (LLM seul) | Notebook 3 (RAG) | Amélioration |
|----------|----------------------|------------------|-------------|
| **Accuracy** | 42.3% | 55.1% | **+12.8 pts (30%)** |
| **Meilleur modèle** | Mistral-7B (43%) | - | - |
| **Questions** | 100 | 78 | - |
| **Retrieval Hit Rate** | - | 97.5% | - |

### Observations

- RAG améliore de 30% l'accuracy par rapport aux LLMs seuls
- Retrieval excellent : >95% Hit Rate
- LLMs faibles sur spatial : Distance/Direction <20%
- LLMs bons sur factuel simple : >88% accuracy

## Quick Start

### Lancer le Dashboard

```bash
cd ~/notebook5-G
streamlit run dashboard.py
```

### Pages du Dashboard

1. **Vue d'ensemble** : KPIs et graphiques synthétiques
2. **Notebook 1 - LLMs** : Performance par modèle, heatmap catégories, explorer questions
3. **Notebook 2 - Retrieval** : Hit Rate, Precision, Recall, détails configurations
4. **Notebook 3 - RAG** : Performance par prompt/curation, métriques RAGAS

## Données

### Notebook 1 - LLMs

- **Modèles** : Mistral-7B, Gemma-7B, Llama-2-7B
- **Questions** : 100 géographiques (4 catégories × 25)
- **Métriques** : Exact Match, F1-Score, latency, hallucination
- **Fichier** : `results_llm_comparison.csv`

### Notebook 2 - Retrieval

- **Embeddings** : miniLM, mpnet, e5, tfidf
- **Configurations** : 4 embeddings × 2 corpus sizes × 4 top_k = 32 résultats
- **Métriques** : Hit Rate, Precision, Recall, MRR
- **Fichier** : `results_retrieval.csv`

### Notebook 3 - RAG

- **Prompts** : Simple, Constrained, Chain-of-Thought
- **Curation** : Naive, Reranking
- **Configurations** : Multiple combinations = 78 résultats
- **Métriques** : Exact Match, F1, Faithfulness, Answer Relevancy
- **Fichier** : `results_complete.csv`

## Exploration Détaillée

### Performance par Catégorie (N1)

```
Factuelle Simple : 88-92% (excellent)
Factuelle Numérique : 12-28% (faible)
Spatiale Distance : 12-16% (critique)
Spatiale Direction : 20-32% (critique)
```

### Performance par Prompt (N3)

```
Simple : 56% exact_match, 18% F1
Constrained : 53% exact_match, 24% F1
Chain-of-Thought : 53% exact_match, 2% F1
```

### Performance par Curation (N3)

```
Naive : 52% exact_match, 48% faithfulness
Reranking : 55% exact_match, 50% faithfulness
```

## Comparaison LLM vs RAG

```
LLM seul (N1)     : 42.3%
RAG Optimisé (N3) : 55.1%
─────────────────────────
Gain total        : +12.8 points (30% relatif)
```

## Technologies

- **Python 3.11**
- **Streamlit** : Dashboard interactif
- **Pandas** : Manipulation données
- **Plotly** : Visualisations

## Validation

Utiliser `validation_schema.py` pour valider les données :

```bash
python3 validation_schema.py
```

Vérifie :
- Structure JSON/CSV correcte
- Doublons d'IDs
- Plages et formats corrects
- Statistiques par catégorie

## Recommandations

1. **Adopter RAG** : +30% amélioration justifie l'implémentation
2. **Améliorer retrieval** : Déjà excellent (97.5%), peu de marge
3. **Optimiser prompting** : Tester plus de variantes
4. **Cibler questions difficiles** : Développer stratégies pour spatial/numérique
5. **Considérer latence** : Trade-off accuracy vs temps de réponse

## Mise à Jour des Données

Pour utiliser vos propres données :

1. Remplacer les CSV :
   - `results_llm_comparison.csv`
   - `results_retrieval.csv`
   - `results_complete.csv`

2. Lancer le dashboard :
   ```bash
   streamlit run dashboard.py
   ```

3. Les données sont chargées automatiquement via `@st.cache_data`
