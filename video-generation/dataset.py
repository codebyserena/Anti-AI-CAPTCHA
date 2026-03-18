#!/usr/bin/env python   Author: Roy Healy
import scene
import random
import json

def make_questions(id, data):

    return [{
        "id":str(id) + "_q" + str(i+1),
        "question":scene.questions[i],
        "answer":str(int(x)),
        "difficulty":"easy"
    } for i, x in enumerate(data)]

def main():
    videos = []

    total_spheres = random.randrange(4, 8)
    total_cubes = random.randrange(4, 8)

    for i in range(50):
        x = hex(i)
        output = "dataset/" + x + ".mp4"
        data = scene.create_video(output, total_spheres, total_cubes)
        filename = x + ".mp4"

        videos.append({"filename":filename, "questions":make_questions(i, data)})

    with open("dataset/videoDataset.json", 'w') as results:
        json.dump({"videos":videos}, results)

if __name__ == "__main__":
    main()
