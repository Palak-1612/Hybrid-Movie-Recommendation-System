"""
Step 2: Build the hybrid model (Content-Based + Collaborative).
Run:  python build_model.py
Input : movies_raw.json
Output: movies.pkl, content_sim.npy, collab_sim.npy, quality.npy
"""
import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

base = Path(__file__).parent

# ---------- 1. Load + clean ----------
raw = json.loads((base / "movies_raw.json").read_text(encoding="utf-8"))
movies = pd.DataFrame(raw).drop_duplicates("id")
movies = movies[movies["poster_path"] != ""]          # keep only movies that have a poster
movies = movies[movies["title"] != ""].reset_index(drop=True)
print("Total movies:", len(movies))
print(movies["industry"].value_counts().to_string())


def squash(items):
    """['Shah Rukh Khan', 'Kajol'] -> 'shahrukhkhan kajol' (so each name becomes a single token)"""
    return " ".join(x.replace(" ", "").replace("-", "").lower() for x in items)


# ---------- 2. Content-Based ----------
movies["content"] = (
    movies["overview"].fillna("").str.lower() + " "
    + movies["tagline"].fillna("").str.lower() + " "
    + (movies["genres"].apply(squash) + " ") * 3
    + movies["keywords"].apply(squash) + " "
    + (movies["cast"].apply(squash) + " ") * 2
    + (movies["director"].apply(lambda d: squash([d])) + " ") * 2
)

tfidf = TfidfVectorizer(stop_words="english")
tfidf_matrix = tfidf.fit_transform(movies["content"])
content_sim = cosine_similarity(tfidf_matrix).astype("float32")

# ---------- 3. Collaborative (TMDB audience-behaviour graph) ----------
# TMDB "recommendations" are based on audience behaviour (which movies people watch/like together).
# We use them to build a movie-to-movie graph.
id_to_idx = {mid: i for i, mid in enumerate(movies["id"])}
n = len(movies)
A = np.zeros((n, n), dtype="float32")
for i, recs in enumerate(movies["recs"]):
    for rank, rid in enumerate(recs):
        j = id_to_idx.get(rid)
        if j is not None and j != i:
            A[i, j] += 1.0 - rank / (len(recs) + 1)   # higher-ranked recommendation gets more weight

A = A + A.T + np.eye(n, dtype="float32")
collab_sim = cosine_similarity(A).astype("float32")

# ---------- 4. Quality score (weighted rating, industry-wise) ----------
quality = np.zeros(n, dtype="float32")
for ind, g in movies.groupby("industry"):
    C = g["vote_average"].mean()
    m = g["vote_count"].median()
    v, R = g["vote_count"], g["vote_average"]
    quality[g.index] = (v / (v + m) * R + m / (v + m) * C).values
quality = (quality - quality.min()) / (quality.max() - quality.min() + 1e-9)

# ---------- 5. Save ----------
keep = ["id", "title", "year", "genres", "overview", "poster_path",
        "industry", "vote_average", "cast", "director"]
pickle.dump(movies[keep], open(base / "movies.pkl", "wb"))
np.save(base / "content_sim.npy", content_sim)
np.save(base / "collab_sim.npy", collab_sim)
np.save(base / "quality.npy", quality)
print("Model saved! Now run: streamlit run app.py")