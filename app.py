import streamlit as st
import pickle
import numpy as np
from pathlib import Path

st.set_page_config(page_title="Hybrid Movie Recommender", page_icon="🎬")

base = Path(__file__).parent   # app.py wale folder se files uthayega

movies = pickle.load(open(base / "movies.pkl", "rb"))
content_sim = pickle.load(open(base / "content_sim.pkl", "rb"))
collab_sim = pickle.load(open(base / "collab_sim.pkl", "rb"))

st.title("🎬 Hybrid Movie Recommendation System")
st.write("Content-Based + Collaborative Filtering")

selected = st.selectbox("Koi movie chuno:", movies["title"].values)

alpha = st.slider(
    "Content weight (0 = sirf Collaborative, 1 = sirf Content)",
    0.0, 1.0, 0.5, 0.1,
)
n = st.slider("Kitni recommendations chahiye?", 5, 20, 10)

if st.button("Recommend karo"):
    idx = movies[movies["title"] == selected].index[0]
    scores = alpha * content_sim[idx] + (1 - alpha) * collab_sim[idx]
    top_idx = np.argsort(scores)[::-1][1 : n + 1]

    st.subheader("Tumhare liye recommendations:")
    for i, j in enumerate(top_idx, start=1):
        st.write(f"**{i}. {movies.loc[j, 'title']}**  \n{movies.loc[j, 'genres']}")