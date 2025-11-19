from Piece import Piece
from Move import Move
from typing import TYPE_CHECKING
from moveGeneration import get_king_moves, INDEX_TO_SQUARE

if TYPE_CHECKING:
    from Board import Board  # only imported for type checking, not at runtime

class King(Piece):
    def __init__(self, colour, position, board):
        super().__init__(colour, position, board)
        self.type = 'King'
        self.notation = "K"
        self.pointMap = [
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-30,-40,-40,-50,-50,-40,-40,-30],
            [-20,-30,-30,-40,-40,-30,-30,-20],
            [-10,-20,-20,-20,-20,-20,-20,-10],
             [20, 20,  0,  0,  0,  0, 20, 20],
             [20, 30, 10,  0,  0, 10, 30, 20]
        ]
        self.baseValue = 10000
        if colour == "white":
            self.symbol = "♔"
            self.direction = 1
        else:
            self.symbol = "♚"
            self.direction = -1

    def getLegalMoves(self, board: "Board"):
        moves = []

        king_square_index = board._pos_to_index(self.position)
        friendly_pieces_bb = board.white_pieces if self.colour == 'white' else board.black_pieces



        legal_moves_bb = get_king_moves(king_square_index, friendly_pieces_bb)

        while legal_moves_bb:
            # Isolate the least significant bit (LSB)
            lsb = legal_moves_bb & -legal_moves_bb


            # Find the index of the LSB.
            # target_square_index = 0
            # temp_lsb = lsb
            # while (temp_lsb >> 1):
            #     temp_lsb >>= 1
            #     target_square_index += 1

            # lsb = legal_moves_bb & -legal_moves_bb
            target_square_index = lsb.bit_length() - 1

            # Defensive check
            if 0 <= target_square_index < 64:
                target_pos = INDEX_TO_SQUARE[target_square_index]
                target_piece = board.getPieceAt(target_pos)
                is_capture = target_piece is not None
                moves.append(Move(self, target_pos, is_capture))

            legal_moves_bb &= legal_moves_bb - 1

        return moves
