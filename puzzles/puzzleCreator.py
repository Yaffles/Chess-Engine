import csv
import json

puzzles = []
with open('lichess_db_puzzle.csv', newline='') as csvfile:
    reader = csv.DictReader(csvfile)
    for row in reader:
        puzzles.append(row)

# create json file with puzzles ordered by rating, low to high
puzzles_sorted = sorted(puzzles, key=lambda x: int(x['Rating']))
with open('puzzles.json', 'w') as jsonfile:
    json.dump(puzzles_sorted, jsonfile, indent=4)
