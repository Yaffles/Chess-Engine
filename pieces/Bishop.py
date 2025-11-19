from Piece import Piece
from Move import Move
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from Board import Board  # only imported for type checking, not at runtime

class Bishop(Piece):
    def __init__(self, colour, position, board):
        super().__init__(colour, position, board)
        self.type = 'Bishop'
        self.notation = "B"
        self.pointMap = [
            [-20,-10,-10,-10,-10,-10,-10,-20],
            [-10,  0,  0,  0,  0,  0,  0,-10],
            [-10,  0,  5, 10, 10,  5,  0,-10],
            [-10,  5,  5, 10, 10,  5,  5,-10],
            [-10,  0, 10, 10, 10, 10,  0,-10],
            [-10, 10, 10, 10, 10, 10, 10,-10],
            [-10,  5,  0,  0,  0,  0,  5,-10],
            [-20,-10,-10,-10,-10,-10,-10,-20]
        ]
        self.baseValue = 300

        if colour == "white":
            self.symbol = "♗"
            self.direction = 1
        else:
            self.symbol = "♝"
            self.direction = -1

    def getLegalMoves(self, board):
        moves = []
        x, y = self.position

        maxUp = False
        maxDown = False
        # right
        for dx in range(1,9-x):
            newx = x+dx
            #up
            upy = y + dx
            if upy <= 8 and not maxUp:
                piece = self.board.getPieceAt((newx,upy))
                if piece:
                    maxUp = True
                    if piece.colour != self.colour:
                        moves.append(Move(self, (newx,upy), True))
                else:
                    moves.append(Move(self,(newx,upy)))
            #down
            downy = y - dx
            if downy >= 1 and not maxDown:
                piece = self.board.getPieceAt((newx,downy))
                if piece:
                    maxDown = True
                    if piece.colour != self.colour:
                        moves.append(Move(self, (newx,downy), True))
                else:
                    moves.append(Move(self,(newx,downy)))

        maxUp=False
        maxDown=False
        # left
        for dx in range(-1,-x,-1):
            newx = x+dx
            #up
            upy = y - dx
            if upy <= 8 and not maxUp:
                piece = self.board.getPieceAt((newx,upy))
                if piece:
                    maxUp = True
                    if piece.colour != self.colour:
                        moves.append(Move(self, (newx,upy), True))
                else:
                    moves.append(Move(self,(newx,upy)))
            #down
            downy = y + dx
            if downy >= 1 and not maxDown:
                piece = self.board.getPieceAt((newx,downy))
                if piece:
                    maxDown = True
                    if piece.colour != self.colour:
                        moves.append(Move(self, (newx,downy), True))
                else:
                    moves.append(Move(self,(newx,downy)))


        return moves
