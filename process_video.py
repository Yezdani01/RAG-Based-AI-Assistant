#converts the videos to mp3
import os
import subprocess

files = os.listdir("videos")
i = 1
# print(files)
for file in files:
    # print(file)
    file_name = file.split(".")[0]
    # print(file_name)
#code for taking out file name and tutorial number form the title of the video
    subprocess.run(['ffmpeg','-i',f"videos/{file}",f"audios/{i}_{file_name}.mp3"])

    i+=1


