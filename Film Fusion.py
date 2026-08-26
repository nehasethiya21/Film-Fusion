import os
import requests
import json
from flask import Flask, request, render_template, redirect, url_for
import webbrowser
from Recomender import Recomend
from tmdb import tmdb_get, tmdb_search_movies, get_trending
from Vector_Recomendation import load_or_preprocess_data, get_mashup_recommendations
import time


app = Flask(__name__)
app.debug = False

# Loaded once at startup so /mashup doesn't re-read the .npy files on every request
MOVIE_EMBEDDINGS, MOVIE_TITLES = load_or_preprocess_data()


@app.route("/", methods=["GET"])
def index():
    trends = []
    for t in get_trending():
        if t and t.get('media_type') == 'movie':
            trends.append(t)
    return render_template("index.html", query="", trending=trends[:10], results=None)


@app.route("/search", methods=["POST"])
def search_post():
    query = request.form.get("query", "").strip()
    if not query:
        return redirect(url_for("index"))
    results = tmdb_search_movies(query, page=1)
    if "error" in results:
        return render_template("error.html", message=results["error"])
    return render_template(
        "results.html",
        results=results["results"][:12],
        query=query,
        current_page=1,
        total_pages=results["total_pages"]
    )


@app.route("/search_by_name")
def movie_search():
    return render_template("testing.html", query="")


@app.route("/mashup", methods=["GET", "POST"])
def mashup():
    if request.method == "GET":
        return render_template("mashup.html", error=None, movie1="", movie2="", results=None)

    movie1 = request.form.get("movie1", "").strip()
    movie2 = request.form.get("movie2", "").strip()

    if not movie1 or not movie2:
        return render_template(
            "mashup.html",
            error="Please enter two movie titles.",
            movie1=movie1, movie2=movie2, results=None
        )

    print(f"\n[Mashup] Fusing: '{movie1}' × '{movie2}'")
    df, error = get_mashup_recommendations(movie1, movie2, MOVIE_EMBEDDINGS, MOVIE_TITLES, top_n=8)

    if error:
        print(f"[Mashup] Error: {error}")
        return render_template("mashup.html", error=error, movie1=movie1, movie2=movie2, results=None)

    results = []
    for _, row in df.iterrows():
        try:
            search_results = tmdb_get(
                "/search/movie",
                params={"query": row["title"], "page": 1}
            ).get("results", [])
            if search_results:
                movie = search_results[0]
                movie["similarity"] = round(float(row["similarity"]), 3)
                results.append(movie)
                print(f"[Mashup]   + {row['title']} ({movie['similarity']})")
            time.sleep(0.3)
        except Exception as e:
            print(f"[Mashup] TMDB search failed for '{row['title']}': {e}")
            continue

    print(f"[Mashup] Returning {len(results)} fused results.")
    return render_template("mashup.html", error=None, movie1=movie1, movie2=movie2, results=results)


@app.route("/movie/<int:movie_id>")
def movie_detail(movie_id):
    try:
        # Fetch main movie details
        movie = tmdb_get(f"/movie/{movie_id}", params={"append_to_response": "videos,images"})
        title = movie.get("title", "")
        print(f"\n[Movie Detail] Loading: '{title}' (id={movie_id})")

        # ── AI-based recommendations ───────────────────────────────
        recommended_movies = []
        rec_source = "none"

        try:
            ai_titles = Recomend(title)  # list of strings (fixed parser)

            if ai_titles:
                print(f"[AI Rec] Got {len(ai_titles)} titles from AI: {ai_titles}")
                for t in ai_titles:
                    t = t.strip()
                    if not t:
                        continue
                    try:
                        search_results = tmdb_get(
                            "/search/movie",
                            params={"query": t, "page": 1}
                        ).get("results", [])
                        if search_results:
                            recommended_movies.append(search_results[0])
                            print(f"[AI Rec]   ✓ Found TMDB match for '{t}': {search_results[0].get('title')}")
                        else:
                            print(f"[AI Rec]   ✗ No TMDB match for '{t}'")
                        time.sleep(0.4)
                    except Exception as e:
                        print(f"[AI Rec]   ✗ TMDB search failed for '{t}': {e}")
                rec_source = "ai"
            else:
                print("[AI Rec] AI returned empty list — falling back to TMDB similar.")

        except Exception as e:
            print(f"[AI Rec] Recommender raised exception: {e} — falling back to TMDB similar.")

        # ── Fallback: TMDB /similar if AI gave nothing ─────────────
        if not recommended_movies:
            try:
                similar = tmdb_get(f"/movie/{movie_id}/similar").get("results", [])[:8]
                recommended_movies = similar
                rec_source = "tmdb_similar"
                print(f"[AI Rec] Using TMDB similar fallback: {len(recommended_movies)} movies.")
            except Exception as e:
                print(f"[AI Rec] TMDB similar also failed: {e}")

        print(f"[Movie Detail] Rec source='{rec_source}', count={len(recommended_movies)}")

        # ── Cast ────────────────────────────────────────────────────
        credits = tmdb_get(f"/movie/{movie_id}/credits").get("cast", [])[:12]

        # ── Trailer ─────────────────────────────────────────────────
        trailer = None
        for vid in movie.get("videos", {}).get("results", []):
            if vid["type"] == "Trailer" and vid["site"] == "YouTube":
                trailer = vid["key"]
                break

        return render_template(
            "movie_detail.html",
            movie=movie,
            movie_title=title,
            cast=credits,
            trailer=trailer,
            recommended_movies=recommended_movies,
            rec_source=rec_source
        )

    except Exception as e:
        print(f"[Movie Detail] FATAL: {e}")
        return render_template("error.html", message=f"Failed to load movie: {e}")


def format_date(date_str):
    if date_str and len(date_str) >= 4:
        return date_str[:4]
    return ""


@app.context_processor
def inject_helpers():
    return dict(format_date=format_date)


if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000)
