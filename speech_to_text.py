import whisper

model = whisper.load_model("large-v2")

result = model.transcribe(audio="audios/1_How to STUDY so FAST it feels like CHEATING.mp3",task = "translate")

print(result["text"])