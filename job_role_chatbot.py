import streamlit as st
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import base64

# =========================
# 🎨 Background Styling + Bold Fonts
# =========================
def set_bg(image_file):
    with open(image_file, "rb") as file:
        encoded = base64.b64encode(file.read()).decode()
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-repeat: no-repeat;
            background-attachment: fixed;
        }}
        .stApp::before {{
            content: "";
            position: fixed;
            top: 0; left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.6);  /* Dark overlay */
            z-index: -1;
        }}
        html, body, [class*="css"] {{
            font-family: 'Segoe UI', sans-serif;
            font-weight: bold;
            color: white;
        }}
        .block-container {{
            padding-top: 2rem;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# 🌆 Set background
set_bg("background.jpg")

# =========================
# 🧠 Load SentenceTransformer
# =========================
@st.cache_resource
def load_model():
    return SentenceTransformer('all-MiniLM-L6-v2')

# =========================
# 📄 Load and Clean Data
# =========================
@st.cache_data
def load_data():
    df = pd.read_csv("IT_Job_Roles_Skills.csv", encoding='ISO-8859-1')
    df.dropna(subset=["Job Title", "Job Description", "Skills"], inplace=True)
    df["Full_Info"] = (
        "Job Title: " + df["Job Title"] +
        " | Description: " + df["Job Description"] +
        " | Skills: " + df["Skills"] +
        " | Certifications: " + df["Certifications"].fillna("")
    )
    return df

# =========================
# 🔍 Embed Data
# =========================
@st.cache_data
def embed_data(df, _model):  # Note the underscore to avoid hashing issues
    return _model.encode(df["Full_Info"].tolist(), convert_to_tensor=True)

# =========================
# 🔎 Semantic Search
# =========================
def semantic_search(query, df, embeddings, model, top_k=5):
    query_embedding = model.encode(query, convert_to_tensor=True)
    scores = util.cos_sim(query_embedding, embeddings)[0]
    top_results = scores.argsort(descending=True)[:top_k]

    results = []
    for idx in top_results:
        job = df.iloc[int(idx)]
        results.append({
            "Job Title": job["Job Title"],
            "Description": job["Job Description"],
            "Skills": job["Skills"],
            "Certifications": job["Certifications"],
            "Score": float(scores[int(idx)])
        })
    return results

# =========================
# 🚀 Streamlit UI
# =========================
st.set_page_config(page_title="IT Job Role Chatbot", layout="centered")

# 🏷️ Title
st.markdown("<h1 style='text-align: center; color: white;'>🤖 IT Job Role Chatbot</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; color: #f0f0f0;'>Ask about job roles, skills, or certifications</p>", unsafe_allow_html=True)

# 🔍 Input Box
query = st.text_input("🔍 Ask a question (e.g., 'Which jobs need Python?')")

# 💬 Search Results
if query:
    with st.spinner("🔎 Searching..."):
        model = load_model()
        df = load_data()
        embeddings = embed_data(df, model)
        results = semantic_search(query, df, embeddings, model)

    st.subheader("🔎 Top Matches:")
    for res in results:
        st.markdown(f"<h3 style='color:#00ffcc; font-weight:bold'>{res['Job Title']}</h3>", unsafe_allow_html=True)
        st.markdown(f"<p><strong>📝 Description:</strong> {res['Description']}</p>", unsafe_allow_html=True)
        st.markdown(f"<p><strong>🛠️ Skills:</strong> {res['Skills']}</p>", unsafe_allow_html=True)
        st.markdown(f"<p><strong>🎓 Certifications:</strong> {res['Certifications']}</p>", unsafe_allow_html=True)
        st.markdown("---")

# 📌 Footer
st.markdown("""
    <hr style='margin-top:40px;'>
    <div style='text-align: center; color: gray; font-size: 12px'>
        developed by lasya namana- using Streamlit & Sentence Transformers
    </div>
""", unsafe_allow_html=True)
