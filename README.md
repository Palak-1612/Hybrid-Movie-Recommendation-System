# CineMatch: Hybrid Movie Recommendation System

A movie recommender for **Hollywood and Bollywood** movies. It combines content-based and collaborative filtering into one hybrid score, and comes with a Streamlit web app.

Built during my Machine Learning internship at Ducat School of AI (Python with Machine Learning), June to July 2026.

## Features
- **Hybrid score:** `Score = α × Content + (1 − α) × Collab`
- **Content-based:** TF-IDF on overview, tagline, genres, keywords, cast and director, then cosine similarity
- **Collaborative:** a movie-to-movie graph built from TMDB audience-behaviour recommendations, then cosine similarity
- **Quality score:** a small (10%) weight for the movie's rating
- **App controls:** movie picker, content weight (α) slider, number of recommendations, and a region filter (Both, Mixed 50-50, Hollywood only, Bollywood only)
- **Movie cards:** poster, rating, match %, genres, overview, director and cast

## Project versions
| Version | Folder / files | Dataset |
|---|---|---|
| Version 1 | `app.py`, `*.pkl` (in the main folder) | MovieLens Latest Small |
| Version 2 (final) | `Movie Recommender System/` | TMDB API (Hollywood + Bollywood, about 2,400 movies) |

MovieLens has almost no Bollywood data, so the final version uses the TMDB API.

## Tech stack
Python, Pandas, NumPy, Scikit-learn, Streamlit, TMDB API

## How to run (Version 2)
1. Go to the project folder and install the libraries:
   ```
   cd "Movie Recommender System"
   pip install -r requirements.txt
   ```
2. Start the app (the data files are already included):
   ```
   streamlit run app.py
   ```

### Rebuild the data (optional)
1. Get a free API key from [TMDB](https://www.themoviedb.org/documentation/api).
2. Create a file named `.env` inside `Movie Recommender System/` and add:
   ```
   TMDB_API_KEY=your_key_here
   ```
3. Run:
   ```
   python fetch_data.py     # downloads the movie data
   python build_model.py    # builds the similarity matrices
   ```

## Project files (Version 2)
| File | What it does |
|---|---|
| `fetch_data.py` | Downloads movies, cast, director and recommendations from TMDB |
| `build_model.py` | Builds the content, collaborative and quality matrices |
| `app.py` | CineMatch Streamlit web app |
| `hybrid_recommender.ipynb` | Notebook for the MovieLens version |
| `.streamlit/config.toml` | App theme |

## Dataset credits
- Movie data and posters: [TMDB](https://www.themoviedb.org/). This project uses the TMDB API but is not endorsed or certified by TMDB.
- Version 1 uses the [MovieLens](https://grouplens.org/datasets/movielens/) dataset by GroupLens.

## Limitations and future scope
- No formal accuracy test yet (planned: Precision@K and RMSE)
- The collaborative signal comes from TMDB, not from my own users
- A TMDB API key and internet are needed to rebuild the data
- Future work: user login and history, online deployment

## Author
Palak Singh, B.Tech Computer Science and Engineering, Prasad Institute of Technology