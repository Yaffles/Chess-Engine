from Piece import Piece
from Move import Move
from typing import TYPE_CHECKING
from moveGeneration import get_rook_moves, INDEX_TO_SQUARE
if TYPE_CHECKING:
    from Board import Board  # only imported for type checking, not at runtime

class Rook(Piece):
    def __init__(self, colour, position, board):
        super().__init__(colour, position, board)
        self.type = 'Rook'
        self.notation = 'R'
        self.pointMap = [
            [0,  0,  0,  0,  0,  0,  0,  0],
            [5, 10, 10, 10, 10, 10, 10,  5],
           [-5,  0,  0,  0,  0,  0,  0, -5],
           [-5,  0,  0,  0,  0,  0,  0, -5],
           [-5,  0,  0,  0,  0,  0,  0, -5],
           [-5,  0,  0,  0,  0,  0,  0, -5],
           [-5,  0,  0,  0,  0,  0,  0, -5],
            [0,  0,  0,  5,  5,  0,  0,  0]
        ]
        self.baseValue = 500

        if colour == "white":
            self.symbol = "♖"
            self.direction = 1
        else:
            self.symbol = "♜"
            self.direction = -1

    def getLegalMoves(self, board: "Board"):
        moves = []

        # 1. Get the necessary info for the bitboard function
        rook_square_index = board._pos_to_index(self.position)
        friendly_pieces_bb = board.white_pieces if self.colour == 'white' else board.black_pieces
        all_pieces_bb = board.all_pieces

        # 2. Call the fast bitboard function to get a bitboard of legal moves
        legal_moves_bb = get_rook_moves(rook_square_index, friendly_pieces_bb, all_pieces_bb)

        # 3. Convert the bitboard of moves back into a list of Move objects
        while legal_moves_bb:
            target_square_index = (legal_moves_bb & -legal_moves_bb).bit_length() - 1

            target_pos = INDEX_TO_SQUARE[target_square_index]

            target_piece = board.getPieceAt(target_pos)
            is_capture = target_piece is not None

            moves.append(Move(self, target_pos, is_capture))

            # "Pop" the bit to move to the next one
            legal_moves_bb &= legal_moves_bb - 1

        return moves
