import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

r = client.models.embed_content(
    model="gemini-embedding-001",   # if it errors, check the current name in the Gemini docs
    contents=["How do I create a Delta table?"],
)
vec = r.embeddings[0].values
print("length of the list:", len(vec))
print("first 5 numbers:", vec[:5])

r2 = client.models.embed_content(
    model="gemini-embedding-001",
    contents=["What is the best pizza in Tucson?"],
)
vec2 = r2.embeddings[0].values
print("pizza first 5:", vec2[:5])

# import numpy as np
# print("length of each vector:", np.linalg.norm(vec), np.linalg.norm(vec2))

# import os
# import numpy as np
# from dotenv import load_dotenv
# from google import genai

# load_dotenv()
# client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])

# s = {
#     "A": "How do I create a Delta table?",
#     "B": "Steps to make a new table in Databricks",
#     "C": "What is the best pizza in Tucson?",
#     "D": "How do I delete a Delta table?",
#     "E": "I love this table",
# }
# r = client.models.embed_content(model="gemini-embedding-001", contents=list(s.values()))
# v = np.array([e.values for e in r.embeddings])
# v = v / np.linalg.norm(v, axis=1, keepdims=True)   # make each list length 1
# sim = v @ v.T                                       # cosine similarity for every pair

# keys = list(s)
# pairs = [(round(float(sim[i, j]), 3), keys[i], keys[j])
#          for i in range(5) for j in range(i + 1, 5)]
# for score, a, b in sorted(pairs, reverse=True):
#     print(score, a, "<->", b)




