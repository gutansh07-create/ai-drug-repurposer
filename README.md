# 🧬 AI Drug Repurposer Pro

**A hackathon-winning AI tool for drug repurposing** — combines gene expression signature reversal with chemical structure similarity to suggest approved drugs for new indications.

![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![RDKit](https://img.shields.io/badge/RDKit-4B0082?style=for-the-badge)

## ✨ Features

- Interactive disease gene signature input (upload CSV or edit in-app)
- Gene expression reversal scoring
- RDKit-based chemical similarity (Morgan fingerprints + Tanimoto)
- Combined AI scoring system
- Real PubChem lookup for top candidates
- Beautiful visualizations and downloadable results
- Fully self-contained demo (works offline except PubChem)

## 🚀 Quick Start (Local)

```bash
# 1. Clone the repo
git clone https://github.com/yourusername/ai-drug-repurposer.git
cd ai-drug-repurposer

# 2. Install dependencies
pip install -r requirements.txt

# 3. Run the app
streamlit run app.py
