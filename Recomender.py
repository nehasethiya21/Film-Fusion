import os

from dotenv import load_dotenv
from groq import Groq
from google import genai

load_dotenv()


# ============================================================
# AI CLIENTS
# ============================================================

# Primary AI: Groq
client = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

# Backup AI: Gemini
gemini_client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)


# ============================================================
# MOVIE RECOMMENDATION FUNCTION
# ============================================================

def Recomend(movie_title: str) -> list:
    """
    Get 6 movies similar to the given movie.
    Uses Groq first and Gemini as fallback.
    """

    print(
        f"\n[AI Recommender] Requesting recommendations for: '{movie_title}'"
    )

    prompt = (
        f'Give me 6 movies similar to "{movie_title}". '
        "Return ONLY 6 real movie titles separated by /. "
        "No numbers, no explanations, no introduction."
    )

    response = ""

    # ========================================================
    # TRY GROQ
    # ========================================================

    try:
        print("[AI Recommender] Trying Groq...")

        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a movie recommendation expert. "
                        "Return exactly 6 real movie titles separated by /. "
                        "Return ONLY the movie titles."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            max_completion_tokens=1000,
            reasoning_effort="low"
        )

        response = completion.choices[0].message.content or ""

        print(
            f"[AI Recommender] Groq response: {repr(response)}"
        )

    # ========================================================
    # GROQ FAILED → GEMINI
    # ========================================================

    except Exception as groq_err:
        print(
            f"[AI Recommender] Groq failed: {groq_err}"
        )

        print(
            "[AI Recommender] Switching to Gemini..."
        )

        try:
            gemini_response = gemini_client.models.generate_content(
                model="gemini-3.6-flash",
                contents=prompt
            )

            response = gemini_response.text or ""

            print(
                f"[AI Recommender] Gemini response: {repr(response)}"
            )

        except Exception as gemini_err:
            print(
                f"[AI Recommender] Gemini also failed: {gemini_err}"
            )
            return []

    # ========================================================
    # PARSE MOVIE TITLES
    # ========================================================

    response = response.replace("\n", " ")
    response = response.replace("\r", " ")

    movies = []

    for title in response.split("/"):
        title = title.strip()
        title = title.lstrip("0123456789.-) ")

        if title and len(title) < 120:
            movies.append(title)

    movies = movies[:6]

    print(
        f"[AI Recommender] Parsed {len(movies)} titles: {movies}"
    )

    return movies