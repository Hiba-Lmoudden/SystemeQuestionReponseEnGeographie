<h1>GeoR2LLMs : Système de Questions-Réponses Géographiques Open-Source</h1>

Ce projet explore la conception d'un système de questions-réponses (QA) géographique performant, 100% open-source, en comparant les approches LLM "Vanilla", RAG (Retrieval-Augmented Generation) et RAG Hybride (avec outils spatiaux).

<h2>Structure du Projet</h2>

Le projet est organisé en 5 phases expérimentales (Notebooks) et une phase de synthèse finale..

├── data/                       # Datasets bruts et fichiers intermédiaires  
├── notebook1_Etu1/             # Phase 1 : Évaluation Multi-Modèles  
├── notebook2_Etu2/             # Phase 2 : Retrieval & Embeddings  
├── notebook3_Etu3/             # Phase 3 : Optimisation Génération (Prompting)  
├── notebook4_Etu4/             # Phase 4 : Modules Spatiaux & Hybridation  
├── notebook5_Etu5/             # Phase 5 : Benchmark Final & Dashboard  
├── phase6/                     # Rapport Final  
└── README.md                   # Ce fichier  

<h2>PHASE 1 : Évaluation Multi-Modèles (Notebook 1)</h2>

**Objectif :** Établir une baseline en comparant 3 LLMs gratuits sur leur capacité intrinsèque ("zéro-shot") à répondre à des questions géographiques.

<h3>Étape 1 : Préparation Dataset</h3>

- [x] Analyse du dataset Kaggle geography-question-answer-data.
- [x] Création d'un benchmark équilibré de 100 questions (25 par type).
- [x] Classification : Factuel Simple, Factuel Numérique, Spatiale Distance, Spatiale Direction.
- [x] Sauvegarde : benchmark_100q.json.

<h3>Étape 2 : Configuration</h3> 

- Modèles Open-SourceModèles testés (quantifiés 4-bit) :

  - Mistral-7B-Instruct-v0.
  - 2Gemma-7B-it.
  - Llama-2-7B-Chat-hf.

- Configuration technique : transformers, bitsandbytes, GPU T4 (Colab).

<h3>Étape 3 & 4 : Métriques et Benchmark</h3>

- Implémentation de 5 métriques : Exact Match, F1-Score, Directional Accuracy, Numerical Accuracy, Hallucination Rate.
- Exécution du benchmark sur les 3 modèles.

<h3>Livrables (notebook1_Etu1/)</h3>

- 01_LLM_Evaluation.ipynb
- benchmark_100q.json, results_llm_comparison.csv, summary_models.csvmetrics.py
- Graphiques : fig1_barres.png, fig2_heatmap.png, fig3_radar.pngsynthese_notebook1.pdf

<h2>PHASE 2 : Retrieval Augmented Generation (Notebook 2)</h2>

**Objectif :** Construire et évaluer la brique de récupération d'information (Retrieval) avec des outils gratuits.

<h3>Étape 1 : Corpus Wikipedia</h3>

- [x] Scraping de 40 articles Wikipédia FR (Villes, Régions, Fleuves, Montagnes).
- [x] Chunking : Test de tailles (256, 512, 1024 tokens). Retenu : 512 chars.
- [x] Sauvegarde : corpus_chunks_512.json.

<h3>Étape 2 : Embeddings & Indexation</h3>

- Modèles testés :
    - all-MiniLM-L6-v2 (Baseline)
    - all-mpnet-base-v2paraphrase-multilingual-mpnet
    - TF-IDF (Baseline classique)
- Création d'index FAISS (CPU).

<h3>Étape 3 & 4 : Évaluation Retrieval</h3>

- Création de 50 questions de test avec documents "gold".
- Mesure des métriques IR : Hit Rate@K, MRR, Precision@K, Recall@K.

<h3>Livrables (notebook2_Etu2/)</h3>

- 02_Retrieval_Comparison.ipynb
- corpus_wikipedia_fr.json, corpus_chunks_512.json, questions_retrieval_50.json
- Index FAISS (.faiss) et résultats (results_retrieval.csv)
- Graphiques de performance (fig1_hitrate.png...)
- synthese_notebook2.pdf

<h2>PHASE 3 : Optimisation Génération (Notebook 3)</h2>

**Objectif :** Améliorer la qualité des réponses générées via le Prompt Engineering et la curation de contexte.

<h3>Étape 1 : Pipeline RAG Basique</h3>

- Intégration : Corpus (N2) + Index MPNet + Mistral-7B (N1).

<h3>Étape 2 : Stratégies Prompting</h3>

- Test de 5 templates : Simple, Constrained, Chain-of-Thought (CoT), Few-Shot, Structured.
- Évaluation avec RAGAS (Faithfulness, Answer Relevancy).

<h3>Étape 3 & 4 : Curation et Comparaison</h3>

- Techniques de curation : Full context vs Reranking vs Compression.
- Comparaison finale : LLM Seul vs RAG Naive vs RAG Advanced.

<h3>Livrables (notebook3_Etu3/)</h3>

- 03_Generation_RAG.ipynb
- Résultats CSV : results_prompting.csv, results_curation.csv, results_rag_vs_norag.csv
- Visualisations RAGAS (fig1_prompts.png...)
- synthese_notebook3.pdf

<h2>PHASE 4 : Modules Spatiaux (Notebook 4)</h2>

**Objectif :** Combler les lacunes des LLMs sur les calculs spatiaux (distances, directions) par une approche déterministe.

<h3>Étape 1 & 2 : Base et Fonctions</h3>

- Création de france_cities.geojson (20 villes).
- Développement de spatial_module.py : distance_km, direction_cardinale, cities_within_radius, etc.

<h3>Étape 3 : Questions Spatiales</h3>

- Création de 50 questions spécifiques (Distance, Direction, Proximité) avec réponses calculées ("Gold").

<h3>Étape 4 : Comparaison Architectures</h3>

- Test de 3 architectures : LLM Seul vs RAG Texte vs RAG Hybride (avec outil).
- Métriques : Distance Error (km), Cardinal Accuracy.

<h3>Livrables (notebook4_Etu4/)</h3>

- 04_Spatial_Modules.ipynb
- france_cities.geojson, spatial_module.py, questions_spatiales_50.json
- results_architectures.csv
- Carte interactive (fig3_carte_interactive.html) et graphiques d'erreur.
- synthese_notebook4.pdf

<h2>PHASE 5 : Benchmark Final (Notebook 5)</h2>

**Objectif :** Intégration finale, benchmark global "End-to-End" et Dashboard de visualisation.

<h3>Étape 1 à 3 : Intégration et Benchmark</h3>

- Fusion des datasets (200 questions au total).
- Définition de 5 configurations (de LLM seul à RAG Hybride).
- Exécution du benchmark complet avec gestion mémoire stricte.

<h3>Étape 4 : Dashboard</h3>

- Développement d'une application Streamlit (dashboard.py) pour visualiser les résultats, explorer les questions et comparer les modèles.

<h3>Livrables (notebook5_Etu5/)</h3>

- 05_Benchmark_Final.ipynb
- dashboard.py et requirements.txt
- benchmark_final_200q.json, results_endtoend.csv
- summary_configs.csv et visualisations globales.
- synthese_notebook5.pdf

<h2>PHASE 6 : Rapport Final</h2>

**Objectif :** Synthétiser l'ensemble du projet dans un document académique et technique complet.

- ContenuIntroduction : Contexte et objectifs Open-Source.
- Méthodologie : Datasets, Stack technique.
- Résultats par composante : Synthèses des Phases 1 à 5.
- Analyse Comparative : Trade-offs Latence/Précision.
- Recommandations : Architecture Hybride optimale.
- Conclusion et Perspectives.

<h3>Livrable</h3>

- rapport_experimental_GoR2LLMs.pdf

<h2>Installation et Utilisation</h2>

1. Cloner le dépôt :  
git clone [https://github.com/votre-repo/GeoR2LLMs.git](https://github.com/votre-repo/GeoR2LLMs.git)  
cd GeoR2LLMs

2. Installer les dépendances globales :  
pip install -r notebook5_Etu5/requirements.txt

3. Lancer le Dashboard (Phase 5) :  
cd notebook5_Etu5  
streamlit run dashboard.py  

<h2>Auteurs</h2>

- Hiba l'MOUDDEN (Notebook 1)
- Osama BAAZZI (Notebook 2)
- Mohamed DIALLO (Notebook 3)
- Ousama BOUTEZROUT (Notebook 4)
- Feras MAKHLOUF (Notebook 5)
