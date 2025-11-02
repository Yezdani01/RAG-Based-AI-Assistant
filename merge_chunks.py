import os
import math
import json

n = 5

for filename in os.listdir("jsons"):
    if filename.endswith(".json"):
        file_path = os.path.join("jsons",filename)
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
            new_chunks = []
            num_chunks = len(data['chunks'])
            num_groups = math.ceil(num_chunks/n)

            for i in range(num_groups):
                start_indx = i*n
                end_indx = min((i + 1)*n,num_chunks)
                chunk_groups = data['chunks'][start_indx : end_indx]

                new_chunks.append({
                    "number": data['chunks'][0]['Number'],
                    "title" : data['chunks'][0]['Title'],
                    "start" : data['chunks'][0]['start'],
                    "end" : data['chunks'][-1]['end']
                })
                