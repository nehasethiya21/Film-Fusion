import requests
import time
import os
from dotenv import load_dotenv

load_dotenv()

TMDB_BASE_URL = "https://api.themoviedb.org/3"

count=[0]

def sanitize_input(input_str):
    if not input_str:
        return ""
    return str(input_str).strip()[:100]


def get_trending():
    x=0
    while x<4:
        try:
            return requests.get("https://api.themoviedb.org/3/trending/all/day?api_key="+get_tmdb_api_key()).json()['results']
        except:
            print('.')
            time.sleep(0.5)
            x+=1
    return []

def get_tmdb_api_key(c=count):
    c[0] += 1

    if c[0] == 2:
        c[0] = 0
        print("B")
        return os.environ["TMDB_API_KEY_2"]
    else:
        print("A")
        return os.environ["TMDB_API_KEY_1"]


def tmdb_search_movies(query, page=1):
    api_key = get_tmdb_api_key()

    params = {
        "api_key": api_key,
        "query": sanitize_input(query),
        "page": page
    }

    retries = 5
    print("searching",query)

    for attempt in range(retries):
        try:
            response = requests.get(
                "https://api.themoviedb.org/3/search/movie",
                params=params,
                headers={"User-Agent": "MovieSearchApp/1.0"},
                timeout=15
            )

            response.raise_for_status()

            data = response.json()

            print(f"[TMDB] Search returned {len(data.get('results', []))} results")

            return {
                "results": data.get("results", []),
                "total_pages": data.get("total_pages", 1)
            }

        except requests.exceptions.RequestException as e:
            print(f"[TMDB] Attempt {attempt+1}/{retries}: {e}")

            if attempt < retries - 1:
                time.sleep(2 ** attempt)

    return {"error": "Network Error"}

def tmdb_get(endpoint, params=None, retries=4, delay=0.5, timeout=7):
    """
    Makes a GET request to TMDB with retries and delay.
    """
    api_key = get_tmdb_api_key()

    if params is None:
        params = {}
    params["api_key"] = api_key

    last_exception = None
    for attempt in range(retries):
        try:
            resp = requests.get(f"{TMDB_BASE_URL}{endpoint}", params=params, timeout=timeout,
                                headers={"User-Agent": "MovieSearchApp/1.0"})
            resp.raise_for_status()
            return resp.json()
        except requests.exceptions.ConnectionError as e:
            print(f"[TMDB] Connection error on attempt {attempt+1}/{retries}: {e}")
            last_exception = e
            time.sleep(delay)  # wait before retry
        except requests.exceptions.RequestException as e:
            print(f"[TMDB] Request failed: {e}")
            last_exception = e
            break  # do not retry for non-connection errors

    # If all retries fail, raise last exception
    raise last_exception