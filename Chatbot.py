import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template
from groq import Groq
from google import genai
import webbrowser

load_dotenv()

app = Flask(__name__)

# -----------------------------
# AI CLIENTS
# -----------------------------

# Primary AI: Groq
client = Groq(
    api_key=os.environ["GROQ_API_KEY"]
)

# Backup AI: Gemini
gemini_client = genai.Client(
    api_key=os.environ["GEMINI_API_KEY"]
)


# -----------------------------
# CHAT SYSTEM PROMPT
# -----------------------------

SYSTEM_PROMPT = """You are an avid Movie expert.
Help me with finding the best movie based on my taste.
Ask me questions to clarify anything.

Keep it short, I don't have time to read everything.
Be friendly.

Once you've found the perfect movie for me, ask me first before you tell them.

When you do recommend a movie, follow these rules:
- Movie names and brief description only
- No text formatting
- No links
- No jargon
- Don't give me multiple options
- Help me pinpoint to 1 or at maximum 3 movies.
"""


# -----------------------------
# CHAT HISTORY
# -----------------------------

chat_history = [
    {
        "role": "system",
        "content": SYSTEM_PROMPT
    }
]


# -----------------------------
# HOME PAGE
# -----------------------------

@app.route("/")
def home():

    global chat_history

    # Reset conversation whenever chatbot page is opened
    chat_history = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    return render_template("app.html")


# -----------------------------
# CHAT API
# -----------------------------

@app.route("/chat", methods=["POST"])
def chat():

    global chat_history

    data = request.get_json()

    user_msg = data.get("message", "")

    chat_history.append(
        {
            "role": "user",
            "content": user_msg
        }
    )

    # -------------------------
    # TRY GROQ FIRST
    # -------------------------

    try:

        print("Trying Groq...")

        completion = client.chat.completions.create(
            model="openai/gpt-oss-20b",
            messages=chat_history,
            max_completion_tokens=2048,
        )

        reply = completion.choices[0].message.content

        print("Groq response received.")

    # -------------------------
    # IF GROQ FAILS → GEMINI
    # -------------------------

    except Exception as e:

        print("Groq failed:")
        print(e)

        print("Switching to Gemini...")

        gemini_response = gemini_client.models.generate_content(
            model="gemini-3.6-flash",
            contents=chat_history
        )

        reply = gemini_response.text

        print("Gemini response received.")

    # -------------------------
    # SAVE ASSISTANT RESPONSE
    # -------------------------

    chat_history.append(
        {
            "role": "assistant",
            "content": reply
        }
    )

    print("\nChat History:")
    print(chat_history)

    return jsonify(
        {
            "reply": reply
        }
    )


# -----------------------------
# RUN FLASK SERVER
# -----------------------------

if __name__ == "__main__":

    # webbrowser.open("http://127.0.0.1:5050/")

    app.run(
        host="0.0.0.0",
        port=5050
    )