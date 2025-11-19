from Board import Board
from pieces.Pawn import Pawn
from Evaluator import Evaluator
from time import time
from Move import Move
import random
import json



totalTime = 0
numTries = 1
tries = []
puzzles = []
with open('puzzles/puzzles100.json', 'r') as jsonfile:
    puzzles = json.load(jsonfile)

total = len(puzzles)
correct = 0

for i in range(numTries):
    initialTime = time()

    for puzzle in puzzles:
        FEN = puzzle['FEN']
        board = Board(FEN)
        # get colour to move
        colour = "white" if puzzle['FEN'].split(" ")[1] == "b" else "black"
        # get puzzle number (the current index + 1)
        num = puzzles.index(puzzle)+1
        print(f"Puzzle {num}")

        correctMoves = puzzle['Moves'].split(" ")
        # do first move only
        move = Move.from_lichess_notation(correctMoves[0], board)
        board.makeMove(move)


        board.printBoard()
        evaluator = Evaluator(board)
        originalEval = 0
        # input("Press Enter to continue...")
        success = False

        for i in range(len(correctMoves)//2 + 1):
            bestMove, bestEval = evaluator.getBestMove(4, colour)
            symbol = "+" if (bestEval - originalEval) >= 0 else ""
            print("Best move: " + bestMove.getNotation() + " with eval " + str(bestEval) + ", " + symbol + str(bestEval - originalEval))



            # board.movePieceByPositions(bestMove.piece.position, bestMove.position)
            correctMove = correctMoves[i*2 + 1] if i*2+1 < len(correctMoves) else None
            chosen = bestMove.getLichessNotation() == correctMove
            print(f"Chosen move: {bestMove.getLichessNotation()} {'(correct)' if chosen else '(incorrect, should be ' + correctMove + ')'}")
            if not chosen:
                print("Wrong move, puzzle failed.")
                break
            board.makeMove(bestMove)
            board.printBoard()
            if num == 10:
                print("here")
            opponentMove = correctMoves[i*2 + 2] if i*2 + 2 < len(correctMoves) else None
            if opponentMove:
                move = Move.from_lichess_notation(opponentMove, board)
                board.makeMove(move)
                print(f"Opponent move: {opponentMove}")
                board.printBoard()
            else:
                print("Puzzle complete!")
                correct += 1
                break

            originalEval = bestEval



    finalTime = time()
    print(f"Took {finalTime-initialTime} seconds")
    tries.append(finalTime-initialTime)
    totalTime += finalTime-initialTime

avgTime = totalTime/numTries
print(", ".join([str(t) for t in tries]))
print(f"avg: {avgTime}")
print(f"Solved {correct} out of {total} puzzles ({(correct/total)*100:.2f}%)")


# v1.5 , 2: 0.012, 3: 0.05, 4: 0.23s, 5: 5s, 6: 50s         - cached best move ordering, transposition table
