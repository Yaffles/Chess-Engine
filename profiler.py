import cProfile
import pstats

from Board import Board
from Evaluator import Evaluator



def run_benchmark():
    # setup your board and evaluator
    board = Board("rnbq1k1r/pp1Pbppp/2p5/8/2B5/8/PPP1NnPP/RNBQK2R w KQ - 1 8") # A complex position
    board.printBoard()
    evaluator = Evaluator(board)
    best_move, eval = evaluator.getBestMove(depth=5) # Search to a reasonable depth
    print(f"\nBest move: {best_move}, Eval: {eval}")


profiler = cProfile.Profile()
profiler.enable()

run_benchmark()

profiler.disable()
stats = pstats.Stats(profiler).sort_stats('tottime') # Sort by total time spent inside a function
stats.print_stats()
