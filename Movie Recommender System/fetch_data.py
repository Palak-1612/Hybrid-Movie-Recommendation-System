"""
Step 1: Download Hollywood (English) and Bollywood (Hindi) movies from TMDB.
Run:  python fetch_data.py
Output: movies_raw.json (in the same folder)
Needs a .env file with:  TMDB_API_KEY=your_key
"""
import json
import os
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from dotenv import load_dotenv

# The TMDB API key is read from the .env file (never write it in the code)
load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")

BASE = "https://api.themoviedb.org/3"
OUT = Path(__file__).parent / "movies_raw.json"

# (language code, industry, max pages (20 movies/page), minimum votes)
TARGETS = [
    ("en", "Hollywood", 75, 1500),
    ("hi", "Bollywood", 50, 30),
]

session = requests.Session()


def get(path, **params):
    params["api_key"] = API_KEY
    for attempt in range(4):
        try:
            r = session.get(BASE + path, params=params, timeout=20)
            if r.status_code == 429:  # rate limit
                time.sleep(2)
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(1.5 * (attempt + 1))
    return None


def discover_ids(lang, pages, min_votes):
    ids = []
    for p in range(1, pages + 1):
        data = get(
            "/discover/movie",
            with_original_language=lang,
            sort_by="vote_count.desc",
            include_adult="false",
            page=p,
            **{"vote_count.gte": min_votes},
        )
        if not data or not data.get("results"):
            break
        ids += [m["id"] for m in data["results"]]
        if p >= data.get("total_pages", 1):
            break
    return ids


def fetch_details(mid, industry):
    d = get(
        f"/movie/{mid}",
        append_to_response="credits,keywords,recommendations",
        language="en-US",
    )
    if not d:
        return None
    crew = d.get("credits", {}).get("crew", [])
    director = next((c["name"] for c in crew if c.get("job") == "Director"), "")
    cast = [c["name"] for c in d.get("credits", {}).get("cast", [])[:5]]
    keywords = [k["name"] for k in d.get("keywords", {}).get("keywords", [])][:12]
    recs = [r["id"] for r in d.get("recommendations", {}).get("results", [])]
    return {
        "id": d["id"],
        "title": d.get("title", ""),
        "overview": d.get("overview", "") or "",
        "tagline": d.get("tagline", "") or "",
        "genres": [g["name"] for g in d.get("genres", [])],
        "year": (d.get("release_date") or "")[:4],
        "vote_average": d.get("vote_average", 0),
        "vote_count": d.get("vote_count", 0),
        "poster_path": d.get("poster_path") or "",
        "industry": industry,
        "cast": cast,
        "director": director,
        "keywords": keywords,
        "recs": recs,
    }


def main():
    if not API_KEY:
        print("Create a .env file first and add: TMDB_API_KEY=your_key")
        return

    done = {}
    if OUT.exists():
        done = {m["id"]: m for m in json.loads(OUT.read_text(encoding="utf-8"))}
        print(f"Resume: {len(done)} movies already saved")

    todo = []
    for lang, industry, pages, min_votes in TARGETS:
        ids = discover_ids(lang, pages, min_votes)
        print(f"{industry}: {len(ids)} movie ids found")
        todo += [(i, industry) for i in ids if i not in done]

    print(f"Downloading details for {len(todo)} movies (this may take a while)...")
    count = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(fetch_details, i, ind) for i, ind in todo]
        for f in as_completed(futures):
            res = f.result()
            if res:
                done[res["id"]] = res
            count += 1
            if count % 100 == 0:
                print(f"  {count}/{len(todo)} done")
                OUT.write_text(json.dumps(list(done.values())), encoding="utf-8")

    OUT.write_text(json.dumps(list(done.values())), encoding="utf-8")
    print(f"Done! {len(done)} movies saved -> {OUT}")


if __name__ == "__main__":
    main()
import json
import os
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("TMDB_API_KEY")
# ================================================

BASE = "https://api.themoviedb.org/3"
OUT = Path(__file__).parent / "movies_raw.json"

# (language code, industry, max pages (20 movies/page), minimum votes)
TARGETS = [
    ("en", "Hollywood", 75, 1500),
    ("hi", "Bollywood", 50, 30),
]

session = requests.Session()


def get(path, **params):
    params["api_key"] = API_KEY
    for attempt in range(4):
        try:
            r = session.get(BASE + path, params=params, timeout=20)
            if r.status_code == 429:  # rate limit
                time.sleep(2)
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(1.5 * (attempt + 1))
    return None


def discover_ids(lang, pages, min_votes):
    ids = []
    for p in range(1, pages + 1):
        data = get(
            "/discover/movie",
            with_original_language=lang,
            sort_by="vote_count.desc",
            include_adult="false",
            page=p,
            **{"vote_count.gte": min_votes},
        )
        if not data or not data.get("results"):
            break
        ids += [m["id"] for m in data["results"]]
        if p >= data.get("total_pages", 1):
            break
    return ids


def fetch_details(mid, industry):
    d = get(
        f"/movie/{mid}",
        append_to_response="credits,keywords,recommendations",
        language="en-US",
    )
    if not d:
        return None
    crew = d.get("credits", {}).get("crew", [])
    director = next((c["name"] for c in crew if c.get("job") == "Director"), "")
    cast = [c["name"] for c in d.get("credits", {}).get("cast", [])[:5]]
    keywords = [k["name"] for k in d.get("keywords", {}).get("keywords", [])][:12]
    recs = [r["id"] for r in d.get("recommendations", {}).get("results", [])]
    return {
        "id": d["id"],
        "title": d.get("title", ""),
        "overview": d.get("overview", "") or "",
        "tagline": d.get("tagline", "") or "",
        "genres": [g["name"] for g in d.get("genres", [])],
        "year": (d.get("release_date") or "")[:4],
        "vote_average": d.get("vote_average", 0),
        "vote_count": d.get("vote_count", 0),
        "poster_path": d.get("poster_path") or "",
        "industry": industry,
        "cast": cast,
        "director": director,
        "keywords": keywords,
        "recs": recs,
    }


def main():
    if API_KEY.startswith("PASTE"):
        print("Pehle fetch_data.py me apni TMDB API KEY paste karo!")
        return

    done = {}
    if OUT.exists():
        done = {m["id"]: m for m in json.loads(OUT.read_text(encoding="utf-8"))}
        print(f"Resume: {len(done)} movies already saved")

    todo = []
    for lang, industry, pages, min_votes in TARGETS:
        ids = discover_ids(lang, pages, min_votes)
        print(f"{industry}: {len(ids)} movie ids mile")
        todo += [(i, industry) for i in ids if i not in done]

    print(f"Details download hongi: {len(todo)} movies (thoda time lagega)...")
    count = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        futures = [ex.submit(fetch_details, i, ind) for i, ind in todo]
        for f in as_completed(futures):
            res = f.result()
            if res:
                done[res["id"]] = res
            count += 1
            if count % 100 == 0:
                print(f"  {count}/{len(todo)} done")
                OUT.write_text(json.dumps(list(done.values())), encoding="utf-8")

    OUT.write_text(json.dumps(list(done.values())), encoding="utf-8")
    print(f"Done! {len(done)} movies saved -> {OUT}")


if __name__ == "__main__":
    main()
