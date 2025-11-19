from Board import Board
from pieces.Pawn import Pawn
from Evaluator import Evaluator
from time import time
from Move import Move
import random

board = Board()
print("Chess board created.")
board.printBoard()

# print("Board hash: " + str(board.boardHash()))
# board.movePieceByPositions((5,2),(5,4), True)
# print("Board hash: " + str(board.boardHash()) + " (after move e2 to e4)")
# board.movePieceByPositions((5, 4), (5, 2), True)
# print("Board hash: " + str(board.boardHash()) + " (after move e4 to e2)")
# input("done")


# while True:
totalTime = 0
numTries = 100
tries = []
boardOriginal = board.copy()
originalEval = 0


for i in range(numTries):
    board = boardOriginal.copy()
    originalEval = 0
    evaluator = Evaluator(board)
    initialTime = time()

    for _ in range(1):
        bestMove, bestEval = evaluator.getBestMove(5)
        symbol = "+" if (bestEval - originalEval) >= 0 else ""
        print("Best move: " + bestMove.getNotation() + " with eval " + str(bestEval) + ", " + symbol + str(bestEval - originalEval))

        # board.movePieceByPositions(bestMove.piece.position, bestMove.position)
        board.makeMove(bestMove)
        board.printBoard()
        originalEval = bestEval

        # notation = input("move: ")
        # move = Move.from_notation(notation, board)
            # pieces = board.getPiecesOfColour("black")
            # hasKing = False
            # for p in pieces:
            #     if p.type == "King":
            #         hasKing = True
            # if not hasKing:
            #     print(f"White wins! in {_} moves")
            #     break
            # moves = board.getLegalMoves("black")
            # move = random.choice(moves)
            # print("Random move: " + move.getNotation())


            # board.movePieceByPositions(move.piece.position, move.position)
            # board.printBoard()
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

# (changing depth)
# v1.3 , 2: 0.01s, 3: 0.16s, 4: 0.9s 5: 31s               - proper pruning and functions
# v1.4 , 2: 0.01, 3: 0.13, 4: 0.8s. 5: 25s                - force moves (no legality check)
# v1.5 , 2: 0.01, 3: 0.08, 4: 0.6s, 5: 6s, 6: 65s         - cached board, no copy
# v1.5 , 2: 0.012, 3: 0.05, 4: 0.23s, 5: 3.4s, 6: 29s         - cached best move ordering, transposition table
# v1.6 , 2: 0.012, 3: 0.05, 4: 0.26s, 5: 2.05s, 6: 13s         - move ordering by prioritising taking
