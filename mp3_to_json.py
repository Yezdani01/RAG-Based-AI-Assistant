import whisper
import json
import os

model = whisper.load_model("large-v2")

audios = os.listdir("audios")

for audio in audios:
    # print(audio)
    if not audio.lower().endswith(('.mp3', '.wav', '.m4a', '.flac')):
        continue
    number = audio.split("_")[0] 
    title = audio.split("_")[1][:-4]
    print(number,title)
    result = model.transcribe(audio=f"audios/{audio}",language = "en",task = "translate",word_timestamps=False)
    chunks = []
    for segment in result["segments"]:
        chunks.append({"Number":number,"Title":title,"start": segment["start"],"end":segment["end"],"text" : segment["text"]}) #type:ignore

    chunks_with_meta_data= {"chunks" : chunks,"text" : result["text"]}


    with open(f"jsons/{audio}.json","w") as f:
        json.dump(chunks_with_meta_data,f)

