import re
import string
from collections import Counter

# =============================================================================
# MODULE DE MÉTRIQUES POUR L'ÉVALUATION GÉOGRAPHIQUE
# Ce module contient les fonctions mathématiques pour comparer la réponse du LLM
# avec la Vérité Terrain (Ground Truth) selon le type de question.
# =============================================================================

def normalize_text(text):
    """
    Nettoie et standardise le texte pour faciliter la comparaison.
    
    Opérations effectuées :
    1. Conversion en minuscules
    2. Suppression de la ponctuation
    3. Suppression des espaces superflus
    
    Args:
        text (str): La chaîne de caractères à nettoyer.
        
    Returns:
        str: Le texte nettoyé.
    """
    text = str(text).lower()
    # On garde uniquement les caractères qui NE SONT PAS de la ponctuation
    text = "".join(ch for ch in text if ch not in string.punctuation)
    # .split() + .join() permet de supprimer les espaces multiples et les espaces début/fin
    return " ".join(text.split())

def calculate_exact_match(prediction, ground_truth):
    """
    Calcule le score Exact Match (EM).
    
    C'est la métrique la plus stricte. Elle vérifie si la réponse attendue est
    contenue *mot pour mot* dans la prédiction.
    
    Exemple : 
    - Ground Truth : "Paris"
    - Prediction : "La capitale est Paris." -> Exact Match = 1 (car "paris" est dedans)
    - Prediction : "C'est Lyon." -> Exact Match = 0
    
    Returns:
        int: 1 si correspondance trouvée, 0 sinon.
    """
    # On normalise les deux textes pour éviter les erreurs bêtes (majuscules, points...)
    return 1 if normalize_text(ground_truth) in normalize_text(prediction) else 0

def calculate_f1(prediction, ground_truth):
    """
    Calcule le score F1 (Chevauchement de mots).
    
    Cette métrique est plus nuancée que l'Exact Match. Elle mesure le pourcentage
    de mots en commun entre la prédiction et la vérité.
    
    Pourquoi l'utiliser ?
    Si la réponse attendue est "Nord-Ouest" et que le modèle dit "Nord",
    l'Exact Match donne 0 (faux), mais le F1 donnera un score > 0 car il y a une partie juste.
    
    Returns:
        float: Score entre 0.0 (aucun mot commun) et 1.0 (parfait).
    """
    pred_tokens = normalize_text(prediction).split()
    truth_tokens = normalize_text(ground_truth).split()
    
    # Compte les occurrences de chaque mot
    common = Counter(pred_tokens) & Counter(truth_tokens)
    num_same = sum(common.values())
    
    if num_same == 0:
        return 0
    
    # Précision : Quelle proportion des mots prédits sont justes ?
    precision = 1.0 * num_same / len(pred_tokens)
    # Rappel : Quelle proportion des mots attendus ont été trouvés ?
    recall = 1.0 * num_same / len(truth_tokens)
    
    # Moyenne harmonique de la Précision et du Rappel
    f1 = (2 * precision * recall) / (precision + recall)
    return f1

def calculate_numerical_accuracy(prediction, ground_truth, tolerance=0.1):
    """
    Vérifie la précision numérique avec une tolérance.
    
    Indispensable pour les distances et populations.
    Si la vraie distance est 100km, on accepte 90km ou 110km (si tolerance=0.1 soit 10%).
    
    Args:
        tolerance (float): Pourcentage d'erreur accepté (0.1 = 10%).
        
    Returns:
        int: 1 si le nombre extrait est dans l'intervalle acceptable, 0 sinon.
    """
    # Fonction interne pour extraire le premier nombre trouvé dans une phrase
    # Gère les virgules (1,000) et les décimales (3.14)
    def extract_number(text):
        # Regex complexe pour capturer les formats numériques anglais/français
        nums = re.findall(r"[-+]?\d*\.\d+|\d+", text.replace(",", ""))
        return float(nums[0]) if nums else None

    pred_val = extract_number(prediction)
    truth_val = extract_number(ground_truth)

    # Si le modèle n'a sorti aucun chiffre alors qu'on en attendait un -> Echec
    if pred_val is None or truth_val is None:
        return 0 

    # Calcul de l'écart absolu
    delta = abs(pred_val - truth_val)
    # L'erreur tolérée est un pourcentage de la vraie valeur
    allowable_error = truth_val * tolerance

    return 1 if delta <= allowable_error else 0

def calculate_directional_accuracy(prediction, ground_truth):
    """
    Vérifie la justesse des directions cardinales.
    
    Simple vérification de présence de mots-clés (North, South, East, West...).
    
    Returns:
        int: 1 si la bonne direction est détectée, 0 sinon.
    """
    pred_clean = normalize_text(prediction)
    truth_clean = normalize_text(ground_truth)
    
    # On vérifie simplement si le mot clé de vérité (ex: "north") est dans la phrase prédite.
    return 1 if truth_clean in pred_clean else 0

def evaluate_response(row, prediction):
    """
    FONCTION PRINCIPALE (ROUTER)
    
    C'est cette fonction qui est appelée par la boucle de benchmark.
    Elle analyse la catégorie de la question et choisit intelligemment
    quelle formule mathématique appliquer.
    
    Args:
        row (dict): La ligne de données du benchmark (contient category, ground_truth, metadata).
        prediction (str): La réponse brute générée par le modèle.
        
    Returns:
        dict: Un dictionnaire contenant tous les scores calculés.
    """
    cat = row['category']
    gt = row['ground_truth']
    
    # On initialise tout à 0 par défaut
    metrics = {
        "exact_match": calculate_exact_match(prediction, gt), # Calculé pour tout le monde
        "f1": calculate_f1(prediction, gt),                   # Calculé pour tout le monde
        "numerical": 0,
        "directional": 0,
        "hallucination": 0 
    }
    
    # --- CAS 1 : Questions de Nombres (Distance, Population, Altitude) ---
    if cat == "factuelle_numerique" or cat == "spatiale_distance":
        # On récupère la tolérance définie dans le JSON (ou 10% par défaut)
        tol = row['metadata'].get('tolerance_percent', 10) / 100.0
        score = calculate_numerical_accuracy(prediction, gt, tolerance=tol)
        
        metrics["numerical"] = score
        # Logique d'hallucination simplifiée :
        # Si le modèle se trompe sur le chiffre, on considère qu'il invente (hallucine).
        metrics["hallucination"] = 1 if score == 0 else 0
        
    # --- CAS 2 : Questions de Direction (Nord, Sud...) ---
    elif cat == "spatiale_direction":
        score = calculate_directional_accuracy(prediction, gt)
        
        metrics["directional"] = score
        metrics["hallucination"] = 1 if score == 0 else 0
        
    # --- CAS 3 : Questions Factuelles Simples (Capitale...) ---
    else: 
        # Pour le factuel, si l'Exact Match est faux, c'est probablement une hallucination.
        metrics["hallucination"] = 1 if metrics["exact_match"] == 0 else 0
        
    return metrics
