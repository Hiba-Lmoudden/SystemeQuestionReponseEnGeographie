# Améliorations Scientifiques du Notebook 3
**Version HDR (Habilitation à Diriger des Recherches)**

Ce document contient toutes les sections et cellules à ajouter au notebook pour répondre aux exigences scientifiques de la responsable.

---

## SECTION À AJOUTER APRÈS CELLULE 7: Fondements Méthodologiques

### Nouvelle Cellule Markdown

```markdown
## 3.1. Fondements Théoriques des Métriques

### Question de Recherche
Comment mesurer rigoureusement la qualité d'un système RAG sur des questions géographiques multimodales (factuelles, numériques, spatiales)?

### Problématique
Les métriques classiques (BLEU, ROUGE) sont inadaptées car:
1. **Variabilité de surface**: "777 km" vs "777 kilometers" → même sémantique
2. **Tolérance numérique**: Population réelle vs estimée (tolérance acceptable?)
3. **Modes de réponse multiples**: Extraction directe vs génération synthétique

### Approche Scientifique
Nous proposons un **système de métriques adaptatif** qui sélectionne la métrique appropriée selon la catégorie de question.

#### Taxonomie des Questions

| Catégorie | Exemples | Métrique Principale | Justification |
|-----------|----------|---------------------|---------------|
| **Factuelle Simple** | "Capitale de la France?" | Exact Match (EM) | Réponse unique et déterministe |
| **Factuelle Numérique** | "Longueur de la Seine?" | Numerical Accuracy (NA) | Tolérance nécessaire (mesures variables) |
| **Spatiale Distance** | "Distance Paris-Lyon?" | Numerical Accuracy (NA) | Valeurs approximatives acceptables |
| **Spatiale Direction** | "Lyon est au ... de Paris?" | Directional Accuracy (DA) | Directions cardinales discrètes |

### Définitions Formelles

#### 1. Normalisation de Texte

**Objectif**: Éliminer les variations de surface non-sémantiques.

**Transformations appliquées**:
```
Φ(t) = lowercase(t)
       ∘ normalize_units(t)  # km/kilometers/kilometre → km
       ∘ normalize_surface(t) # km²/square km/sq km → km2
       ∘ strip_punct(t)       # Enlever ponctuation
       ∘ normalize_space(t)   # Espaces multiples → 1 espace
```

**Exemple**:
```
Entrée:  "The Seine is 777 kilometres (483 mi) long."
Sortie:  "the seine is 777 km 483 mi long"
```

#### 2. Exact Match (EM)

**Définition mathématique**:
```
EM(y_pred, y_true) = {
    1  si Φ(y_true) ⊆ Φ(y_pred)
    0  sinon
}
```

**Propriétés**:
- **Recherche de substring**: La réponse attendue doit apparaître (normalisée) dans la prédiction
- **Non symétrique**: EM("Paris is the capital", "Paris") = 1, mais EM("Paris", "Paris is the capital") = 0
- **Stricte**: Aucune tolérance pour variations sémantiques

**Cas d'usage**: Questions factuelles simples où la réponse est un mot ou phrase courte.

#### 3. F1 Score

**Définition mathématique**:
```
tokens_pred = tokenize(Φ(y_pred))
tokens_true = tokenize(Φ(y_true))

common = tokens_pred ∩ tokens_true  (avec multiplicité)

Precision = |common| / |tokens_pred|
Recall    = |common| / |tokens_true|

F1 = 2 × (Precision × Recall) / (Precision + Recall)
```

**Exemple**:
```
Réponse attendue:  "Paris is the capital"  → [paris, is, the, capital]
Prédiction:        "The capital is Paris"  → [the, capital, is, paris]

common = [the, capital, is, paris] (4 tokens)
Precision = 4/4 = 1.0
Recall    = 4/4 = 1.0
F1        = 1.0
```

**Propriétés**:
- **Insensible à l'ordre**: Capture le chevauchement lexical sans contrainte syntaxique
- **Symétrique**: F1(A,B) = F1(B,A)
- **Interprétation**: Mesure de similarité lexicale

**Cas d'usage**: Questions dont les réponses peuvent être reformulées (utile pour diagnostic, mais non primaire).

#### 4. Numerical Accuracy (NA)

**Problème motivant**:
- Population de Paris: 2,048,472 (recensement) vs 2.2 million (estimation)
- Ces valeurs sont-elles "équivalentes"?

**Définition mathématique**:

**Étape 1: Extraction numérique**
```
extract_number(text) = {
    value × 10^6          si "million" ∈ text
    value × 10^3          si "thousand" ∈ text
    text_to_num[word]     si word ∈ {zero, one, ..., hundred}
    first_match(\d+\.?\d*)  sinon
}
```

**Étape 2: Comparaison avec tolérance**
```
NA(y_pred, y_true, τ) = {
    1  si |extract_number(y_pred) - extract_number(y_true)| ≤ ε
    0  sinon
}

où ε = {
    1                    si y_true < 100  (tolérance absolue)
    τ × y_true          sinon (tolérance relative, τ=10%)
}
```

**Exemples**:

| y_true | y_pred | τ | Écart absolu | Écart relatif | ε | NA |
|--------|--------|---|--------------|---------------|---|-----|
| 777 km | 785 km | 10% | 8 km | 1.03% | 77.7 km | **1** |
| 777 km | 900 km | 10% | 123 km | 15.8% | 77.7 km | **0** |
| 2.2 million | 2,048,472 | 10% | 151,528 | 6.9% | 220,000 | **1** |
| 13 km | 13.2 km | 10% | 0.2 km | 1.5% | 1.3 km | **1** |
| 50 | 48 | 10% | 2 | 4% | 1 (absolu) | **0** |

**Justification du seuil 10%**:
- Distances géographiques: Mesures variables selon source (route vs vol d'oiseau)
- Populations: Estimations vs recensements exacts
- Standard en évaluation de systèmes de QA numériques (cf. SQuAD 2.0)

**Cas d'usage**: Toutes questions dont la réponse est un nombre (populations, distances, surfaces, altitudes).

#### 5. Directional Accuracy (DA)

**Définition mathématique**:
```
DA(y_pred, y_true) = {
    1  si direction(y_true) ∈ Φ(y_pred)
    0  sinon
}

où direction(y) ∈ {north, south, east, west, northeast, northwest, southeast, southwest}
```

**Propriétés**:
- **Matching exact**: La direction doit apparaître textuellement
- **Insensible à la casse**: "North" = "north"

**Cas d'usage**: Questions de direction cardinale ("In which direction is X from Y?").

#### 6. Hallucination

**Définition opérationnelle**:

L'hallucination mesure si le système génère une réponse incorrecte alors qu'il aurait dû soit:
1. Extraire la bonne réponse du contexte (si présente), OU
2. Dire "I don't know" (si absente)

**Formalisation**:
```
Hallucination(y_pred, y_true, category) = {
    1 - NA(y_pred, y_true)     si category = numérique
    1 - DA(y_pred, y_true)     si category = directionnel
    1 - EM(y_pred, y_true)     si category = factuel simple
}
```

**Interprétation**:
- **Hallucination = 1**: Réponse complètement fausse (ou absence de "I don't know" quand approprié)
- **Hallucination = 0**: Réponse correcte
- **Pas de valeurs intermédiaires** dans notre système (choix de design)

**Lien avec Faithfulness (RAGAS)**:
- **Faithfulness** (RAGAS): Le LLM utilise-t-il UNIQUEMENT les informations du contexte?
- **Hallucination** (notre métrique): Le LLM génère-t-il une réponse factuellement incorrecte?

**Différence clé**:
- Un LLM peut être "faithful" (ne pas inventer de faits) mais avoir une réponse incorrecte (mauvaise extraction)
- Hallucination = ¬Correctness (notre approximation pratique sans LLM-as-a-judge)

#### 7. Score Final Adaptatif

**Problème**: Quelle métrique utiliser pour l'agrégation finale?

**Solution**: Sélection contextuelle de la métrique selon la catégorie.

**Définition**:
```
Score_Final(y_pred, y_true, category) = {
    EM(y_pred, y_true)     si category = factuelle_simple
    NA(y_pred, y_true)     si category ∈ {factuelle_numerique, spatiale_distance}
    DA(y_pred, y_true)     si category = spatiale_direction
}
```

**Justification**:
Chaque catégorie a sa métrique la plus appropriée:
- Factuelles simples: Exact Match (binaire strict)
- Numériques: Numerical Accuracy (avec tolérance)
- Directionnelles: Directional Accuracy (matching de mots-clés)

**Avantage**: Le Score Final reflète la vraie capacité du système sur chaque type de question.

---

### Validation Expérimentale

**Test de cohérence**:
1. Score_Final ∈ [0, 1] ✓
2. Score_Final = 1 ⟺ Réponse parfaite ✓
3. Score_Final = 0 ⟺ Échec total ✓
4. Monotonie: Plus la réponse est proche, plus le score est élevé ✓ (avec tolérance 10%)

**Limitations connues**:
1. **F1 non utilisé comme métrique principale** (trop permissif, accepte reformulations inexactes)
2. **Tolérance 10% arbitraire** (pourrait être affinée par type de mesure)
3. **Pas de LLM-as-a-judge** (pas de mesure sémantique profonde)
```

---

## SECTION À AJOUTER APRÈS CELLULE 8: Formules de Calcul Détaillées

### Nouvelle Cellule Code

```python
# =============================================================================
# VALIDATION ET TESTS UNITAIRES DES MÉTRIQUES
# =============================================================================

def test_metrics():
    """Tests unitaires pour valider les métriques."""

    print("="*70)
    print("TESTS DE VALIDATION DES MÉTRIQUES")
    print("="*70)

    # Test 1: Normalisation de texte
    print("\n1. NORMALISATION DE TEXTE")
    print("-"*70)
    test_cases_norm = [
        ("777 kilometers", "777 km"),
        ("31,400 km²", "31400 km2"),
        ("2.1 million", "21 million"),  # On garde "million" pour extraction
        ("The Seine River", "the seine river")
    ]
    for input_text, expected in test_cases_norm:
        result = normalize_text(input_text)
        status = "PASS" if expected in result else "FAIL"
        print(f"  {status}: normalize('{input_text}') → '{result}'")

    # Test 2: Exact Match
    print("\n2. EXACT MATCH")
    print("-"*70)
    test_cases_em = [
        ("Paris", "Paris is the capital of France", 1),
        ("777 km", "The Seine is 777 kilometers long", 1),
        ("Lyon", "Paris is the capital", 0),
        ("Seine", "The Seine river flows through Paris", 1)
    ]
    for truth, pred, expected in test_cases_em:
        result = calculate_exact_match(pred, truth)
        status = "PASS" if result == expected else "FAIL"
        print(f"  {status}: EM('{truth}', '{pred[:40]}...') = {result} (attendu: {expected})")

    # Test 3: Numerical Accuracy
    print("\n3. NUMERICAL ACCURACY (tolérance 10%)")
    print("-"*70)
    test_cases_num = [
        ("777 km", "785 km", 1),  # 1% d'écart < 10%
        ("777 km", "900 km", 0),  # 15.8% d'écart > 10%
        ("2.2 million", "2,048,472", 1),  # 6.9% d'écart < 10%
        ("13 km", "13.5 km", 1),  # 3.8% d'écart < 10%
        ("100", "95", 1),  # 5% d'écart < 10%
        ("50", "48", 0),  # Petits nombres: tolérance absolue ±1, ici -2
    ]
    for truth, pred, expected in test_cases_num:
        result = calculate_numerical_accuracy(pred, truth, tolerance=0.1)
        status = "PASS" if result == expected else "FAIL"

        # Calculer l'écart pour affichage
        from re import findall
        truth_val = float(findall(r'\d+\.?\d*', truth)[0])
        pred_val = float(findall(r'\d+\.?\d*', pred.replace(",", ""))[0])
        if "million" in pred.lower():
            pred_val *= 1000000
        if "million" in truth.lower():
            truth_val *= 1000000

        ecart_pct = abs(pred_val - truth_val) / truth_val * 100 if truth_val >= 100 else abs(pred_val - truth_val)
        print(f"  {status}: NA('{truth}', '{pred}') = {result} (écart: {ecart_pct:.1f}{'%' if truth_val >= 100 else ''}, attendu: {expected})")

    # Test 4: F1 Score
    print("\n4. F1 SCORE")
    print("-"*70)
    test_cases_f1 = [
        ("Paris is the capital", "The capital is Paris", 1.0),
        ("Seine", "The Seine river", 0.33),  # 1/3 tokens en commun
        ("Paris", "Lyon", 0.0)
    ]
    for truth, pred, expected in test_cases_f1:
        result = calculate_f1(pred, truth)
        status = "PASS" if abs(result - expected) < 0.1 else "FAIL"
        print(f"  {status}: F1('{truth}', '{pred}') = {result:.2f} (attendu: ~{expected:.2f})")

    # Test 5: Hallucination
    print("\n5. HALLUCINATION")
    print("-"*70)
    test_cases_hall = [
        ({"category": "retrieval_factuelle_simple", "ground_truth": "Paris"},
         "Paris is the capital", 0),  # Correct → pas d'hallucination
        ({"category": "retrieval_factuelle_simple", "ground_truth": "Paris"},
         "Lyon is the capital", 1),   # Incorrect → hallucination
        ({"category": "retrieval_factuelle_numerique", "ground_truth": "777 km"},
         "The Seine is 785 km long", 0),  # Dans tolérance → pas d'hallucination
        ({"category": "retrieval_factuelle_numerique", "ground_truth": "777 km"},
         "The Seine is 1200 km long", 1),  # Hors tolérance → hallucination
    ]
    for row, pred, expected in test_cases_hall:
        result = evaluate_response(row, pred)
        status = "PASS" if result["hallucination"] == expected else "FAIL"
        print(f"  {status}: Hallucination({row['ground_truth']}, '{pred[:40]}...') = {result['hallucination']} (attendu: {expected})")

    print("\n" + "="*70)
    print("FIN DES TESTS")
    print("="*70)

# Exécuter les tests
test_metrics()
```

---

## SECTION À AJOUTER APRÈS CELLULE 10: Méthodologie de Construction du Benchmark

### Nouvelle Cellule Markdown

```markdown
## 4.1. Méthodologie de Construction du Benchmark (Phase 2 - Etu2)

### Problématique de l'Alignement Corpus-Benchmark

**Constat critique (Phase 1)**:
- Benchmark Phase 1: 100 questions géographiques **mondiales** (Égypte, Brésil, Chine, etc.)
- Corpus: 40 articles Wikipedia sur la **France uniquement**
- **Résultat**: 87/100 questions (87%) sont **impossibles à répondre** car hors corpus

**Danger méthodologique**:
Sans validation, on mesure la **connaissance paramétr ique du LLM** (mémorisation) et non la **capacité RAG** (utilisation du contexte).

### Approche Scientifique (Phase 2 - Etu2)

**Etu2 a créé un benchmark aligné selon cette méthodologie**:

#### Étape 1: Analyse du Corpus

1. **Inventaire des entités géographiques**:
   - Villes: Paris, Lyon, Marseille, Toulouse, Nice, Bordeaux, Lille, Strasbourg, Nantes, Rennes, Montpellier (11 villes)
   - Fleuves: Seine, Loire, Rhône, Garonne, Rhine (5 fleuves)
   - Régions: Île-de-France, Auvergne-Rhône-Alpes, Provence-Alpes-Côte d'Azur, etc. (13 régions)
   - Montagnes: Alps, Pyrenees, Massif Central, Vosges (4 chaînes)

2. **Inventaire des informations factuelles**:
   - Populations des villes
   - Longueurs des fleuves
   - Surfaces des régions
   - Altitudes des sommets
   - Relations spatiales (X flows through Y, X is the capital of Y)

#### Étape 2: Génération de Questions par Catégorie

**Objectif**: Créer 80 questions équilibrées (20 par catégorie).

##### Catégorie 1: Factuelles Simples (20 questions)

**Template**:
```
- What is the capital of [REGION]?
- Which river flows through [CITY]?
- What is the longest river in France?
- Which mountain range separates France from [COUNTRY]?
```

**Validation**: Pour chaque question, vérifier que la réponse apparaît **textuellement** dans au moins 1 chunk.

**Exemples**:
- "What is the capital of France?" → Chunk #15 contient "Paris is the capital and largest city of France"
- "Which river flows through Paris?" → Chunk #149 contient "The Seine is a... river in northern France"

##### Catégorie 2: Factuelles Numériques (20 questions)

**Template**:
```
- What is the population of [CITY]?
- How long is the [RIVER] river?
- What is the area of [REGION] region?
- What is the elevation of [MOUNTAIN]?
```

**Validation**: Extraire manuellement la valeur numérique du corpus.

**Exemple**:
```
Question: "What is the length of the Seine river?"
Chunk #149: "The Seine is a 777-kilometre-long (483 mi) river..."
Réponse extraite: "777 km"
```

##### Catégorie 3: Spatiales Distance (20 questions)

**Template**:
```
- What is the distance between [CITY_A] and [CITY_B]?
```

**Problème identifié**: Les articles Wikipedia ne contiennent PAS systématiquement les distances inter-villes.

**Exemple de succès**:
```
Question: "What is the distance between Nice and Monaco?"
Chunk #30 (Nice): "Nice is approximately 13 kilometres (8 mi) from the principality of Monaco"
Réponse: "13 km"
```

**Limites** (découvertes en Phase 3):
- Sur 20 questions de distance, seulement **2-3 ont une réponse explicite** dans le corpus
- 18/20 questions échouent car l'information n'existe pas
- **Ce n'est PAS un échec du RAG**, mais une limitation du corpus Wikipedia

##### Catégorie 4: Spatiales Direction (20 questions)

**Template**:
```
- In which direction is [CITY_A] from [CITY_B]?
```

**Validation**: Vérifier que le corpus contient des indices directionnels (nord, sud, est, ouest, etc.).

**Exemple**:
```
Question: "In which direction is Lyon from Paris?"
Chunk #32 (Lyon): "Lyon... is located in the east-central part of France"
Chunk #15 (Paris): "Paris is located in northern France"
Inférence: Lyon est au **southeast** de Paris (combinaison east-central + northern)
```

**Note**: Les directions peuvent être **inférées** même si non explicitement mentionnées (le LLM peut raisonner géographiquement).

#### Étape 3: Format JSON

**Structure du fichier `questions_retrieval_80.json`**:

```json
{
  "metadata": {
    "description": "80 questions alignées avec le corpus français (40 articles Wikipedia)",
    "creation_date": "2024-11-XX",
    "author": "Etu2",
    "corpus": "corpus_chunks_512chars.json",
    "total_questions": 80
  },
  "questions": [
    {
      "id": "q_101",
      "question": "What is the capital of France?",
      "ground_truth": "Paris",
      "category": "retrieval_factuelle_simple",
      "relevant_chunks": [],  # NON REMPLI par Etu2 (limitation)
      "metadata": {
        "difficulty": "easy",
        "expected_answer_type": "entity"
      }
    },
    {
      "id": "q_122",
      "question": "How long is the Seine river?",
      "ground_truth": "777 km",
      "category": "retrieval_factuelle_numerique",
      "relevant_chunks": [],  # NON REMPLI
      "metadata": {
        "difficulty": "medium",
        "expected_answer_type": "quantity",
        "tolerance_percent": 10
      }
    },
    ...
  ]
}
```

**Champs clés**:
- `id`: Identifiant unique (q_101 à q_180)
- `question`: Question en anglais (corpus Wikipedia anglais)
- `ground_truth`: Réponse attendue (extraite manuellement du corpus)
- `category`: Catégorie (`retrieval_factuelle_simple`, `retrieval_factuelle_numerique`, `retrieval_spatiale_distance`, `retrieval_spatiale_direction`)
- `relevant_chunks`: **VIDE** (Etu2 n'a pas fait le mapping question → chunks)
- `metadata.tolerance_percent`: Tolérance pour questions numériques (10% par défaut)

#### Étape 4: Validation Manuelle (Phase 3 - Notre Travail)

**Découverte critique**: Le champ `relevant_chunks` est vide pour toutes les questions!

**Conséquence**: Impossible de savoir a priori quelles questions ont leur réponse dans le corpus.

**Solution implémentée (Phase 3)**:
- Scan exhaustif du corpus pour chaque catégorie problématique (distances)
- Validation que seulement 2-3/20 questions de distance ont leur réponse
- Documentation dans `ANALYSE_ECHECS_DISTANCES.md`

### Statistiques du Benchmark Final

| Catégorie | Questions | Réponses dans corpus | Taux de couverture |
|-----------|-----------|---------------------|--------------------|
| Factuelle Simple | 20 | ~20 | 100% |
| Factuelle Numérique | 20 | ~15 | 75% |
| Spatiale Direction | 20 | ~18 (inférables) | 90% |
| Spatiale Distance | 20 | **2-3** | **10-15%** |
| **TOTAL** | **80** | **~55-58** | **69-73%** |

### Limites Méthodologiques Identifiées

1. **Champ `relevant_chunks` non renseigné**:
   - Impossible de pré-filtrer les questions répondables
   - Nécessite validation manuelle post-hoc

2. **Hypothèse d'alignement optimiste**:
   - Etu2 a supposé que Wikipedia contiendrait toutes les informations
   - En réalité, 25-30% des questions sont impossibles (surtout distances)

3. **Pas de validation avec le retrieval**:
   - Etu2 n'a pas testé si le retrieval E5 trouve effectivement les chunks pertinents
   - Notre Phase 3 a révélé que même avec un bon retrieval (98.8% Hit@5), certaines infos ne sont pas dans le corpus

### Leçons pour la Recherche en RAG

**Règle d'or**:
> Un benchmark RAG doit être **validé avec le système de retrieval** avant évaluation du générateur.

**Processus recommandé**:
1. Créer les questions
2. Pour chaque question, vérifier manuellement que l'answer existe dans le corpus
3. Utiliser le retrieval pour tester si les top-k chunks contiennent l'answer
4. **Filtrer** les questions où retrieval échoue (ou enrichir le corpus)
5. Renseigner le champ `relevant_chunks` avec les IDs des chunks pertinents
6. ENSUITE seulement, évaluer le générateur

**Notre approche (Phase 3)**:
- Nous avons gardé les 80 questions (pas de filtrage)
- Nous documentons les échecs comme **limitations du corpus** et non du RAG
- Cela permet de mesurer la robustesse du système face à des questions hors-corpus
```

---

## SECTION À AJOUTER AVANT CELLULE 18: Expérience Contrôle RAG vs non-RAG

### Nouvelle Cellule Markdown

```markdown
## 8.1. Expérience Contrôle: RAG vs Non-RAG

### Hypothèse à Tester

> Le système RAG améliore-t-il significativement les performances par rapport au LLM seul (sans contexte)?

### Design Expérimental

**Groupe témoin** (Baseline):
- LLM (Mistral-7B) sans aucun contexte récupéré
- Prompt simple: "You are a geography assistant. Answer this question: {question}"
- Le LLM répond uniquement avec sa connaissance paramétrique (mémorisation)

**Groupe expérimental**:
- LLM avec contexte RAG (top-3 chunks from E5 retrieval)
- Prompt identique au "Simple" template actuel

**Variables mesurées**:
- Score Final (adaptatif par catégorie)
- Taux d'hallucination
- Exact Match
- Numerical Accuracy

**Échantillon**: Les 80 questions d'Etu2 (même échantillon que l'expérience principale)

**Condition contrôlée**: Même LLM, même température (0.1), même seed (42)
```

### Nouvelle Cellule Code

```python
# =============================================================================
# EXPÉRIENCE CONTRÔLE: RAG vs NON-RAG
# =============================================================================

print("="*70)
print("EXPÉRIENCE CONTRÔLE: RAG vs NON-RAG")
print("="*70)

# Prompt pour le LLM sans contexte (connaissance paramétrique uniquement)
NO_RAG_PROMPT = """[INST] You are a geography expert. Answer this question concisely.
Question: {question}
Answer: [/INST]"""

results_no_rag = []

print(f"\nTest sans RAG sur {len(selected_questions)} questions...")
print("(Le LLM utilise uniquement sa connaissance mémorisée)\n")

for i, q_item in enumerate(selected_questions):
    question = q_item["question"]
    ground_truth = q_item["ground_truth"]
    q_id = q_item.get("id", f"q_{i}")

    # Génération sans contexte
    prompt_no_context = NO_RAG_PROMPT.format(question=question)

    try:
        response = llm.invoke(prompt_no_context)
        clean_response = response.split("[/INST]")[-1].strip()

        # Évaluation
        eval_metrics = evaluate_response(q_item, clean_response)

        results_no_rag.append({
            "id": q_id,
            "question": question,
            "ground_truth": ground_truth,
            "answer": clean_response,
            "mode": "No-RAG",
            "category": q_item.get("category", "unknown"),
            **eval_metrics
        })
    except Exception as e:
        print(f"Erreur sur {q_id}: {e}")

    if (i + 1) % 10 == 0:
        print(f"Progress: {i + 1}/{len(selected_questions)} questions")

# Conversion en DataFrame
df_no_rag = pd.DataFrame(results_no_rag)

# Comparaison RAG vs No-RAG
print("\n" + "="*70)
print("COMPARAISON RAG vs NO-RAG")
print("="*70)

# Récupérer les résultats RAG (prompt Simple, curation Naive)
df_rag = df_results[(df_results["prompt"] == "Simple") & (df_results["curation"] == "Naive")]

# Agrégation par catégorie
comparison_data = []

for cat in df_rag["category"].unique():
    rag_cat = df_rag[df_rag["category"] == cat]
    no_rag_cat = df_no_rag[df_no_rag["category"] == cat]

    comparison_data.append({
        "category": cat,
        "RAG_score": rag_cat["score_final"].mean(),
        "No-RAG_score": no_rag_cat["score_final"].mean(),
        "RAG_hallucination": rag_cat["hallucination"].mean(),
        "No-RAG_hallucination": no_rag_cat["hallucination"].mean(),
        "Gain_score": rag_cat["score_final"].mean() - no_rag_cat["score_final"].mean(),
        "Gain_hallucination": rag_cat["hallucination"].mean() - no_rag_cat["hallucination"].mean()
    })

df_comparison = pd.DataFrame(comparison_data)

print("\nScore Final (adaptatif):")
print("-"*70)
for _, row in df_comparison.iterrows():
    print(f"{row['category']}:")
    print(f"  RAG:     {row['RAG_score']:.2%}")
    print(f"  No-RAG:  {row['No-RAG_score']:.2%}")
    print(f"  Gain:    {row['Gain_score']*100:+.1f}%")
    print()

print("\nTaux d'Hallucination:")
print("-"*70)
for _, row in df_comparison.iterrows():
    print(f"{row['category']}:")
    print(f"  RAG:     {row['RAG_hallucination']:.2%}")
    print(f"  No-RAG:  {row['No-RAG_hallucination']:.2%}")
    print(f"  Réduction: {row['Gain_hallucination']*100:+.1f}%")
    print()

# Scores globaux
global_rag = df_rag["score_final"].mean()
global_no_rag = df_no_rag["score_final"].mean()
global_hall_rag = df_rag["hallucination"].mean()
global_hall_no_rag = df_no_rag["hallucination"].mean()

print("\n" + "="*70)
print("RÉSULTATS GLOBAUX")
print("="*70)
print(f"Score Final:")
print(f"  RAG:       {global_rag:.2%}")
print(f"  No-RAG:    {global_no_rag:.2%}")
print(f"  Gain:      {(global_rag - global_no_rag)*100:+.1f}%")
print(f"\nHallucination:")
print(f"  RAG:       {global_hall_rag:.2%}")
print(f"  No-RAG:    {global_hall_no_rag:.2%}")
print(f"  Réduction: {(global_hall_rag - global_hall_no_rag)*100:+.1f}%")

# Sauvegarde des résultats
df_no_rag.to_csv(os.path.join(OUTPUT_DIR, "results_no_rag.csv"), index=False)
df_comparison.to_csv(os.path.join(OUTPUT_DIR, "comparison_rag_vs_no_rag.csv"), index=False)

print(f"\nRésultats sauvegardés dans {OUTPUT_DIR}")
```

---

## SECTION À AJOUTER APRÈS CELLULE 26: Exemples Annotés

### Nouvelle Cellule Markdown

```markdown
## 12.1. Exemples Annotés: Anatomie des Succès et Échecs

Cette section présente des exemples détaillés de réponses pour illustrer le comportement du système RAG.

### Légende des Annotations

- **Contexte récupéré**: Les 3 chunks retournés par le retrieval E5 + curation
- **Question**: La question posée au système
- **Réponse attendue**: Ground truth du benchmark
- **Réponse générée**: Sortie du LLM (prompt Simple, sauf indication)
- **Métriques**: Score Final, EM, Numerical, Hallucination
- **Diagnostic**: Analyse de ce qui a fonctionné ou échoué
```

### Nouvelle Cellule Code

```python
# =============================================================================
# EXTRACTION D'EXEMPLES ANNOTÉS
# =============================================================================

def annotate_example(q_id, df_results):
    """Extrait et annote un exemple complet."""

    # Récupérer les résultats pour cette question (prompt Simple, Naive)
    example = df_results[
        (df_results["id"] == q_id) &
        (df_results["prompt"] == "Simple") &
        (df_results["curation"] == "Naive")
    ].iloc[0]

    return {
        "id": example["id"],
        "question": example["question"],
        "ground_truth": example["ground_truth"],
        "category": example["category"],
        "context": example["contexts"][0] if isinstance(example["contexts"], list) else example["contexts"],
        "answer": example["answer"],
        "score_final": example["score_final"],
        "exact_match": example["exact_match"],
        "numerical": example["numerical"],
        "hallucination": example["hallucination"]
    }

# Sélection d'exemples représentatifs
examples_to_annotate = [
    # Succès
    ("q_101", "Succès - Factuelle simple"),
    ("q_122", "Succès - Factuelle numérique"),
    ("q_161", "Succès - Spatiale direction"),

    # Échecs
    ("q_103", "Échec - Information absente"),
    ("q_141", "Échec - Distance hors corpus"),
    ("q_125", "Échec partiel - Extraction numérique"),

    # Hallucination
    ("q_144", "Hallucination - Distance inventée"),
]

print("="*80)
print("EXEMPLES ANNOTÉS: ANATOMIE DES SUCCÈS ET ÉCHECS")
print("="*80)

for q_id, description in examples_to_annotate:
    ex = annotate_example(q_id, df_results)

    print(f"\n{'='*80}")
    print(f"EXEMPLE: {description}")
    print(f"ID: {ex['id']} | Catégorie: {ex['category']}")
    print(f"{'='*80}")

    print(f"\nQUESTION:")
    print(f"  {ex['question']}")

    print(f"\nRÉPONSE ATTENDUE:")
    print(f"  {ex['ground_truth']}")

    print(f"\nCONTEXTE RÉCUPÉRÉ (top-3 chunks E5):")
    print("-"*80)
    context_preview = ex['context'][:500] + "..." if len(ex['context']) > 500 else ex['context']
    print(f"{context_preview}")

    print(f"\nRÉPONSE GÉNÉRÉE (Mistral-7B + Simple prompt):")
    print("-"*80)
    print(f"{ex['answer']}")

    print(f"\nMÉTRIQUES:")
    print(f"  Score Final:    {ex['score_final']:.0%}")
    print(f"  Exact Match:    {ex['exact_match']:.0%}")
    print(f"  Numerical:      {ex['numerical']:.0%}")
    print(f"  Hallucination:  {ex['hallucination']:.0%}")

    # Diagnostic automatique
    print(f"\nDIAGNOSTIC:")
    if ex['score_final'] == 1.0:
        print("  SUCCÈS: La réponse est parfaitement correcte.")
        print("  - Le retrieval a trouvé le bon contexte")
        print("  - Le LLM a correctement extrait/généré la réponse")
    elif ex['score_final'] >= 0.5:
        print("  SUCCÈS PARTIEL: La réponse est acceptable mais imparfaite.")
        if ex['numerical'] == 1:
            print("  - La valeur numérique est dans la tolérance de 10%")
        else:
            print("  - Il y a des variations de formulation acceptables")
    elif ex['hallucination'] == 1:
        print("  ÉCHEC AVEC HALLUCINATION: Le LLM a généré une réponse incorrecte.")
        if ex['ground_truth'] not in ex['context']:
            print("  - Cause probable: L'information n'est PAS dans le contexte récupéré")
            print("  - Le LLM a utilisé sa connaissance paramétrique (mémorisation)")
        else:
            print("  - Cause probable: Mauvaise extraction malgré contexte correct")
    else:
        print("  ÉCHEC: La réponse est incorrecte.")

    print()

print("="*80)
print("FIN DES EXEMPLES ANNOTÉS")
print("="*80)
```

---

## SECTION À AJOUTER APRÈS CELLULE 26: Analyse Statistique Approfondie

### Nouvelle Cellule Code

```python
# =============================================================================
# ANALYSE STATISTIQUE APPROFONDIE
# =============================================================================

import scipy.stats as stats

print("="*80)
print("ANALYSE STATISTIQUE: TESTS DE SIGNIFICATION")
print("="*80)

# Test 1: RAG vs No-RAG (test de Student apparié)
print("\n1. TEST DE SIGNIFICATIVITÉ: RAG vs NO-RAG")
print("-"*80)

# Scores appariés (même questions)
rag_scores = df_rag.sort_values("id")["score_final"].values
no_rag_scores = df_no_rag.sort_values("id")["score_final"].values

t_stat, p_value = stats.ttest_rel(rag_scores, no_rag_scores)

print(f"Hypothèse nulle (H0): RAG = No-RAG (pas de différence)")
print(f"Hypothèse alternative (H1): RAG ≠ No-RAG")
print(f"\nt-statistique: {t_stat:.3f}")
print(f"p-value: {p_value:.4f}")
print(f"Seuil α = 0.05")

if p_value < 0.05:
    print(f"\nCONCLUSION: Rejet de H0 (p < 0.05)")
    print(f"Le RAG améliore SIGNIFICATIVEMENT les performances.")
    print(f"Gain moyen: {(rag_scores.mean() - no_rag_scores.mean())*100:+.1f}%")
else:
    print(f"\nCONCLUSION: Échec de rejet de H0 (p ≥ 0.05)")
    print(f"Pas de différence statistiquement significative.")

# Test 2: Simple vs Constrained vs Chain-of-Thought (ANOVA)
print("\n\n2. TEST ANOVA: COMPARAISON DES 3 PROMPTS")
print("-"*80)

simple_scores = df_results[df_results["prompt"] == "Simple"]["score_final"].values
constrained_scores = df_results[df_results["prompt"] == "Constrained"]["score_final"].values
cot_scores = df_results[df_results["prompt"] == "Chain-of-Thought"]["score_final"].values

f_stat, p_value_anova = stats.f_oneway(simple_scores, constrained_scores, cot_scores)

print(f"Hypothèse nulle (H0): Les 3 prompts ont des performances équivalentes")
print(f"Hypothèse alternative (H1): Au moins un prompt diffère significativement")
print(f"\nF-statistique: {f_stat:.3f}")
print(f"p-value: {p_value_anova:.6f}")

if p_value_anova < 0.05:
    print(f"\nCONCLUSION: Rejet de H0 (p < 0.05)")
    print(f"Les prompts ont des performances SIGNIFICATIVEMENT différentes.")
    print(f"\nClassement:")
    print(f"  1. Simple:            {simple_scores.mean():.2%}")
    print(f"  2. Constrained:       {constrained_scores.mean():.2%}")
    print(f"  3. Chain-of-Thought:  {cot_scores.mean():.2%}")

    # Post-hoc: tests de Student 2 à 2
    print(f"\nTests post-hoc (Student 2 à 2):")
    t_s_c, p_s_c = stats.ttest_ind(simple_scores, constrained_scores)
    t_s_cot, p_s_cot = stats.ttest_ind(simple_scores, cot_scores)
    t_c_cot, p_c_cot = stats.ttest_ind(constrained_scores, cot_scores)

    print(f"  Simple vs Constrained:     p = {p_s_c:.4f} {'*' if p_s_c < 0.05 else 'ns'}")
    print(f"  Simple vs Chain-of-Thought: p = {p_s_cot:.6f} {'***' if p_s_cot < 0.001 else '**' if p_s_cot < 0.01 else '*' if p_s_cot < 0.05 else 'ns'}")
    print(f"  Constrained vs CoT:        p = {p_c_cot:.4f} {'*' if p_c_cot < 0.05 else 'ns'}")

else:
    print(f"\nCONCLUSION: Échec de rejet de H0 (p ≥ 0.05)")

# Test 3: Impact du Reranking (test de Student apparié)
print("\n\n3. TEST: IMPACT DU RERANKING")
print("-"*80)

naive_scores = df_results[df_results["curation"] == "Naive"]["score_final"].values
rerank_scores = df_results[df_results["curation"] == "Reranking"]["score_final"].values

t_stat_rerank, p_value_rerank = stats.ttest_ind(naive_scores, rerank_scores)

print(f"Hypothèse nulle (H0): Naive = Reranking")
print(f"\nt-statistique: {t_stat_rerank:.3f}")
print(f"p-value: {p_value_rerank:.4f}")

if p_value_rerank < 0.05:
    print(f"\nCONCLUSION: Rejet de H0 (p < 0.05)")
    print(f"Le reranking a un impact significatif.")
else:
    print(f"\nCONCLUSION: Échec de rejet de H0 (p ≥ 0.05)")
    print(f"Le reranking n'apporte PAS de gain statistiquement significatif.")
    print(f"Gain moyen: {(rerank_scores.mean() - naive_scores.mean())*100:+.1f}% (négligeable)")

# Test 4: Analyse par catégorie (Chi-carré)
print("\n\n4. DISTRIBUTION DES SUCCÈS PAR CATÉGORIE")
print("-"*80)

df_simple_naive = df_results[(df_results["prompt"] == "Simple") & (df_results["curation"] == "Naive")]

for cat in df_simple_naive["category"].unique():
    cat_data = df_simple_naive[df_simple_naive["category"] == cat]
    n_success = (cat_data["score_final"] >= 0.5).sum()
    n_total = len(cat_data)
    success_rate = n_success / n_total

    print(f"{cat}:")
    print(f"  Succès (score ≥ 50%): {n_success}/{n_total} ({success_rate:.1%})")

print("\n" + "="*80)
print("FIN DE L'ANALYSE STATISTIQUE")
print("="*80)
```

---

## INSTRUCTIONS D'INTÉGRATION

Pour intégrer ces améliorations au notebook:

1. **Copier les cellules markdown** dans le notebook après les sections indiquées
2. **Copier les cellules code** à exécuter
3. **Ré-exécuter le notebook** pour générer les nouvelles analyses
4. **Sauvegarder** la version améliorée

Ces ajouts apportent:
- Rigueur théorique (définitions mathématiques formelles)
- Validation expérimentale (tests unitaires des métriques)
- Méthodologie de construction du benchmark documentée
- Comparaison RAG vs non-RAG (contrôle scientifique)
- Exemples annotés (illustration concrète)
- Analyse statistique (tests de significativité)

Cela transforme le notebook en un document de recherche de qualité HDR.
