# 🎬 Film Fusion

**An advanced, multi-model movie recommendation system** that combines live movie data, LLM-powered suggestions, semantic search, and a conversational chatbot — all in one Flask-based web app.


## ✨ Features

- **Live Movie Search & Trends** — Search any movie and browse what's trending today, powered by the TMDB API.
- **Rich Movie Detail Pages** — Posters, overviews, cast lists, and embedded YouTube trailers for every title.
- **AI-Powered Recommendations** — An LLM (via Cerebras) analyzes a movie and suggests similar titles in natural language.
- **Semantic Vector Recommendations** — A `sentence-transformers` embedding engine finds movies with similar plots/descriptions using cosine similarity, not just shared genres or keywords.
- **Conversational Movie Chatbot** — A separate chat interface asks about your taste and mood, then narrows down to 1–3 perfect picks instead of overwhelming you with a list.



## 🧠 How It Works

Film Fusion is made up of two cooperating Flask apps and a couple of recommendation engines:

| Component | Purpose |
|---|---|
| `Film Fusion.py` | Main web app — search, trending, movie detail pages (port `5000`) |
| `Chatbot.py` | Standalone conversational recommender (port `5050`) |
| `tmdb.py` | Wrapper around the TMDB API (search, trending, movie details, retries) |
| `Recomender.py` | Sends a movie title to an LLM (Cerebras `gemma-4-31b`) and returns similar titles |
| `Vector_Recomendation.py` | Builds sentence-embeddings for movie descriptions and ranks similarity with cosine distance |

Supporting diagrams (`er diagram.png`, `use case diagrams.png`) document the data model and user flows.


## 🛠️ Tech Stack

- **Backend:** Python, Flask
- **Data Source:** [TMDB API](https://www.themoviedb.org/documentation/api)
- **AI / LLM:** Cerebras Cloud SDK (`gemma-4-31b`)
- **Semantic Search:** `sentence-transformers`, `scikit-learn`, `numpy`, `pandas`
- **Frontend:** HTML, CSS, vanilla JS (Bootstrap-based theme)

---

## 📁 Project Structure

```
Film Fusion/
├── Film Fusion.py            # Main Flask app (search, trending, movie details)
├── Chatbot.py                 # Conversational recommender Flask app
├── tmdb.py                    # TMDB API helper functions
├── Recomender.py              # LLM-based recommendation logic
├── Vector_Recomendation.py    # Embedding-based recommendation engine
├── movie_embeddings.npy        # Pre-computed movie description embeddings
├── movie_titles.npy            # Corresponding movie titles
├── templates/                  # HTML pages (index, results, movie_detail, app, error, testing)
├── static/                     # CSS, JS, images
├── er diagram.png
└── use case diagrams.png
```


## 🚀 Getting Started

### 1. Clone & set up a virtual environment
```bash
git clone <your-repo-url>
cd "Film Fusion"
python -m venv venv
source venv/bin/activate      # On Windows: venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install flask requests httpx pandas numpy scikit-learn sentence-transformers cerebras-cloud-sdk
```

### 3. Configure your API keys
This project needs a **TMDB API key** and a **Cerebras API key**. Set them as environment variables instead of hardcoding them in the source:

```bash
export TMDB_API_KEY="your_tmdb_key_here"
export CEREBRAS_API_KEY="your_cerebras_key_here"
```

### 4. Run the apps
```bash
# Main app
python "Film Fusion.py"     # http://127.0.0.1:5000

# Chatbot (in a separate terminal)
python Chatbot.py           # http://127.0.0.1:5050
```


## 🗺️ Future Improvements

A few ideas to take Film Fusion further:

1. **Move secrets to environment variables / a `.env` file** (using `python-dotenv`) so API keys are never committed to source control.
2. **Merge the two Flask apps** into one app with blueprints, so the chatbot and search live under a single server/port instead of hardcoded cross-links (`127.0.0.1:5050`).
3. **User accounts & watchlists** — let users save favorites, mark movies as watched, and get recommendations based on their history.
4. **Combine the LLM and embedding recommenders** — currently they run independently; a hybrid score (semantic similarity + LLM reasoning) could produce stronger results.
5. **Genre/mood filters** on the search and results pages (e.g. filter trending by genre, release year, rating).
6. **Caching layer** (e.g. Redis or simple in-memory cache) for TMDB responses to reduce repeated API calls and speed up load times.
7. **Async chatbot streaming** — stream the chatbot's reply token-by-token instead of waiting for the full response, for a snappier feel.
8. **"Where to watch" integration** using TMDB's `/watch/providers` endpoint to show streaming availability.
9. **Better error handling & logging** — replace scattered `print()` debug statements with proper logging (`logging` module) and user-friendly error pages.
10. **Automated tests** for `tmdb.py` and the recommenders, plus a `requirements.txt` for reproducible installs.
11. **Deploy it** — containerize with Docker and deploy to something like Render, Railway, or Fly.io so others can try it live.

---

## 📊 Diagrams

- `er diagram.png` — entity relationship diagram of the data model
- `use case diagrams.png` — user interaction flows

---

## 📄 License

Add a license of your choice (MIT is a common, permissive default for student/portfolio projects).