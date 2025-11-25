import json
import pandas as pd
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
import time

def load_model_4bit(model_name):
    # Charge un modele LLM en 4-bit pour economiser la memoire
    print(f"Chargement du modele : {model_name}")
    
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16
    )
    
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True
    )
    
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    
    print(f"Modele charge : {model_name}")
    return model, tokenizer

def generate_answer(model, tokenizer, question, max_length=100):
    # Genere une reponse avec le modele
    
    prompt = f"Question: {question}\nReponse:"
    
    inputs = tokenizer(prompt, return_tensors="pt").to(model.device)
    
    start_time = time.time()
    
    with torch.no_grad():
        outputs = model.generate(
            **inputs,
            max_new_tokens=max_length,
            temperature=0.7,
            do_sample=True
        )
    
    latency = time.time() - start_time
    
    answer = tokenizer.decode(outputs[0], skip_special_tokens=True)
    answer = answer.replace(prompt, "").strip()
    
    return answer, latency

def calculate_metrics(prediction, ground_truth):
    # Calcule les metriques de base
    
    # Exact Match
    exact_match = 1.0 if prediction.lower().strip() == ground_truth.lower().strip() else 0.0
    
    # F1-Score (simplifie sur tokens)
    pred_tokens = set(prediction.lower().split())
    truth_tokens = set(ground_truth.lower().split())
    
    if len(pred_tokens) == 0 or len(truth_tokens) == 0:
        f1 = 0.0
    else:
        precision = len(pred_tokens & truth_tokens) / len(pred_tokens)
        recall = len(pred_tokens & truth_tokens) / len(truth_tokens)
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0
    
    return {
        'exact_match': exact_match,
        'f1': round(f1, 2)
    }

def run_benchmark_config(config_name, model_name, questions, output_file):
    # Lance le benchmark pour UNE configuration
    
    print(f"\n{'='*60}")
    print(f"Benchmark Config : {config_name}")
    print(f"{'='*60}\n")
    
    # Charger le modele
    model, tokenizer = load_model_4bit(model_name)
    
    results = []
    
    for i, q in enumerate(questions, 1):
        print(f"[{i}/{len(questions)}] Question : {q['id']}")
        
        # Generer reponse
        prediction, latency = generate_answer(model, tokenizer, q['question'])
        
        # Calculer metriques
        metrics = calculate_metrics(prediction, q['ground_truth'])
        
        # Sauvegarder resultat
        results.append({
            'config': config_name,
            'question_id': q['id'],
            'question': q['question'],
            'prediction': prediction,
            'ground_truth': q['ground_truth'],
            'category': q['category'],
            'exact_match': metrics['exact_match'],
            'f1': metrics['f1'],
            'latency': round(latency, 2)
        })
        
        print(f"  Reponse : {prediction[:50]}...")
        print(f"  Exact Match : {metrics['exact_match']}")
    
    # Sauvegarder resultats
    df = pd.DataFrame(results)
    df.to_csv(output_file, index=False)
    print(f"\nResultats sauvegardés : {output_file}")
    
    # Liberer memoire
    del model
    del tokenizer
    torch.cuda.empty_cache()
    print(f"Memoire GPU liberée\n")
    
    return df

def main():
    # Pipeline complet de benchmark
    
    print("\n" + "="*60)
    print("BENCHMARK FINAL - GeoQA System")
    print("="*60 + "\n")
    
    # Charger questions
    with open('benchmark_final_200q.json', 'r', encoding='utf-8') as f:
        benchmark = json.load(f)
    
    questions = benchmark['questions']
    print(f"Questions charges : {len(questions)}")
    
    # Configurations a tester
    configs = [
        ("Mistral-seul", "mistralai/Mistral-7B-Instruct-v0.2"),
        ("Gemma-seul", "google/gemma-7b-it"),
    ]
    
    # Lancer benchmark pour chaque config
    all_results = []
    
    for i, (config_name, model_name) in enumerate(configs, 1):
        output_file = f"results_config_{i}.csv"
        
        try:
            df = run_benchmark_config(config_name, model_name, questions, output_file)
            all_results.append(df)
        except Exception as e:
            print(f"Erreur avec {config_name} : {e}")
            continue
    
    # Concatener tous les resultats
    if all_results:
        final_df = pd.concat(all_results, ignore_index=True)
        final_df.to_csv('results_endtoend.csv', index=False)
        print(f"\nBenchmark termine !")
        print(f"Resultats finaux : results_endtoend.csv")
        print(f"Total lignes : {len(final_df)}")
    else:
        print("\nAucun resultat genere")

if __name__ == "__main__":
    print("Ce script est pret mais ne sera exécute maintenant")
    print("Il necessite un GPU et plusieurs heures d'execution")
    print("\nScript benchmark_pipeline.py créé avec succès !")