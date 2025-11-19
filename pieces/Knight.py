from Piece import Piece
from Move import Move
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from Board import Board  # only imported for type checking, not at runtime

class Knight(Piece):
    def __init__(self, colour, position, board):
        super().__init__(colour, position, board)
        self.type = 'Knight'
        self.notation = 'N'
        self.pointMap = [
            [-50,-40,-30,-30,-30,-30,-40,-50],
            [-40,-20,  0,  0,  0,  0,-20,-40],
            [-30,  0, 10, 15, 15, 10,  0,-30],
            [-30,  5, 15, 20, 20, 15,  5,-30],
            [-30,  0, 15, 20, 20, 15,  0,-30],
            [-30,  5, 10, 15, 15, 11,  5,-30],
            [-40,-20,  0,  5,  5,  0,-20,-40],
            [-50,-40,-30,-30,-30,-30,-40,-50]
        ]
        self.baseValue = 300

        if colour == "white":
            self.symbol = "♘"
            self.direction = 1
        else:
            self.symbol = "♞"
            self.direction = -1

    def getLegalMoves(self, board):
        moves = []
        x, y = self.position
        for dx, dy in [(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)]:
            newx, newy = x + dx, y + dy
            if 1 <= newx <= 8 and 1 <= newy <= 8:
                target_piece = board.getPieceAt((newx, newy))
                if target_piece is None or target_piece.colour != self.colour:
                    moves.append(Move(self, (newx, newy), target_piece is not None))
        return moves
