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
similarities = cosine_similarity(np.vstack(df["embedding"]),[question_embedding]).flatten() #type: ignore

# print(similarities)   
top_results = 5
max_indx = similarities.argsort()[::-1][0:top_results]
# print(max_indx)
new_df = df.loc[max_indx]
# print(new_df[["Title","Number","text"]])


#prompt for our LLM 

prompt = f''' I had some videos data regarding study and students memory . Here are video subtitle chunks containing video title, video number , start time and  end time in seconds,the text at that time:
{new_df[["Title","Number","text","start","end"]].to_json()}
"{incoming_query}"
User asked this question related to the video chunks , you have to answer where and how much content is taught in which video(in which video and at what timestamp) and guide the user to go to that particular video.If user asks unrelated question tell him that you can only answer questoins related to the Data present.
'''
with open("prompt.txt", "w") as f:
    f.write(prompt)


# for index, item in new_df.iterrows():
#     print(index,item["Title"],item["Number"],item["text"],item["start"],item["end"])