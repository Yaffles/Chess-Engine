from typing import TYPE_CHECKING
from time import perf_counter
if TYPE_CHECKING:
    from Board import Board  # only imported for type checking

EXACT = 0
LOWER_BOUND = 1
UPPER_BOUND = 2


total_ordering_time = 0

class Evaluator:
    def __init__(self, board: "Board"):
        self.board = board
        self.cache = {}


    def evaluateTotal(self):
        whiteEval = self.evaluate("white")
        blackEval = self.evaluate("black")
        return whiteEval - blackEval

    def orderMoves(self, moves):
        # global total_ordering_time
        # inititalTime = perf_counter()
        moveScores = []
        for move in moves:
            moveScoreGuess = 0
            movedPiece = move.piece
            capturedPiece = self.board.getPieceAt(move.end_position)

            if capturedPiece:
                moveScoreGuess += 10* capturedPiece.getPoints() - movedPiece.getPoints()
            # if attacked by opponent's pawn
            if self.board.attackedByPawn(move.end_position, movedPiece.colour):
                moveScoreGuess -= 300

            moveScores.append((moveScoreGuess, move))
        moveScores.sort(key=lambda x: x[0], reverse=True)
        orderedMoves = [item[1] for item in moveScores]
        # finalTime = perf_counter()
        # total_ordering_time += (finalTime - inititalTime)
        return orderedMoves

    def evaluate(self, colour):
        eval = 0
        pieces = self.board.getPiecesOfColour(colour)
        for piece in pieces:
            value = piece.getPoints()
            # print(piece.symbol + " - " + str(value))
            eval += value

        return eval

    def getTrueEval(self, depth, alpha=-float("inf"), beta=float("inf"), maximisingPlayer=True):
        original_alpha = alpha
        key = (self.board.boardHash(), maximisingPlayer)
        best_move_from_cache = None

        if key in self.cache:
            score, flag, cached_depth, cached_move = self.cache[key]
            # Only use the cached entry if it was from a search of at least the same depth
            if cached_depth >= depth:
                if flag == EXACT:
                    return score
                elif flag == LOWER_BOUND:
                    alpha = max(alpha, score)
                elif flag == UPPER_BOUND:
                    beta = min(beta, score)

                # If the bounds have crossed, we can prune immediately
                if alpha >= beta:
                    return score

            best_move_from_cache = cached_move

        if depth == 0:
            return self.evaluateTotal()


        colour = "white" if maximisingPlayer else "black"
        moves = self.board.getLegalMoves(colour)
        moves = self.orderMoves(moves)
        # --- Move Ordering ---
        # If we have a best move from the cache, try it first.
        if best_move_from_cache:
            for i, move in enumerate(moves):
                if move == best_move_from_cache:
                    moves.pop(i)
                    moves.insert(0, move)
                    break

        bestMove = None

        if maximisingPlayer:
            bestEval = -float('inf')
            for move in moves:
                self.board.makeMove(move)
                eval = self.getTrueEval(depth - 1, alpha, beta, False)
                self.board.undoMove(move)

                if eval > bestEval:
                    bestEval = eval
                    bestMove = move

                alpha = max(alpha, bestEval)
                if alpha >= beta:
                    break # Beta-cutoff
        else:
            bestEval = float('inf')
            for move in moves:
                self.board.makeMove(move)
                eval = self.getTrueEval(depth - 1, alpha, beta, True)
                self.board.undoMove(move)

                if eval < bestEval:
                    bestEval = eval
                    bestMove = move

                beta = min(beta, bestEval)
                if beta <= alpha:
                    break # Alpha-cutoff

        # Transposition Table Store
        flag = EXACT
        if bestEval <= original_alpha:
            flag = UPPER_BOUND
        elif bestEval >= beta:
            flag = LOWER_BOUND

        self.cache[key] = (bestEval, flag, depth, bestMove)

        return bestEval

    # odd depth = black to move after
    def getBestMove(self, depth, colour="white"):
        isMaximisingPlayer = (colour == "white")
        moves = self.board.getLegalMoves(colour)
        moves = self.orderMoves(moves)


        if isMaximisingPlayer:
            bestEval = -float('inf')
        else:
            bestEval = float('inf')

        bestMove = None
        alpha = -float('inf')
        beta = float('inf')

        # global total_ordering_time
        # total_ordering_time = 0



        for move in moves:
            self.board.makeMove(move)
            eval = self.getTrueEval(depth - 1, alpha, beta, maximisingPlayer=not isMaximisingPlayer)
            self.board.undoMove(move)
            print(".", end="", flush=True)

            if isMaximisingPlayer:
                # White (maximiser) looks for the highest score
                if eval > bestEval:
                    bestEval = eval
                    bestMove = move
                alpha = max(alpha, bestEval)
            else:
                # Black (minimiser) looks for the lowest score
                if eval < bestEval:
                    bestEval = eval
                    bestMove = move
                beta = min(beta, bestEval)


        # print(f"\nTotal move ordering time over this search: {total_ordering_time:.6f} seconds")
        return bestMove, bestEval



        # def rawEval(self, colour):
