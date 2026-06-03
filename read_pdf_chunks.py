import requests
import os
import json
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
import joblib


def create_embeddings(text_list):
    r = requests.post("http://localhost:11434/api/embed", 
                    json = {"model" : "bge-m3",
                            "input" : text_list}
                    )
    embedding = r.json()["embeddings"]
    # print(r.json())

    return embedding


#tested the embedding model 
# a = create_embeddings(["cat sat on the mat","mat sat on the cat"])# print(a)
jsons = os.listdir("jsons")#our jsons which we created during our last steps i.e., the chunks 
# print(jsons)
my_dict = []
chunk_id = 0

for json_file in jsons:
    with open(f"newjsons/{json_file}") as f:
        content = json.load(f)
    print(f"Creating Embeddings for {json_file}")
    embeddings = create_embeddings([c['text'] for c in content['chunks']])

    for i,chunk in enumerate(content['chunks']):
        # print(chunk)
        chunk["chunk_id"] = chunk_id
        chunk["embedding"] = embeddings[i]
        chunk_id += 1
        my_dict.append(chunk)
        # if i == 3:#reading just 3 chunks for now
        #     break
    # break

# print(my_dict)
df = pd.DataFrame.from_records(my_dict)
# print(df)
#using joblib to save the embeddings data 
# joblib.dump(df,"embeddings.joblib")
joblib.dump(df,"new_embeddings.joblib")

