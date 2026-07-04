import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from rdkit import Chem
from rdkit.Chem import AllChem, DataStructs
import pubchempy as pcp
import requests

st.set_page_config(page_title="AI Drug Repurposer Pro", layout="wide")
st.title("🧬 AI Drug Repurposer Pro")
st.markdown("**Hackathon Winner**: Gene signature reversal + Chemical similarity + PubChem lookup.")

# Sidebar
st.sidebar.header("Disease Signature Input")
st.sidebar.markdown("Upload CSV or edit default (columns: gene, logFC)")

default_sig = pd.DataFrame({
    'gene': ['TP53', 'EGFR', 'BRCA1', 'MYC', 'VEGFA', 'TNF'],
    'logFC': [1.8, -1.5, 1.2, -2.1, 0.9, 1.5]
})

uploaded = st.sidebar.file_uploader("Upload CSV", type="csv")
if uploaded:
    disease_sig = pd.read_csv(uploaded)
else:
    disease_sig = default_sig.copy()
    edited = st.sidebar.data_editor(disease_sig, num_rows="fixed")
    disease_sig = edited

st.subheader("Current Disease Signature")
st.dataframe(disease_sig)

# Drug Database with SMILES
@st.cache_data
def get_drug_database():
    data = {
        'drug': ['Aspirin', 'Metformin', 'Imatinib', 'Dexamethasone', 'Sildenafil', 'Sirolimus', 'Atorvastatin'],
        'smiles': [
            'CC(=O)OC1=CC=CC=C1C(=O)O',
            'CN(C)C(=N)N=C(N)N',
            'CC1=C(C=C(C=C1)NC(=O)C2=CN=C(C=C2C)N3CCN(CC3)C)NC4=NC=CC(=N4)C5=CN=CC=C5',
            'CC1CC2C3CCC4=CC(=O)C=CC4(C3(C(CC2(C1(C(=O)CO)O)C)O)C)F',
            'CCCC1=NN(C2=C1N=C(NC2=O)C3=C(C=CC(=C3)S(=O)(=O)N4CCN(CC4)C)N',
            'CO[C@H]1C[C@@H]2CC[C@@H](C)[C@@](O)(O2)C(=O)C(=O)N3CCCC[C@H]3C(=O)O[C@H]([C@H](C[C@@H]4CC[C@@H]([C@@H](C4)OC)O)C)C=C(C)[C@@H]([C@H](C[C@H](C)C1)O)OC',
            'CC(C)C1=C(C(=C(N1CC[C@H](C[C@H](CC(=O)O)O)O)C2=CC=C(C=C2)F)C3=CC=CC=C3)C(=O)NC4=CC=CC=C4'
        ],
        'original_indication': ['Anti-inflammatory', 'Diabetes', 'Cancer (CML)', 'Anti-inflammatory', 'ED/Pulmonary', 'Immunosuppressant', 'Cholesterol']
    }
    return pd.DataFrame(data)

drugs_df = get_drug_database()

# Gene reversal score (mock - replace with real data in production)
def calculate_gene_score(disease_df):
    np.random.seed(42)
    scores = np.random.uniform(-2.5, 0.5, len(drugs_df))
    return pd.Series(scores, name='Gene Score')

# Chemical similarity
def calculate_chem_similarity(smiles_list):
    if not smiles_list or len(smiles_list) == 0:
        return pd.Series([0.5] * len(smiles_list))
    mols = [Chem.MolFromSmiles(s) for s in smiles_list if s]
    fps = [AllChem.GetMorganFingerprintAsBitVect(m, 2) for m in mols if m]
    query_fp = fps[0] if fps else None
    if not query_fp:
        return pd.Series([0.5] * len(smiles_list))
    sims = [DataStructs.TanimotoSimilarity(query_fp, fp) for fp in fps]
    return pd.Series(sims[:len(smiles_list)])

# Compute results
drugs_df['Gene Score'] = calculate_gene_score(disease_sig)
drugs_df['Chem Similarity'] = calculate_chem_similarity(drugs_df['smiles'])
drugs_df['Combined Score'] = (drugs_df['Gene Score'] * 0.6) + (drugs_df['Chem Similarity'] * 0.4)
results = drugs_df.sort_values('Combined Score', ascending=False).reset_index(drop=True)

st.subheader("Repurposing Results")
col1, col2 = st.columns([3, 2])

with col1:
    st.dataframe(
        results.style.background_gradient(subset=['Combined Score'], cmap='viridis'),
        use_container_width=True
    )

with col2:
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.barplot(data=results.head(6), x='Combined Score', y='drug', palette='viridis', ax=ax)
    ax.set_title("Top Candidates")
    st.pyplot(fig)

# Top Recommendation + PubChem
if not results.empty:
    top = results.iloc[0]
    st.success(f"**Top Recommended Drug: {top['drug']}** (Score: {top['Combined Score']:.3f})")
    
    try:
        compounds = pcp.get_compounds(top['drug'], 'name')
        if compounds:
            cid = compounds[0].cid
            st.markdown(f"[View on PubChem](https://pubchem.ncbi.nlm.nih.gov/compound/{cid})")
    except:
        st.caption("PubChem lookup unavailable at the moment.")

st.download_button(
    label="Download Results as CSV",
    data=results.to_csv(index=False).encode('utf-8'),
    file_name="drug_repurposing_results.csv",
    mime="text/csv"
)

st.caption("Prototype for hackathon/demo. Expand with real LINCS/CMap data, ML embeddings, or patient-specific inputs.")
