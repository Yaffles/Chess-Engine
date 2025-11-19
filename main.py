from Board import Board
from pieces.Pawn import Pawn
from Evaluator import Evaluator
from time import time
from Move import Move
import random

board = Board()
print("Chess board created.")
board.printBoard()





# while True:
totalTime = 0
numTries = 1
tries = []
boardOriginal = board.copy()
originalEval = 0


for i in range(numTries):
    board = boardOriginal.copy()
    evaluator = Evaluator(board)
    initialTime = time()

    for _ in range(50):
        bestMove, bestEval = evaluator.getBestMove(4)
        symbol = "+" if (bestEval - originalEval) >= 0 else ""
        print("Best move: " + bestMove.getNotation() + " with eval " + str(bestEval) + ", " + symbol + str(bestEval - originalEval))

        board.movePieceByPositions(bestMove.piece.position, bestMove.position)
        board.printBoard()
        originalEval = bestEval

        # notation = input("move: ")
        # move = Move.from_notation(notation, board)
        winner = board.getWinner()
        if winner:
            print(f"{winner.capitalize()} wins! in {_} moves")
            break

        moves = board.getLegalMoves("black")
        move = random.choice(moves)
        print("Random move: " + move.getNotation())


        board.movePieceByPositions(move.piece.position, move.position)
        board.printBoard()
        # input()

    finalTime = time()
    print(f"Took {finalTime-initialTime} seconds")
    tries.append(finalTime-initialTime)
    totalTime += finalTime-initialTime

avgTime = totalTime/numTries
print(", ".join([str(t) for t in tries]))
print(f"avg: {avgTime}")
# v1 (depth=1)  -  1: 2.75s, 2: 6.3s, (depth=2)  -  inf
# v1.1 (depth=1)  -  1: 1.52s, 2: 3.46s, (depth=2)  -  inf
# v1.2 (depth=1)  -  1: 0.80s(0.156), 2: 1.71s, (depth=2)  -  21s, pypy=1.8s, 4: 11.9s           alpha, beta pruning
