from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import pandas as pd
import joblib
import requests


def create_embeddings(text_list):
    r = requests.post("http://localhost:11434/api/embed", 
                    json = {"model" : "bge-m3",
                            "input" : text_list}
                    )
    embedding = r.json()["embeddings"]
    # print(r.json())

    return embedding


df = joblib.load("embeddings.joblib")
incoming_query = input("Ask a Question: ")
question_embedding = create_embeddings([incoming_query])[0]
# print(question_embedding)


#finding similarities between question_embeddings with other embeddings 
# print(np.vstack(df['embedding'].values))
#using np.vstack to get a 2d array and flatten() to get a flat array 
# print(np.vstack(df['embedding']).shape)
similarities = cosine_similarity(np.vstack(df["embedding"]),[question_embedding]).flatten()

# print(similarities)   
top_results = 10
max_indx = similarities.argsort()[::-1][0:top_results]
# print(max_indx)
new_df = df.loc[max_indx]
# print(new_df[["Title","Number","text"]])


for index, item in new_df.iterrows():
    print(index,item["Title"],item["Number"],item["text"],item["start"],item["end"])