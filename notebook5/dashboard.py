import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Configuration page
st.set_page_config(page_title="GeoQA Benchmark - N1+N2+N3", layout="wide")

# Charger donnees des 3 notebooks
@st.cache_data
def load_data():
    df1 = pd.read_csv('results_llm_comparison.csv')
    df2 = pd.read_csv('results_retrieval.csv')
    df3 = pd.read_csv('results_complete.csv')
    return df1, df2, df3

df_n1, df_n2, df_n3 = load_data()

# Titre principal
st.title("GeoQA Benchmark - Notebook 1 + 2 + 3")
st.markdown("Evaluation complete : LLMs + Retrieval + RAG Optimization")

# Navigation sidebar
st.sidebar.title("Navigation")
page = st.sidebar.radio("Choisir une page", [
    "Vue d'ensemble",
    "Notebook 1 - LLMs",
    "Notebook 2 - Retrieval",
    "Notebook 3 - RAG"
])

# PAGE 1 : VUE D'ENSEMBLE
if page == "Vue d'ensemble":
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Questions N1", len(df_n1['id'].unique()))
    
    with col2:
        st.metric("Resultats N2", len(df_n2))
    
    with col3:
        st.metric("Resultats N3", len(df_n3))
    
    with col4:
        best_model_n1 = df_n1.groupby('model')['exact_match'].mean().idxmax()
        st.metric("Meilleur modele", best_model_n1)
    
    st.markdown("---")
    
    # Comparaison N1 vs N3
    st.subheader("Comparaison : LLM seul vs RAG")
    
    acc_n1_overall = df_n1['exact_match'].mean()
    acc_n3_overall = df_n3['exact_match'].mean()
    
    comparison_data = pd.DataFrame({
        'Approche': ['LLM seul (N1)', 'RAG Optimise (N3)'],
        'Accuracy': [acc_n1_overall, acc_n3_overall]
    })
    
    fig_comp = px.bar(
        comparison_data,
        x='Approche',
        y='Accuracy',
        title='Comparaison : LLM seul vs RAG',
        color='Approche',
        color_discrete_map={'LLM seul (N1)': '#2E86AB', 'RAG Optimise (N3)': '#F18F01'},
        text='Accuracy'
    )
    fig_comp.update_traces(textposition='outside', texttemplate='%{y:.1%}')
    fig_comp.update_layout(height=400, yaxis_title="Accuracy", xaxis_title="")
    st.plotly_chart(fig_comp, use_container_width=True)
    
    st.markdown("---")
    
    # Metriques RAGAS
    st.subheader("Metriques RAGAS (Notebook 3)")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        avg_faith = df_n3['faithfulness'].mean()
        st.metric("Faithfulness", f"{avg_faith:.3f}")
    
    with col2:
        avg_relevancy = df_n3['answer_relevancy'].mean()
        st.metric("Answer Relevancy", f"{avg_relevancy:.3f}")
    
    with col3:
        avg_accuracy = df_n3['exact_match'].mean()
        st.metric("Exact Match", f"{avg_accuracy:.1%}")
    
    with col4:
        avg_f1 = df_n3['f1'].mean()
        st.metric("F1 Score", f"{avg_f1:.3f}")

# PAGE 2 : NOTEBOOK 1 - LLMs
elif page == "Notebook 1 - LLMs":
    
    st.subheader("Notebook 1 - Evaluation LLMs")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Questions", len(df_n1['id'].unique()))
    
    with col2:
        best_model = df_n1.groupby('model')['exact_match'].mean().idxmax()
        st.metric("Meilleur modele", best_model)
    
    with col3:
        best_acc = df_n1.groupby('model')['exact_match'].mean().max()
        st.metric("Accuracy max", f"{best_acc:.1%}")
    
    st.markdown("---")
    
    # Performance par modele
    st.subheader("Performance par Modele")
    
    perf_data = df_n1.groupby('model').agg({
        'exact_match': 'mean',
        'f1': 'mean'
    }).reset_index().sort_values('exact_match', ascending=False)
    
    fig1 = go.Figure()
    fig1.add_trace(go.Bar(
        name='Exact Match',
        x=perf_data['model'],
        y=perf_data['exact_match'],
        marker_color='#2E86AB'
    ))
    fig1.add_trace(go.Bar(
        name='F1-Score',
        x=perf_data['model'],
        y=perf_data['f1'],
        marker_color='#A23B72'
    ))
    
    fig1.update_layout(barmode='group', yaxis_title="Score", height=400)
    st.plotly_chart(fig1, use_container_width=True)
    
    st.markdown("---")
    
    # Heatmap par categorie
    st.subheader("Performance par Categorie")
    
    heatmap_data = df_n1.pivot_table(
        values='exact_match',
        index='model',
        columns='category',
        aggfunc='mean'
    )
    
    fig_heat = px.imshow(
        heatmap_data,
        labels=dict(x="Categorie", y="Modele", color="Accuracy"),
        color_continuous_scale='RdYlGn',
        title='Heatmap : Modeles x Categories'
    )
    fig_heat.update_layout(height=400)
    st.plotly_chart(fig_heat, use_container_width=True)
    
    st.markdown("---")
    
    # Explorer les questions
    st.subheader("Explorer les Questions")
    
    col1, col2 = st.columns(2)
    
    with col1:
        selected_model = st.selectbox("Selectionner modele", df_n1['model'].unique(), key="n1_model")
    
    with col2:
        question_ids = sorted(df_n1[df_n1['model'] == selected_model]['id'].unique())
        selected_q_id = st.selectbox("Selectionner question", question_ids, key="n1_question")
    
    row = df_n1[(df_n1['model'] == selected_model) & (df_n1['id'] == selected_q_id)].iloc[0]
    
    st.markdown(f"### {row['question']}")
    st.markdown(f"**Categorie :** `{row['category']}`")
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Reponse attendue**")
        st.info(row['ground_truth'])
    
    with col2:
        st.markdown(f"**Reponse ({selected_model})**")
        if row['exact_match'] == 1.0:
            st.success(row['prediction'])
        else:
            st.error(row['prediction'])

# PAGE 3 : NOTEBOOK 2 - RETRIEVAL
elif page == "Notebook 2 - Retrieval":
    
    st.subheader("Notebook 2 - Resultats Retrieval")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Resultats", len(df_n2))
    
    with col2:
        best_hit = df_n2['hit_rate'].max()
        st.metric("Hit Rate max", f"{best_hit:.2%}")
    
    with col3:
        best_precision = df_n2['precision'].max()
        st.metric("Precision max", f"{best_precision:.2%}")
    
    st.markdown("---")
    
    # Hit Rate par embedding
    st.subheader("Hit Rate par Embedding & Top-K")
    
    fig_hit = px.bar(
        df_n2,
        x='top_k',
        y='hit_rate',
        color='model',
        barmode='group',
        title='Hit Rate selon Top-K et Embedding'
    )
    st.plotly_chart(fig_hit, use_container_width=True)
    
    st.markdown("---")
    
    # Tableau details
    st.subheader("Details Retrieval")
    
    st.dataframe(df_n2[['model', 'top_k', 'hit_rate', 'precision', 'recall', 'mrr']])

# PAGE 4 : NOTEBOOK 3 - RAG
elif page == "Notebook 3 - RAG":
    
    st.subheader("Notebook 3 - Optimisation RAG")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Resultats", len(df_n3))
    
    with col2:
        avg_faith = df_n3['faithfulness'].mean()
        st.metric("Faithfulness", f"{avg_faith:.3f}")
    
    with col3:
        avg_relevancy = df_n3['answer_relevancy'].mean()
        st.metric("Answer Relevancy", f"{avg_relevancy:.3f}")
    
    with col4:
        avg_exact = df_n3['exact_match'].mean()
        st.metric("Exact Match", f"{avg_exact:.1%}")
    
    st.markdown("---")
    
    # Performance par Prompt
    st.subheader("Performance par Prompt")
    
    perf_prompt = df_n3.groupby('prompt').agg({
        'exact_match': 'mean',
        'f1': 'mean',
        'faithfulness': 'mean',
        'answer_relevancy': 'mean'
    }).reset_index()
    
    fig_prompt = px.bar(
        perf_prompt,
        x='prompt',
        y=['exact_match', 'f1'],
        barmode='group',
        title='Accuracy & F1 par Prompt'
    )
    st.plotly_chart(fig_prompt, use_container_width=True)
    
    st.markdown("---")
    
    # Performance par Curation
    st.subheader("Performance par Curation")
    
    perf_curation = df_n3.groupby('curation').agg({
        'exact_match': 'mean',
        'faithfulness': 'mean',
        'answer_relevancy': 'mean'
    }).reset_index()
    
    fig_curation = px.bar(
        perf_curation,
        x='curation',
        y=['exact_match', 'faithfulness', 'answer_relevancy'],
        barmode='group',
        title='Metriques par Curation'
    )
    st.plotly_chart(fig_curation, use_container_width=True)
    
    st.markdown("---")
    
    # Apercu des resultats
    st.subheader("Apercu des Resultats")
    
    display_cols = ['id', 'question', 'prompt', 'curation', 'exact_match', 'f1', 'faithfulness', 'answer_relevancy']
    st.dataframe(df_n3[display_cols].head(15))

# Sidebar Telechargement
st.sidebar.markdown("---")
st.sidebar.markdown("### Telechargement")

csv1 = df_n1.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="N1 - LLMs CSV",
    data=csv1,
    file_name='results_llm_comparison.csv',
    mime='text/csv'
)

csv2 = df_n2.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="N2 - Retrieval CSV",
    data=csv2,
    file_name='results_retrieval.csv',
    mime='text/csv'
)

csv3 = df_n3.to_csv(index=False).encode('utf-8')
st.sidebar.download_button(
    label="N3 - RAG CSV",
    data=csv3,
    file_name='results_complete.csv',
    mime='text/csv'
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
    ### A propos
    GeoQA Benchmark - Notebooks 1+2+3
    
    Notebook 1 : 3 LLMs testes
    Notebook 2 : Retrieval evalue
    Notebook 3 : RAG optimise
    
    100 questions geographiques
    4 categories
    Metriques completes
""")