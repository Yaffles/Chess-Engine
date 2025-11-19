# make puzzles.json only the first 100
import json

with open('puzzles.json', 'r') as jsonfile:
    puzzles = json.load(jsonfile)

puzzles = puzzles[:100]
with open('puzzles100.json', 'w') as jsonfile:
    json.dump(puzzles, jsonfile, indent=4)
