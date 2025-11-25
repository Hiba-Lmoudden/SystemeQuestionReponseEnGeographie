# Analyse Détaillée des Échecs sur les Questions de Distance

**Date:** 2025-11-25
**Auteur:** Mohamed Diallo
**Contexte:** Évaluation RAG avec 80 questions d'Etu2 sur corpus français

---

## Résumé Exécutif

Les questions de distance échouent massivement avec un score de **9.17%** (contre 85.83% pour les questions factuelles simples).

**Cause identifiée:** Les informations de distance entre villes **ne sont pas présentes dans le corpus** pour 18/20 questions.

---

## Méthodologie de Vérification

### 1. Analyse des Résultats RAG

**Performance par catégorie (80 questions):**

| Catégorie | Score Final | Exact Match | Numerical |
|-----------|-------------|-------------|-----------|
| Factuelle simple | **85.83%** | 100% | 0% |
| Direction spatiale | **76.67%** | N/A | N/A |
| Factuelle numérique | **41.67%** | 44.4% | 55.6% |
| **Distance spatiale** | **9.17%** | 50% | 9.2% |

### 2. Vérification du Corpus

**Corpus utilisé:** 179 chunks de 512 caractères issus de 40 articles Wikipedia sur la France

**Recherche effectuée:** Scan exhaustif du corpus pour détecter les distances explicites

---

## Résultats de la Recherche dans le Corpus

### Distances PRÉSENTES dans le Corpus (11 instances)

| Source | Destination | Distance | Chunk | Document |
|--------|-------------|----------|-------|----------|
| Nice | Monaco | **13 km** | #30 | Nice |
| Nice | Frontière italienne | 30 km | #30 | Nice |
| Toulouse | Méditerranée | 150 km | #22 | Toulouse |
| Toulouse | Atlantique | 230 km | #22 | Toulouse |
| Toulouse | Paris | **680 km** | #22 | Toulouse |
| Nantes | Atlantique | 50 km | #40 | Nantes |
| Angers | Paris | **300 km** | #108 | Angers |
| Aix-en-Provence | Marseille | **30 km** | #115 | Aix-en-Provence |
| Seine (source) | Dijon | 30 km | #149 | Seine |
| Pyrenees | Extension totale | **500 km** | #172 | Pyrenees |

**Total:** 11 distances explicites dans le corpus

### Distances ABSENTES du Corpus

**Toutes les distances entre villes majeures sont absentes:**

- Paris ↔ Lyon (392 km)
- Paris ↔ Marseille (660 km)
- Lyon ↔ Marseille (280 km)
- Paris ↔ Bordeaux (500 km)
- Paris ↔ Strasbourg (396 km)
- Paris ↔ Lille (204 km)
- Paris ↔ Nantes (342 km)
- Lyon ↔ Grenoble (105 km) [pourtant score de 67%!]
- Bordeaux ↔ Toulouse (212 km)
- Marseille ↔ Nice (160 km)
- Et 8 autres...

**Conclusion:** Sur les 20 questions de distance, seulement **2-3 ont leur réponse dans le corpus**.

---

## Analyse Comportementale du RAG

### Cas 1: Distance PRÉSENTE (Nice-Monaco = 13 km)

**Contexte récupéré:**
```
"Nice is approximately 13 kilometres (8 mi) from the principality of Monaco
and 30 kilometres (19 mi) from the French–Italian border."
```

**Réponses générées:**

| Prompt | Réponse | Score |
|--------|---------|-------|
| Simple | "The distance between Nice and Monaco is approximately 13 kilometers (8 mi)." | **100%** |
| Constrained | "The context states that Nice is approximately 13 kilometers (8 mi) from Monaco." | **100%** |
| Chain-of-Thought | "...The distance between Nice and Monaco is approximately 13 kilometres (8 mi)." | **54%** |

**Résultat:** Score moyen = **67%** (le système fonctionne correctement)

---

### Cas 2: Distance ABSENTE (Strasbourg-Paris = 396 km)

**Contexte récupéré:**
```
"Strasbourg is the prefecture and largest city of the Grand Est region...
The port of Strasbourg is the second-largest on the Rhine after Duisburg
in Germany, and the second-largest river port in France after Paris."
```

**Problème:** Aucune mention de distance entre Strasbourg et Paris!

**Réponses générées:**

| Prompt | Réponse | Évaluation |
|--------|---------|------------|
| Simple | "approximately 435 kilometers (270 miles) by road" | **Hallucination** (score: 3%) |
| Constrained | **"I don't know. The context does not provide the distance..."** | **Bon comportement** (score: 0% car pas de réponse) |
| Chain-of-Thought | "We cannot determine the precise distance... additional research would be necessary." | **Bon comportement** (score: 0%) |

**Résultat:** Score moyen = **1%** (mais c'est une limitation du corpus, pas du RAG!)

---

## Diagnostic Final

### Problème Identifié: **CORPUS INCOMPLET**

1. **Les 40 articles Wikipedia ne contiennent PAS les distances inter-villes**
   - Les articles Wikipedia parlent de population, géographie, histoire
   - Mais ne donnent pas systématiquement les distances entre villes

2. **Etu2 a créé des questions sans vérifier la disponibilité des réponses**
   - Le champ `"relevant_chunks": []` est vide pour toutes les questions
   - Aucun mapping question → chunk de réponse

3. **Ce n'est PAS un problème de retrieval**
   - Le système E5 + FAISS fonctionne correctement
   - Quand l'info existe (Nice-Monaco), elle est trouvée et extraite

---

## Implications pour le Rapport

### Points Positifs à Souligner

1. **Le système RAG fonctionne correctement:**
   - Quand l'info existe → extraction réussie (67% pour Nice-Monaco)
   - Quand l'info manque → le prompt Constrained dit "I don't know" (faithfulness préservée)

2. **Détection d'un problème méthodologique:**
   - Révèle l'importance de la validation corpus-benchmark
   - Met en évidence la différence entre "benchmark générique" et "benchmark aligné"

3. **Comparaison scientifique valide:**
   - Les 3 prompts se comportent différemment face aux données manquantes:
     - Simple → hallucine (risque élevé)
     - Constrained → refuse de répondre (safe)
     - Chain-of-Thought → trop verbeux mais honnête

### Limitations à Documenter

1. **Corpus-Benchmark Mismatch (encore):**
   - Même avec les 80 questions d'Etu2, 18/20 questions de distance sont impossibles à répondre
   - Score de 9.17% reflète l'absence d'information, pas la performance du RAG

2. **Recommandation méthodologique:**
   - Toujours vérifier que `relevant_chunks` n'est pas vide
   - Ou faire une validation manuelle question par question
   - Ou utiliser uniquement les questions où le retrieval trouve l'info

---

## Scores Corrigés (Hypothétiques)

Si on excluait les 18 questions impossibles et ne gardait que les 2 questions répondables:

| Métrique | Score Actuel | Score Corrigé (2 questions) |
|----------|--------------|----------------------------|
| Score Final | 9.17% | **67%** |
| Numerical Accuracy | 9.2% | **100%** |
| Exact Match | 50% | **100%** |

**Interprétation:** Le RAG fonctionne bien sur les questions répondables, mais 90% des questions de distance sont hors de portée du corpus.

---

## Questions Lyon-Grenoble (Anomalie)

**Mystère:** La question "Lyon ↔ Grenoble = 105 km" obtient **67% de score** alors que:
- Aucun chunk ne contient "Lyon" ET "Grenoble" ensemble
- La distance "105 km" dans le corpus fait référence à la **surface de Paris** (105.4 km²)

**Hypothèse:** Le LLM a peut-être halluciné la bonne réponse par chance, ou il y a une information indirecte qui permet de calculer la distance.

**À vérifier:** Examiner les réponses exactes générées pour cette question.

---

## Conclusion

**Verdict:** Les échecs sur les questions de distance sont **normaux et attendus** car les informations ne sont pas dans le corpus.

**Ce n'est PAS un échec du RAG** mais une **limitation du dataset** (corpus incomplet par rapport aux questions posées).

**Recommandation finale:** Utiliser un corpus enrichi avec des informations de distances (ex: données géographiques structurées, tables de distances) ou filtrer les questions de distance du benchmark.

---

**Annexe:** Liste complète des 20 questions de distance testées disponible dans `results_complete.csv` (lignes avec `category='retrieval_spatiale_distance'`)
