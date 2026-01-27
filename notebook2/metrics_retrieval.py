# =============================================================================
# MODULE DE MÉTRIQUES POUR L'ÉVALUATION DU RETRIEVER (IR)
# Ce module contient les fonctions pour évaluer la qualité de la recherche
# d'information : MAP, P@K, MRR, Hit Rate@K
# =============================================================================

import numpy as np
from typing import List, Dict, Any, Union


def precision_at_k(retrieved_docs: List[str], relevant_docs: List[str], k: int) -> float:
    """
    Calcule la Precision@K (P@K).

    Mesure la proportion de documents pertinents parmi les K premiers résultats.

    Formule : P@K = |docs pertinents dans top-K| / K

    Args:
        retrieved_docs: Liste ordonnée des IDs de documents retrouvés
        relevant_docs: Liste des IDs de documents pertinents (ground truth)
        k: Nombre de documents à considérer

    Returns:
        float: Score entre 0.0 et 1.0

    Exemple:
        >>> retrieved = ["doc1", "doc3", "doc2", "doc5", "doc4"]
        >>> relevant = ["doc1", "doc2"]
        >>> precision_at_k(retrieved, relevant, k=3)
        0.6667  # 2 docs pertinents (doc1, doc2) sur 3
    """
    if k <= 0:
        return 0.0

    # On ne considère que les K premiers documents
    top_k = retrieved_docs[:k]

    # Compte combien sont pertinents
    relevant_in_top_k = sum(1 for doc in top_k if doc in relevant_docs)

    return relevant_in_top_k / k


def average_precision(retrieved_docs: List[str], relevant_docs: List[str]) -> float:
    """
    Calcule l'Average Precision (AP) pour une seule requête.

    L'AP est la moyenne des précisions calculées à chaque position où
    un document pertinent est trouvé.

    Formule : AP = (1/|R|) * Σ(P@k * rel(k))
    où R = ensemble des documents pertinents
       rel(k) = 1 si le doc à la position k est pertinent, 0 sinon

    Args:
        retrieved_docs: Liste ordonnée des IDs de documents retrouvés
        relevant_docs: Liste des IDs de documents pertinents (ground truth)

    Returns:
        float: Score entre 0.0 et 1.0

    Exemple:
        >>> retrieved = ["doc1", "doc3", "doc2", "doc5"]
        >>> relevant = ["doc1", "doc2"]
        >>> average_precision(retrieved, relevant)
        0.8333  # (1/2) * (1/1 + 2/3) = (1 + 0.667) / 2
    """
    if not relevant_docs:
        return 0.0

    relevant_set = set(relevant_docs)
    num_relevant = len(relevant_set)

    sum_precision = 0.0
    num_hits = 0

    for k, doc in enumerate(retrieved_docs, start=1):
        if doc in relevant_set:
            num_hits += 1
            # Précision à cette position
            precision_at_this_k = num_hits / k
            sum_precision += precision_at_this_k

    # Moyenne sur le nombre de documents pertinents
    return sum_precision / num_relevant


def mean_average_precision(
    all_retrieved: List[List[str]],
    all_relevant: List[List[str]]
) -> float:
    """
    Calcule le Mean Average Precision (MAP) sur un ensemble de requêtes.

    Le MAP est la moyenne des AP sur toutes les requêtes.
    C'est LA métrique standard pour évaluer un système de recherche.

    Formule : MAP = (1/Q) * Σ AP(q) pour chaque requête q

    Args:
        all_retrieved: Liste de listes, chaque sous-liste contient les docs
                      retrouvés pour une requête (ordonnés par score)
        all_relevant: Liste de listes, chaque sous-liste contient les docs
                     pertinents pour la requête correspondante

    Returns:
        float: Score MAP entre 0.0 et 1.0

    Exemple:
        >>> retrieved_q1 = ["d1", "d3", "d2"]  # Pour requête 1
        >>> retrieved_q2 = ["d5", "d4", "d6"]  # Pour requête 2
        >>> relevant_q1 = ["d1", "d2"]
        >>> relevant_q2 = ["d4"]
        >>> mean_average_precision([retrieved_q1, retrieved_q2],
        ...                        [relevant_q1, relevant_q2])
    """
    if not all_retrieved or not all_relevant:
        return 0.0

    if len(all_retrieved) != len(all_relevant):
        raise ValueError("Le nombre de requêtes doit correspondre entre retrieved et relevant")

    ap_scores = []
    for retrieved, relevant in zip(all_retrieved, all_relevant):
        ap = average_precision(retrieved, relevant)
        ap_scores.append(ap)

    return np.mean(ap_scores)


def reciprocal_rank(retrieved_docs: List[str], relevant_docs: List[str]) -> float:
    """
    Calcule le Reciprocal Rank (RR) pour une seule requête.

    Le RR est l'inverse du rang du premier document pertinent trouvé.

    Formule : RR = 1 / rang_premier_doc_pertinent

    Args:
        retrieved_docs: Liste ordonnée des documents retrouvés
        relevant_docs: Liste des documents pertinents

    Returns:
        float: Score entre 0.0 et 1.0 (0 si aucun doc pertinent trouvé)

    Exemple:
        >>> retrieved = ["doc3", "doc1", "doc2"]
        >>> relevant = ["doc1", "doc2"]
        >>> reciprocal_rank(retrieved, relevant)
        0.5  # Premier pertinent (doc1) en position 2 -> 1/2
    """
    relevant_set = set(relevant_docs)

    for rank, doc in enumerate(retrieved_docs, start=1):
        if doc in relevant_set:
            return 1.0 / rank

    return 0.0


def mean_reciprocal_rank(
    all_retrieved: List[List[str]],
    all_relevant: List[List[str]]
) -> float:
    """
    Calcule le Mean Reciprocal Rank (MRR) sur un ensemble de requêtes.

    Formule : MRR = (1/Q) * Σ RR(q)

    Args:
        all_retrieved: Liste des docs retrouvés pour chaque requête
        all_relevant: Liste des docs pertinents pour chaque requête

    Returns:
        float: Score MRR entre 0.0 et 1.0
    """
    if len(all_retrieved) != len(all_relevant):
        raise ValueError("Le nombre de requêtes doit correspondre")

    rr_scores = []
    for retrieved, relevant in zip(all_retrieved, all_relevant):
        rr = reciprocal_rank(retrieved, relevant)
        rr_scores.append(rr)

    return np.mean(rr_scores)


def hit_rate_at_k(
    all_retrieved: List[List[str]],
    all_relevant: List[List[str]],
    k: int
) -> float:
    """
    Calcule le Hit Rate@K (aussi appelé Recall@K binaire).

    Mesure le pourcentage de requêtes pour lesquelles au moins un document
    pertinent apparaît dans les K premiers résultats.

    Formule : HR@K = |requêtes avec au moins 1 hit dans top-K| / |requêtes|

    Args:
        all_retrieved: Liste des docs retrouvés pour chaque requête
        all_relevant: Liste des docs pertinents pour chaque requête
        k: Nombre de documents à considérer

    Returns:
        float: Score entre 0.0 et 1.0
    """
    if not all_retrieved:
        return 0.0

    hits = 0
    for retrieved, relevant in zip(all_retrieved, all_relevant):
        top_k = retrieved[:k]
        relevant_set = set(relevant)

        # Y a-t-il au moins un doc pertinent dans le top-K ?
        if any(doc in relevant_set for doc in top_k):
            hits += 1

    return hits / len(all_retrieved)


def recall_at_k(retrieved_docs: List[str], relevant_docs: List[str], k: int) -> float:
    """
    Calcule le Recall@K pour une requête.

    Mesure la proportion de documents pertinents retrouvés dans les K premiers.

    Formule : R@K = |docs pertinents dans top-K| / |tous les docs pertinents|

    Args:
        retrieved_docs: Liste ordonnée des documents retrouvés
        relevant_docs: Liste des documents pertinents
        k: Nombre de documents à considérer

    Returns:
        float: Score entre 0.0 et 1.0
    """
    if not relevant_docs:
        return 0.0

    top_k = retrieved_docs[:k]
    relevant_set = set(relevant_docs)

    relevant_in_top_k = sum(1 for doc in top_k if doc in relevant_set)

    return relevant_in_top_k / len(relevant_set)


def evaluate_retriever(
    all_retrieved: List[List[str]],
    all_relevant: List[List[str]],
    k_values: List[int] = [1, 3, 5, 10]
) -> Dict[str, float]:
    """
    FONCTION PRINCIPALE - Évalue un retriever avec toutes les métriques.

    Calcule MAP, MRR, et P@K/HR@K pour différentes valeurs de K.

    Args:
        all_retrieved: Liste des docs retrouvés pour chaque requête
        all_relevant: Liste des docs pertinents pour chaque requête
        k_values: Liste des valeurs de K à évaluer (défaut: [1, 3, 5, 10])

    Returns:
        dict: Dictionnaire avec toutes les métriques calculées

    Exemple:
        >>> results = evaluate_retriever(all_retrieved, all_relevant)
        >>> print(results)
        {
            'MAP': 0.85,
            'MRR': 0.92,
            'P@1': 0.80,
            'P@3': 0.73,
            'P@5': 0.68,
            'P@10': 0.55,
            'HR@1': 0.80,
            'HR@3': 0.90,
            'HR@5': 0.95,
            'HR@10': 0.98
        }
    """
    results = {
        'MAP': mean_average_precision(all_retrieved, all_relevant),
        'MRR': mean_reciprocal_rank(all_retrieved, all_relevant)
    }

    # Calcul des métriques pour chaque valeur de K
    for k in k_values:
        # P@K moyenne sur toutes les requêtes
        p_at_k_scores = [
            precision_at_k(ret, rel, k)
            for ret, rel in zip(all_retrieved, all_relevant)
        ]
        results[f'P@{k}'] = np.mean(p_at_k_scores)

        # Hit Rate@K
        results[f'HR@{k}'] = hit_rate_at_k(all_retrieved, all_relevant, k)

        # Recall@K moyenne
        r_at_k_scores = [
            recall_at_k(ret, rel, k)
            for ret, rel in zip(all_retrieved, all_relevant)
        ]
        results[f'R@{k}'] = np.mean(r_at_k_scores)

    return results


def print_evaluation_report(metrics: Dict[str, float], model_name: str = "Retriever") -> None:
    """
    Affiche un rapport formaté des métriques d'évaluation.

    Args:
        metrics: Dictionnaire des métriques (output de evaluate_retriever)
        model_name: Nom du modèle pour l'affichage
    """
    print("\n" + "="*60)
    print(f"  RAPPORT D'ÉVALUATION - {model_name}")
    print("="*60)

    print(f"\n{'Métrique':<15} {'Score':>10}")
    print("-"*30)

    # Métriques principales
    print(f"{'MAP':<15} {metrics['MAP']:>10.4f}")
    print(f"{'MRR':<15} {metrics['MRR']:>10.4f}")

    print("-"*30)

    # P@K
    for key in sorted([k for k in metrics.keys() if k.startswith('P@')]):
        print(f"{key:<15} {metrics[key]:>10.4f}")

    print("-"*30)

    # HR@K
    for key in sorted([k for k in metrics.keys() if k.startswith('HR@')]):
        print(f"{key:<15} {metrics[key]:>10.4f}")

    print("="*60 + "\n")


# =============================================================================
# EXEMPLE D'UTILISATION
# =============================================================================

if __name__ == "__main__":
    # Données de test
    # Simulons 5 requêtes avec leurs résultats de recherche

    # Documents retrouvés par le retriever (ordonnés par score)
    all_retrieved = [
        ["doc1", "doc5", "doc2", "doc8", "doc3"],  # Requête 1
        ["doc4", "doc2", "doc6", "doc1", "doc7"],  # Requête 2
        ["doc3", "doc3", "doc1", "doc9", "doc2"],  # Requête 3
        ["doc7", "doc8", "doc4", "doc2", "doc1"],  # Requête 4
        ["doc1", "doc2", "doc3", "doc4", "doc5"],  # Requête 5
    ]

    # Documents pertinents (ground truth)
    all_relevant = [
        ["doc1", "doc2", "doc3"],  # Requête 1
        ["doc4", "doc6"],          # Requête 2
        ["doc1", "doc2"],          # Requête 3
        ["doc4", "doc7"],          # Requête 4
        ["doc1", "doc5"],          # Requête 5
    ]

    # Évaluation complète
    print("Test du module metrics_retrieval.py")
    print("-"*40)

    # Test individuel
    print(f"\nAP pour requête 1: {average_precision(all_retrieved[0], all_relevant[0]):.4f}")
    print(f"RR pour requête 1: {reciprocal_rank(all_retrieved[0], all_relevant[0]):.4f}")
    print(f"P@3 pour requête 1: {precision_at_k(all_retrieved[0], all_relevant[0], 3):.4f}")

    # Évaluation globale
    metrics = evaluate_retriever(all_retrieved, all_relevant, k_values=[1, 3, 5])
    print_evaluation_report(metrics, "Test Retriever")
