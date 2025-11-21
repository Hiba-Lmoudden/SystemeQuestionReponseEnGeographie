# SystemeQuestionReponseEnGeographie

Structure et Arborescence

SystemeQuestionRepenseEnGeographie/  
│  
├── data/  
│   ├── raw/                  # Le CSV Kaggle origina  
│   ├── benchmark_200q.json   # LE fichier sacré (Etu 1)  
│   ├── corpus.json           # Les textes Wikipédia (Etu 2)  
│   └── cities_fr.geojson     # Coordonnées Géo (Etu 4)  
│  
├── models/  
│   └── faiss_index/          # Dossier pour l'index vectoriel (Etu 2)  
│  
├── modules/  
│   ├── __init__.py  
│   ├── metrics.py            # Etu 1 (Exact Match, BERTScore)  
│   ├── retrieval.py          # Etu 2 (FAISS logic)  
│   ├── generation.py         # Etu 3 (Prompts, Mistral API)  
│   └── spatial.py            # Etu 4 (Calcul distance)  
│  
├── evaluation/  
│   └── results_endtoend.csv  # Résultat final  
│  
├── app.py                    # Dashboard Streamlit (Etu 5)  
├── main_benchmark.py         # Script qui lance tout (Etu 5)  
└── requirements.txt          # Liste des librairies  
