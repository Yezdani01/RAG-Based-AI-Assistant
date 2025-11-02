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
                start_indx = i * n
                end_indx = min((i + 1) * n,num_chunks)

                chunk_groups = data['chunks'][start_indx : end_indx]

                new_chunks.append({
                    "number": data['chunks'][0]['Number'],
                    "title" : chunk_groups[0]['Title'],
                    "start" : chunk_groups[0]['start'],
                    "end" : chunk_groups[-1]['end'],
                    "text": " ".join(c['text'] for c in chunk_groups)
                })

            #saving the file into a new json folder

            os.makedirs("newjsons",exist_ok=True)
            with open(os.path.join("newjsons",filename),"w",encoding="utf-8") as json_fiile:
                json.dump({"chunks" : new_chunks,"text" : data['text']},json_fiile,indent= 4)


