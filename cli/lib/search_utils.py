import json


#A function to load movies from the movies.json file..
def load_movies():
    with open("data/movies.json", "r") as file:
        data = json.load(file)

    return data["movies"]

