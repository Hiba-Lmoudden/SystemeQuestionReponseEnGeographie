<h1>Geo-Bench : Évaluation des LLMs sur la Géographie (Phase 1)</h1>

Ce projet s'inscrit dans le cadre du module GeoR2LLMs (Master 2 IA). L'objectif de cette première phase est d'évaluer les capacités intrinsèques des modèles de langage (LLMs) open-source sur des tâches de géographie, afin de démontrer leurs limites et de justifier l'approche RAG (Retrieval-Augmented Generation).

<h2>Structure du Projet</h2>

L'arborescence du projet est organisée comme suit :

notebook1/  
├── data/                   # Données du benchmark  
│   └── benchmark_100q.json # Dataset Gold Standard (100 questions)  
├── graph/                  # Visualisations générées  
│   ├── fig1_latency.png    # Comparaison des vitesses  
│   ├── fig2_heatmap.png    # Performance par catégorie  
│   └── fig3_radar.png      # Profil de compétences  
├── tabresults/             # Résultats bruts  
│   ├── results_llm_comparison.csv # Logs détaillés (300 lignes)  
│   └── summary_models.csv         # Moyennes par modèle  
├── rapport/                # Rapport final PDF & LaTeX  
│   ├── main.tex  
│   ├── rapportNotebook1.pdf  
│   └── Ressources/  
├── LLM_Evaluation.ipynb    # Notebook principal (Code)  
├── metrics.py              # Module de calcul des scores (F1, EM, Tolérance)  
└── README.md               # Ce fichier  


<h2>Modèles Évalués</h2>

Nous avons testé 3 modèles quantifiés en 4-bit sur un environnement Google Colab (GPU T4) :

- Mistral-7B-Instruct-v0.2 (Mistral AI)

- Gemma-7B-it (Google)

- Llama-2-7B-Chat (Meta)

<h2>Méthodologie du Benchmark</h2>

Le dataset benchmark_100q.json est équilibré sur 4 catégories de 25 questions :

- Factuelle Simple : Capitales, Lieux ("Where is Paris?")

- Factuelle Numérique : Populaton, Altitude ("Population of Lyon?")

- Spatiale Distance : Estimation km ("Distance Paris-Marseille?")

- Spatiale Direction : Relations cardinales ("Direction of Bordeaux to Toulouse?")

Métriques Utilisées (metrics.py)

- **Exact Match (EM) :** Pour le factuel.

- **Numerical Accuracy :** Avec tolérance de ±10%.

- **Directional Accuracy :** Détection de mots-clés (North, South-West...).

- **Hallucination Rate :** Taux de réponses fausses mais confiantes.

<h2>Résultats Clés</h2>

Modèle      Global Success    Hallucination    Rate  
Mistral-7B  0.65	      0.35	       3.95  
Llama-2-7B  0.61	      0.39	       2.78  
Gemma-7B    0.52	      0.48   	       2.62  

**Observations :**

Les modèles excellent sur le Factuel Simple (EM > 40%).

Les modèles échouent massivement sur le Spatial (Distance/Direction < 20%).

Conclusion : Les LLMs seuls ne suffisent pas pour la géographie précise.

**Remarque :** Lancer le Notebook LLM_Evaluation.ipynb sur GPU.


