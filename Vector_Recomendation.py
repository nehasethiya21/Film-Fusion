import os
import pandas as pd
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

EMBEDDINGS_FILE = "movie_embeddings.npy"
TITLES_FILE = "movie_titles.npy"

def load_or_preprocess_data():
    if os.path.exists(EMBEDDINGS_FILE) and os.path.exists(TITLES_FILE):
        embeddings = np.load(EMBEDDINGS_FILE)
        movie_titles = np.load(TITLES_FILE, allow_pickle=True)
        return embeddings, movie_titles
    else:
        df = pd.read_csv("movies.csv")
        df = df.dropna(subset=["description"])
        df["description"] = df["description"].str.lower().str.strip()
        movie_titles = df["title"].values
        print("Loading Model")
        model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
        print("Model Loaded")
        #embeddings = model.encode(df["description"].tolist())
        embeddings = model.encode(df["description"].tolist(),batch_size=128,show_progress_bar=True)
        print("Embedded")
        embeddings = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        np.save(EMBEDDINGS_FILE, embeddings)
        np.save(TITLES_FILE, movie_titles)
        print("Saved")
        return embeddings, movie_titles

def load_sentence_transformer_model(model_name):
    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(model_name)
    return model

def compute_cosine_similarity(user_embedding, movie_embeddings):
    similarity_scores = np.dot(movie_embeddings, user_embedding)
    return similarity_scores

def get_recommendations(user_input, model, movie_embeddings, movie_titles):
    user_embedding = model.encode([user_input])
    user_embedding = user_embedding / np.linalg.norm(user_embedding)
    similarity_scores = compute_cosine_similarity(user_embedding[0], movie_embeddings)
    df = pd.DataFrame({"title": movie_titles, "similarity": similarity_scores})
    df = df.drop_duplicates(subset=["title"], keep="first")
    df = df.sort_values(by="similarity", ascending=False).head(10)
    return df

def old_main():
    model_name = "all-MiniLM-L6-v2"
    model = load_sentence_transformer_model(model_name)
    embeddings, movie_titles = load_or_preprocess_data()
    while True:
        user_input = input("Enter a movie description (or 'quit' to exit): ").strip()
        if user_input.lower() == "quit":
            break
        if not user_input:
            continue
        user_input = user_input.lower().strip()
        recommendations = get_recommendations(user_input, model, embeddings, movie_titles)
        for _, row in recommendations.iterrows():
            print(f"Title: {row['title']}, Similarity: {row['similarity']:.5f}")

def get_recommendations_by_title(title, movie_embeddings, movie_titles):
    # Normalize input for comparison
    title = title.lower().strip()

    # Find matching movie index
    matches = [i for i, t in enumerate(movie_titles) if t.lower().strip() == title]

    if not matches:
        print("❌ Movie title not found in database.")
        return None

    idx = matches[0]
    target_embedding = movie_embeddings[idx]

    # Compute similarity to all movies
    similarity_scores = movie_embeddings @ target_embedding

    df = pd.DataFrame({
        "title": movie_titles,
        "similarity": similarity_scores
    })

    # Remove the movie itself from results
    df = df[df["title"] != movie_titles[idx]]

    # Sort highest → lowest and take top 10
    df = df.sort_values(by="similarity", ascending=False).head(10)
    return df
def get_mashup_recommendations(title1, title2, movie_embeddings, movie_titles, top_n=10):
    """
    Fuses two movies into one 'hybrid taste' vector by averaging their
    normalized embeddings, then finds the closest movies to that fused vector.
    """
    t1 = title1.lower().strip()
    t2 = title2.lower().strip()

    idx1 = next((i for i, t in enumerate(movie_titles) if t.lower().strip() == t1), None)
    idx2 = next((i for i, t in enumerate(movie_titles) if t.lower().strip() == t2), None)

    if idx1 is None or idx2 is None:
        missing = title1 if idx1 is None else title2
        return None, f"'{missing}' not found in database."

    fused_vector = (movie_embeddings[idx1] + movie_embeddings[idx2]) / 2
    fused_vector = fused_vector / np.linalg.norm(fused_vector)

    similarity_scores = movie_embeddings @ fused_vector

    df = pd.DataFrame({
        "title": movie_titles,
        "similarity": similarity_scores
    })

    df = df[~df["title"].isin([movie_titles[idx1], movie_titles[idx2]])]
    df = df.drop_duplicates(subset=["title"], keep="first")
    df = df.sort_values(by="similarity", ascending=False).head(top_n)

    return df, None



def new_main():
    model_name = "all-MiniLM-L6-v2"
    model = load_sentence_transformer_model(model_name)
    embeddings, movie_titles = load_or_preprocess_data()

    while True:
        user_input = input(
            "\nEnter a movie title\n"
            "Or type 'desc: your description' for description mode\n"
            "Or 'quit' to exit\n> "
        ).strip()

        if user_input.lower() == "quit":
            break

        if not user_input:
            continue

        # --- Title mode (default) ---
        if not user_input.lower().startswith("desc:"):
            recommendations = get_recommendations_by_title(
                user_input, embeddings, movie_titles
            )

            if recommendations is not None:
                print("\nRecommended movies:")
                for _, row in recommendations.iterrows():
                    print(f"Title: {row['title']}, Similarity: {row['similarity']:.4f}")
            continue

        # --- Description mode ---
        description = user_input[5:].strip()
        recommendations = get_recommendations(description, model, embeddings, movie_titles)

        print("\nRecommended movies:")
        for _, row in recommendations.iterrows():
            print(f"Title: {row['title']}, Similarity: {row['similarity']:.4f}")

if __name__ == "__main__":
    new_main()
