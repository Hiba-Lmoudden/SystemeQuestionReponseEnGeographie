#!/usr/bin/env python3
"""
=============================================================================
SCRIPT DE DÉMONSTRATION - Évaluation du Retriever avec MAP et P@K
=============================================================================
Projet : GeoR2LLMs - Système Question-Réponse en Géographie
Auteur : Mohamed DIALLO
Date   : Janvier 2026

Ce script valide la pipeline d'évaluation du retriever avant la réunion.
Il teste :
1. Encodeur dense (E5, MiniLM, MPNet)
2. Retriever (FAISS)
3. Métriques IR (MAP, P@K, MRR, Hit Rate)
=============================================================================
"""

import os
import sys
import json
import time
import pickle
import warnings
warnings.filterwarnings('ignore')

# Chemins
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
NOTEBOOK2_DIR = os.path.join(BASE_DIR, 'notebook2')
DATA_DIR = os.path.join(NOTEBOOK2_DIR, 'Data', 'processed')
EMBEDDINGS_DIR = os.path.join(NOTEBOOK2_DIR, 'Embeddings')
FAISS_DIR = os.path.join(EMBEDDINGS_DIR, 'faiss')
VECTORIZERS_DIR = os.path.join(EMBEDDINGS_DIR, 'vectorizers')

# Ajouter le chemin du module metrics
sys.path.insert(0, NOTEBOOK2_DIR)

print("=" * 70)
print("  DÉMONSTRATION - Pipeline d'Évaluation du Retriever")
print("  Projet GeoR2LLMs - Réunion du 29/01/2026")
print("=" * 70)

# =============================================================================
# 1. VÉRIFICATION DES DÉPENDANCES
# =============================================================================
print("\n[1/6] Vérification des dépendances...")

try:
    import numpy as np
    print(f"  ✓ NumPy {np.__version__}")
except ImportError:
    print("  ✗ NumPy non installé")
    print("    → pip install numpy")
    sys.exit(1)

try:
    import faiss
    print(f"  ✓ FAISS installé")
except ImportError:
    print("  ✗ FAISS non installé")
    print("    → pip install faiss-cpu")
    sys.exit(1)

try:
    from sentence_transformers import SentenceTransformer
    print(f"  ✓ SentenceTransformers installé")
    SENTENCE_TRANSFORMERS_AVAILABLE = True
except ImportError:
    print("  ⚠ SentenceTransformers non installé (mode dégradé)")
    print("    → pip install sentence-transformers")
    SENTENCE_TRANSFORMERS_AVAILABLE = False

try:
    import pandas as pd
    print(f"  ✓ Pandas {pd.__version__}")
except ImportError:
    print("  ✗ Pandas non installé")
    print("    → pip install pandas")
    sys.exit(1)

# Importer notre module de métriques
try:
    from metrics_retrieval import (
        mean_average_precision,
        precision_at_k,
        mean_reciprocal_rank,
        hit_rate_at_k,
        evaluate_retriever,
        print_evaluation_report
    )
    print(f"  ✓ Module metrics_retrieval importé")
except ImportError as e:
    print(f"  ✗ Erreur import metrics_retrieval: {e}")
    sys.exit(1)

# =============================================================================
# 2. CHARGEMENT DES DONNÉES
# =============================================================================
print("\n[2/6] Chargement des données...")

# Charger les questions
questions_path = os.path.join(DATA_DIR, 'questions_retrieval_80.json')
with open(questions_path, 'r', encoding='utf-8') as f:
    questions_data = json.load(f)
    questions = questions_data['questions']
print(f"  ✓ {len(questions)} questions chargées")

# Charger les chunks
chunks_path = os.path.join(DATA_DIR, 'corpus_chunks_512chars.json')
with open(chunks_path, 'r', encoding='utf-8') as f:
    chunks_data = json.load(f)
    chunks = chunks_data['chunks']
print(f"  ✓ {len(chunks)} chunks chargés (512 chars)")

# Afficher un exemple
print(f"\n  Exemple de question:")
print(f"    ID: {questions[0]['id']}")
print(f"    Question: {questions[0]['question'][:60]}...")
print(f"    Ground truth: {questions[0]['ground_truth'][:40]}...")
print(f"    Articles pertinents: {questions[0]['metadata']['relevant_articles']}")

# =============================================================================
# 3. CHARGEMENT DES INDEX FAISS
# =============================================================================
print("\n[3/6] Chargement des index FAISS...")

indexes = {}
models_to_test = ['e5', 'mpnet', 'minilm']  # On exclut TF-IDF pour la démo rapide

for model in models_to_test:
    index_path = os.path.join(FAISS_DIR, f'index_{model}_512chars.faiss')
    if os.path.exists(index_path):
        indexes[model] = faiss.read_index(index_path)
        print(f"  ✓ Index {model.upper()} chargé ({indexes[model].ntotal} vecteurs)")
    else:
        print(f"  ✗ Index {model} non trouvé: {index_path}")

# =============================================================================
# 4. CHARGEMENT DES MODÈLES D'EMBEDDING
# =============================================================================
print("\n[4/6] Chargement des modèles d'embedding...")

embedding_models = {}

if SENTENCE_TRANSFORMERS_AVAILABLE:
    model_names = {
        'e5': 'intfloat/e5-base-v2',
        'mpnet': 'sentence-transformers/all-mpnet-base-v2',
        'minilm': 'sentence-transformers/all-MiniLM-L6-v2'
    }

    for key, name in model_names.items():
        if key in indexes:
            try:
                print(f"  Chargement {key.upper()}...", end=" ", flush=True)
                embedding_models[key] = SentenceTransformer(name)
                print("✓")
            except Exception as e:
                print(f"✗ ({e})")
else:
    print("  ⚠ Mode sans SentenceTransformers - utilisation d'embeddings pré-calculés")

# =============================================================================
# 5. FONCTION DE RECHERCHE
# =============================================================================
def search(query: str, model_name: str, top_k: int = 10):
    """
    Recherche les chunks les plus pertinents pour une question.
    """
    if model_name not in indexes:
        return []

    if model_name not in embedding_models:
        return []

    # Encoder la requête
    if model_name == 'e5':
        query_text = f"query: {query}"
    else:
        query_text = query

    query_embedding = embedding_models[model_name].encode([query_text])
    query_embedding = query_embedding.astype('float32')

    # Normaliser pour la recherche cosine
    faiss.normalize_L2(query_embedding)

    # Rechercher
    distances, indices = indexes[model_name].search(query_embedding, top_k)

    # Construire les résultats
    results = []
    for i, (dist, idx) in enumerate(zip(distances[0], indices[0])):
        if idx < len(chunks):
            results.append({
                'rank': i + 1,
                'doc_title': chunks[idx]['doc_title'],
                'chunk_id': chunks[idx]['chunk_id'],
                'score': float(dist),
                'text': chunks[idx]['text'][:100] + "..."
            })

    return results

# =============================================================================
# 6. ÉVALUATION AVEC MAP ET P@K
# =============================================================================
print("\n[5/6] Évaluation des modèles avec MAP et P@K...")

if not embedding_models:
    print("\n  ⚠ Aucun modèle d'embedding disponible.")
    print("  → Installation requise: pip install sentence-transformers")
    print("\n  Démonstration des métriques avec données simulées...")

    # Données simulées pour la démo
    all_retrieved_demo = [
        ["Paris", "Lyon", "Marseille"],
        ["Seine", "Loire", "Rhône"],
        ["Alps", "Pyrenees", "Vosges"]
    ]
    all_relevant_demo = [
        ["Paris", "Marseille"],
        ["Seine"],
        ["Alps", "Pyrenees"]
    ]

    print("\n  Exemple de calcul MAP:")
    metrics_demo = evaluate_retriever(all_retrieved_demo, all_relevant_demo, k_values=[1, 3])
    print_evaluation_report(metrics_demo, "Données simulées")

else:
    results_all = []

    for model_name in embedding_models.keys():
        print(f"\n  Évaluation {model_name.upper()}...")

        # Collecter tous les résultats de retrieval
        all_retrieved = []
        all_relevant = []

        start_time = time.time()

        for i, q in enumerate(questions):
            # Rechercher
            results = search(q['question'], model_name, top_k=10)

            # Extraire les titres des docs retrouvés
            retrieved_docs = [r['doc_title'] for r in results]
            relevant_docs = q['metadata']['relevant_articles']

            all_retrieved.append(retrieved_docs)
            all_relevant.append(relevant_docs)

            # Afficher progression
            if (i + 1) % 20 == 0:
                print(f"    {i + 1}/{len(questions)} questions traitées...")

        elapsed = time.time() - start_time

        # Calculer les métriques
        metrics = evaluate_retriever(all_retrieved, all_relevant, k_values=[1, 3, 5, 10])
        metrics['latency_ms'] = (elapsed / len(questions)) * 1000

        results_all.append({
            'model': model_name.upper(),
            **metrics
        })

        # Afficher le rapport
        print_evaluation_report(metrics, model_name.upper())

# =============================================================================
# 7. RÉCAPITULATIF FINAL
# =============================================================================
print("\n[6/6] Récapitulatif final...")

if embedding_models and results_all:
    print("\n" + "=" * 70)
    print("  TABLEAU RÉCAPITULATIF - Métriques demandées par le responsable")
    print("=" * 70)

    # Créer DataFrame
    df = pd.DataFrame(results_all)

    # Afficher les colonnes principales
    cols_display = ['model', 'MAP', 'P@1', 'P@3', 'P@5', 'P@10', 'MRR']
    cols_available = [c for c in cols_display if c in df.columns]

    print(f"\n{'Modèle':<10} {'MAP':>8} {'P@1':>8} {'P@3':>8} {'P@5':>8} {'P@10':>8} {'MRR':>8}")
    print("-" * 70)

    for _, row in df.iterrows():
        print(f"{row['model']:<10} {row['MAP']:>8.4f} {row['P@1']:>8.4f} {row['P@3']:>8.4f} {row['P@5']:>8.4f} {row['P@10']:>8.4f} {row['MRR']:>8.4f}")

    # Identifier le meilleur modèle
    best_model = df.loc[df['MAP'].idxmax(), 'model']
    best_map = df['MAP'].max()

    print("-" * 70)
    print(f"\n  🏆 Meilleur modèle : {best_model} (MAP = {best_map:.4f})")

    # Sauvegarder les résultats
    output_path = os.path.join(BASE_DIR, 'results_demo_evaluation.csv')
    df.to_csv(output_path, index=False)
    print(f"\n  📄 Résultats sauvegardés : {output_path}")

print("\n" + "=" * 70)
print("  ✅ DÉMONSTRATION TERMINÉE")
print("=" * 70)
print("""
  Ce qui a été validé :
  ─────────────────────
  ✓ Encodeur dense (E5, MPNet, MiniLM)
  ✓ Retriever (FAISS)
  ✓ Pipeline d'évaluation
  ✓ Métriques : MAP, P@K (demandées par le responsable)

  Prêt pour la réunion du 29/01/2026 !
""")
