from Piece import Piece
from Move import Move
from typing import List
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from Board import Board  # only imported for type checking, not at runtime

class Pawn(Piece):
    def __init__(self, colour, position, board: "Board"):
        super().__init__(colour, position, board)
        self.type = 'Pawn'
        self.notation = "P"
        self.pointMap = [
            [90,90,90,90,90,90,90,90],
            [50,50,50,50,50,50,50,50],
            [10,10,20,30,30,20,10,10],
            [5,5,10,25,25,10,5,5],
            [0,0,0,20,21,0,0,0],
            [5,-5,-10,0,0,-10,-5,5],
            [5,10,10,-20,-20,10,10,5],
            [0,0,0,0,0,0,0,0],
        ]
        self.baseValue = 100
        if colour == "white":
            self.symbol = "♙"
            self.direction = 1
        else:
            self.symbol = "♟"
            self.direction = -1

    def getLegalMoves(self, board: "Board"):
        moves: List[Move] = []
        x, y = self.position

        if y == 2 and self.colour == 'white' and board.isEmpty((x, y + 2)):
            moves.append(Move(self, (x, y + 2)))
        if y == 7 and self.colour == 'black' and board.isEmpty((x, y - 2)):
            moves.append(Move(self, (x, y - 2)))

        next_y = y + self.direction
        if 1 <= next_y <= 8 and board.isEmpty((x, next_y)):
            moves.append(Move(self, (x, next_y)))

        # Capture moves
        if board.isEnemyAt((x - 1, next_y), self.colour):
            moves.append(Move(self, (x - 1, next_y), True))
        if board.isEnemyAt((x + 1, next_y), self.colour):
            moves.append(Move(self, (x + 1, next_y), True))

        return moves
