import json
from collections import Counter

def validate_benchmark(file_path):
    # Valide le format JSON et détecte les doublons
    print(f"\nValidation de : {file_path}")
    
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        print(f"Fichier non trouvé : {file_path}")
        return False
    except json.JSONDecodeError:
        print(f"Fichier JSON invalide : {file_path}")
        return False
    
    questions = data.get('questions', [])
    if not questions:
        print("Aucune question trouvée")
        return False
    
    # Vérifier structure
    required_fields = ['id', 'question', 'ground_truth', 'category', 'task_type', 'metadata']
    errors = []
    
    for i, q in enumerate(questions):
        for field in required_fields:
            if field not in q:
                errors.append(f"Question {i} : Champ manquant '{field}'")
    
    # Détecter doublons IDs
    ids = [q['id'] for q in questions]
    duplicates = [id for id, count in Counter(ids).items() if count > 1]
    if duplicates:
        errors.append(f"IDs dupliqués : {duplicates}")
    
    # Vérifier plages IDs
    id_numbers = []
    for q_id in ids:
        try:
            num = int(q_id.split('_')[1])
            id_numbers.append(num)
        except:
            errors.append(f"ID invalide : {q_id}")
    
    # Rapport
    if errors:
        print("ERREURS DETECTEES :")
        for e in errors:
            print(f"  - {e}")
        return False
    else:
        print("Validation reussie !")
        print(f"  - {len(questions)} questions")
        if id_numbers:
            print(f"  - IDs de q_{min(id_numbers):03d} a q_{max(id_numbers):03d}")
        
        # Statistiques par catégorie
        categories = Counter([q['category'] for q in questions])
        print(f"  - Categories :")
        for cat, count in categories.items():
            print(f"    * {cat}: {count}")
        return True

# Test sur les fichiers
if __name__ == "__main__":
    print("="*50)
    print("TEST DE VALIDATION")
    print("="*50)
    
    # Valider fichier mock
    validate_benchmark('mock_benchmark_final_200q.json')
    
    # Valider fichier Hiba
    print("\n" + "="*50)
    print("TEST FICHIER ETU1 (Hiba)")
    print("="*50)
    validate_benchmark('benchmark_100q.json')