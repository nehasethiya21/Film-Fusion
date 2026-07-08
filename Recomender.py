import os
from dotenv import load_dotenv
from cerebras.cloud.sdk import Cerebras

load_dotenv()

client = Cerebras(
    api_key=os.environ["CEREBRAS_API_KEY"]
)
def Recomend(py_code):
  stream = client.chat.completions.create(
      messages=[
          {
              "role": "system",
              "content": 'You are an avid Movie expert. You are asked to name the 6 most similar movies to a specific Title. NO INTROS NO OUTROS, seperate Movie names with / '
          },
          {
              "role":"user",
              "content":py_code
          }
      ],
      model="gemma-4-31b",
      stream=True,
      max_completion_tokens=4096,
      temperature=0.2,
      top_p=1
  )

  ALL=""
  for chunk in stream:
    ALL+=chunk.choices[0].delta.content or ""

  return sorted(ALL.split('\n'))[-1].split('/')

