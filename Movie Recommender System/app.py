import html
import pickle
from pathlib import Path

import numpy as np
import streamlit as st

st.set_page_config(page_title="CineMatch | Hybrid Movie Recommender",
                   page_icon="🎬", layout="wide")

IMG = "https://image.tmdb.org/t/p/w500"
base = Path(__file__).parent
QUALITY_WEIGHT = 0.10

# ---------- Dark theme CSS ----------
st.markdown("""
<style>
.stApp { background: radial-gradient(circle at 20% 0%, #1a2140 0%, #0B0F19 45%); color:#E8EAF0; }
[data-testid="stSidebar"] { background:#0f1424; border-right:1px solid #232b45; }
h1, h2, h3 { color:#fff; letter-spacing:.3px; }
.hero { padding:6px 0 18px; }
.hero h1 { font-size:2.4rem; margin:0; }
.hero h1 span { color:#E50914; }
.hero p { color:#9aa3bd; margin:4px 0 0; }
.grid { display:grid; grid-template-columns:repeat(auto-fill,minmax(180px,1fr)); gap:20px; }
.card { background:#141A2A; border:1px solid #232b45; border-radius:14px; overflow:hidden;
        transition:transform .2s, box-shadow .2s; }
.card:hover { transform:translateY(-6px); box-shadow:0 12px 28px rgba(229,9,20,.25); border-color:#E50914; }
.card img { width:100%; aspect-ratio:2/3; object-fit:cover; display:block; }
.info { padding:10px 12px 14px; }
.t { font-weight:600; font-size:.95rem; color:#fff; line-height:1.25; }
.m { color:#9aa3bd; font-size:.8rem; margin-top:4px; }
.g { color:#7d88a8; font-size:.75rem; margin-top:4px; }
.pill { display:inline-block; font-size:.68rem; padding:2px 8px; border-radius:20px; margin-top:8px; font-weight:600; }
.holly { background:#1d3b6e; color:#8fb8ff; }
.bolly { background:#6e3a12; color:#ffc58f; }
.star { color:#f5c518; }
.match { float:right; color:#46d369; font-weight:700; font-size:.8rem; }
.sel { background:#141A2A; border:1px solid #232b45; border-radius:16px; padding:18px; }
</style>
""", unsafe_allow_html=True)


@st.cache_resource
def load():
    movies = pickle.load(open(base / "movies.pkl", "rb"))
    return (movies,
            np.load(base / "content_sim.npy"),
            np.load(base / "collab_sim.npy"),
            np.load(base / "quality.npy"))


movies, content_sim, collab_sim, quality = load()
labels = (movies["title"] + " (" + movies["year"].astype(str) + ")").tolist()
is_bolly = (movies["industry"] == "Bollywood").values


def norm(v, idx):
    v = v.copy()
    v[idx] = 0
    mx = v.max()
    return v / mx if mx > 0 else v


def recommend(idx, alpha, n, mode):
    score = alpha * norm(content_sim[idx], idx) + (1 - alpha) * norm(collab_sim[idx], idx)
    score = (1 - QUALITY_WEIGHT) * score + QUALITY_WEIGHT * quality
    score[idx] = -1
    order = np.argsort(score)[::-1]
    if mode == "Hollywood only":
        order = [i for i in order if not is_bolly[i]][:n]
    elif mode == "Bollywood only":
        order = [i for i in order if is_bolly[i]][:n]
    elif mode == "Mixed (50-50)":
        b = [i for i in order if is_bolly[i]][: (n + 1) // 2]
        h = [i for i in order if not is_bolly[i]][: n // 2]
        order = sorted(b + h, key=lambda i: -score[i])
    else:
        order = list(order[:n])
    return order, score


def card(i, score):
    r = movies.iloc[i]
    pill = "bolly" if r["industry"] == "Bollywood" else "holly"
    genres = " • ".join(r["genres"][:3])
    pct = int(max(0, min(1, score[i])) * 100)
    return f"""
    <div class="card">
      <img src="{IMG}{r['poster_path']}" loading="lazy">
      <div class="info">
        <div class="t">{html.escape(r['title'])}</div>
        <div class="m"><span class="star">★</span> {r['vote_average']:.1f} &nbsp;·&nbsp; {r['year']}
             <span class="match">{pct}%</span></div>
        <div class="g">{html.escape(genres)}</div>
        <span class="pill {pill}">{r['industry']}</span>
      </div>
    </div>"""


# ---------- UI ----------
st.markdown('<div class="hero"><h1>🎬 Cine<span>Match</span></h1>'
            '<p>Hybrid Movie Recommender · Content-Based + Collaborative · Hollywood &amp; Bollywood</p></div>',
            unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Controls")
    choice = st.selectbox("Pick a movie", labels, index=0)
    mode = st.radio("Show recommendations from",
                    ["Both", "Mixed (50-50)", "Hollywood only", "Bollywood only"])
    alpha = st.slider("Content weight", 0.0, 1.0, 0.5, 0.1,
                      help="1.0 = only Content-Based, 0.0 = only Collaborative")
    n = st.slider("Number of recommendations", 5, 20, 10)
    go = st.button("🎯 Recommend", use_container_width=True, type="primary")
    st.caption(f"Database: {len(movies)} movies "
               f"({int(is_bolly.sum())} Bollywood · {int((~is_bolly).sum())} Hollywood)")

idx = labels.index(choice)
sel = movies.iloc[idx]

c1, c2 = st.columns([1, 3])
with c1:
    st.image(f"{IMG}{sel['poster_path']}", use_container_width=True)
with c2:
    st.markdown(f"""<div class="sel">
      <h2 style="margin:0">{html.escape(sel['title'])} <small style="color:#9aa3bd">({sel['year']})</small></h2>
      <div class="m"><span class="star">★</span> {sel['vote_average']:.1f} · {' • '.join(sel['genres'])} ·
        <span class="pill {'bolly' if sel['industry']=='Bollywood' else 'holly'}">{sel['industry']}</span></div>
      <p style="margin-top:12px;color:#c3c9dc">{html.escape(sel['overview'])}</p>
      <div class="g"><b>Director:</b> {html.escape(sel['director'] or 'N/A')} &nbsp;|&nbsp;
        <b>Cast:</b> {html.escape(', '.join(sel['cast'][:4]))}</div>
    </div>""", unsafe_allow_html=True)

if go:
    order, score = recommend(idx, alpha, n, mode)
    st.subheader("🍿 You might also like")
    st.markdown('<div class="grid">' + "".join(card(i, score) for i in order) + "</div>",
                unsafe_allow_html=True)
else:
    st.info("Pick a movie from the sidebar and press recommend")
