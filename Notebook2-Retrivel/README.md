**# GeoR2LLMs - Notebook 2: Retrieval Comparison**



**Geographic Question-Answering with RAG: Comprehensive evaluation of embedding models for retrieval.**



**## Project Overview**



**This repository contains a complete implementation and evaluation of retrieval methods for geographic question-answering using Retrieval-Augmented Generation (RAG).**



**Key Results:**

**- ✅ 98.8% Hit Rate@5 with E5 embeddings**

**- ✅ 0.979 MRR (Mean Reciprocal Rank)**

**- ✅ 8 configurations tested (4 models × 2 chunk sizes)**

**- ✅ 80 geographic questions evaluated**



**## 📊 Quick Stats**



**| Metric       | E5 (Best) | MPNet | MiniLM | TF-IDF |**

**|--------------|-----------|-------|--------|--------|**

**| Hit Rate@5   | 98.8%     | 98.8% | 98.8%  | 95.0%  |**

**| MRR          | 0.979     | 0.964 | 0.960  | 0.890  |**

**| Latency (ms) | 25        | 23    | 15     | 8      |**



**##  Quick Start**





**### Run Notebooks**

**1. Phase 1: - Build Wikipedia corpus**

**2. Phase 2: - Create embeddings \& indexes**

**3. Phase 3: - Evaluate retrieval**



**## 📁 Repository Structure**



**- `notebook/` - Jupyter notebook (3 phases)**

**- `data/` - Wikipedia corpus \& questions**

**- `embeddings/` - Embeddings \& FAISS indexes**

**- `results/` - Metrics \& visualizations**

**- `rapport/` - LaTeX \& PDF rapport**



**## 🔬 Methodology**



**1. \*\*Corpus:\*\* 40 Wikipedia articles (French geography)**

**2. \*\*Chunking:\*\* 2 configurations (512 chars, 512 tokens)**

**3. \*\*Models:\*\* MiniLM, MPNet, E5, TF-IDF**

**4. \*\*Evaluation:\*\* 80 questions, 4 IR metrics**



**## 📈 Key Findings**



**- ✅ \*\*E5 is the best model\*\* (0.979 MRR)**

**- ✅ \*\*Neural > TF-IDF\*\* (+3-4% Hit Rate, +8-9% MRR)**

**- ✅ \*\*512 chars > 512 tokens\*\* (marginal, ~1-2%)**

**- ✅ \*\*Top-5 is optimal\*\* (98.8% accuracy)**



**## 👤 Author**



**Osama BAAZZI**  

**November 2025**



**## 📜 License**



**MIT License**

