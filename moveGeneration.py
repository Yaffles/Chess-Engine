from Piece import Piece
from Move import Move
from typing import TYPE_CHECKING


if TYPE_CHECKING:
    from Board import Board  # only imported for type checking, not at runtime

# --- Constants and Pre-computation Data ---

# A mapping from a 0-63 index to a (col, row) tuple (1-8)
INDEX_TO_SQUARE = [(col, row) for row in range(1, 9) for col in range(1, 9)]

# File masks to prevent wrap-around moves for king and knights
NOT_A_FILE = 0xfefefefefefefefe  # ~0x0101010101010101
NOT_H_FILE = 0x7f7f7f7f7f7f7f7f  # ~0x8080808080808080
BOARD_MASK = 0xffffffffffffffff

# Pre-computed attack tables
KING_ATTACKS = [0] * 64
ROOK_ATTACKS_NORTH = [0] * 64
ROOK_ATTACKS_SOUTH = [0] * 64
ROOK_ATTACKS_EAST = [0] * 64
ROOK_ATTACKS_WEST = [0] * 64

# --- King Move Generation ---

def precompute_king_attacks():
    """
    Pre-computes the attack patterns for a king on each square of an empty board.
    """
    for square in range(64):
        king_bb = 1 << square
        attacks = 0

        # North
        attacks |= (king_bb << 8) & BOARD_MASK
        # South
        attacks |= (king_bb >> 8)
        # East
        attacks |= (king_bb << 1) & NOT_A_FILE
        # West
        attacks |= (king_bb >> 1) & NOT_H_FILE
        # North-East
        attacks |= (king_bb << 9) & NOT_A_FILE
        # North-West
        attacks |= (king_bb << 7) & NOT_H_FILE
        # South-East
        attacks |= (king_bb >> 7) & NOT_A_FILE
        # South-West
        attacks |= (king_bb >> 9) & NOT_H_FILE

        KING_ATTACKS[square] = attacks & BOARD_MASK

def get_king_moves(king_square: int, friendly_pieces_bb: int) -> int:
    """
    Generates a bitboard of legal king moves.
    :param king_square: The 0-63 index of the king.
    :param friendly_pieces_bb: A bitboard of all pieces of the same color.
    :return: A bitboard where each '1' is a legal destination square.
    """
    attack_mask = KING_ATTACKS[king_square]
    return attack_mask & ~friendly_pieces_bb


# --- Rook Move Generation (Corrected) ---

def get_msb_index(bb: int) -> int:
    """Gets the index of the most significant bit."""
    return bb.bit_length() - 1

def precompute_rook_attacks():
    """
    (CORRECTED) Calculates the rook's attack rays for each square on an empty board.
    This version does not modify its own loop iterator.
    """
    for sq in range(64):
        rank = sq // 8
        file = sq % 8

        # North
        for r in range(rank + 1, 8):
            ROOK_ATTACKS_NORTH[sq] |= 1 << (r * 8 + file)
        # South
        for r in range(rank - 1, -1, -1):
            ROOK_ATTACKS_SOUTH[sq] |= 1 << (r * 8 + file)
        # East
        for f in range(file + 1, 8):
            ROOK_ATTACKS_EAST[sq] |= 1 << (rank * 8 + f)
        # West
        for f in range(file - 1, -1, -1):
            ROOK_ATTACKS_WEST[sq] |= 1 << (rank * 8 + f)

def get_rook_moves(rook_square: int, friendly_pieces_bb: int, all_pieces_bb: int) -> int:
    """Generates a bitboard of legal rook moves using pre-computed rays."""
    ray_north = ROOK_ATTACKS_NORTH[rook_square]
    ray_south = ROOK_ATTACKS_SOUTH[rook_square]
    ray_east = ROOK_ATTACKS_EAST[rook_square]
    ray_west = ROOK_ATTACKS_WEST[rook_square]

    # Find blockers on each ray to trim the attacks
    blockers_north = ray_north & all_pieces_bb
    if blockers_north:
        first_blocker_idx = (blockers_north & -blockers_north).bit_length() - 1
        ray_north &= ~ROOK_ATTACKS_NORTH[first_blocker_idx]

    blockers_south = ray_south & all_pieces_bb
    if blockers_south:
        first_blocker_idx = get_msb_index(blockers_south)
        ray_south &= ~ROOK_ATTACKS_SOUTH[first_blocker_idx]

    blockers_east = ray_east & all_pieces_bb
    if blockers_east:
        first_blocker_idx = (blockers_east & -blockers_east).bit_length() - 1
        ray_east &= ~ROOK_ATTACKS_EAST[first_blocker_idx]

    blockers_west = ray_west & all_pieces_bb
    if blockers_west:
        first_blocker_idx = get_msb_index(blockers_west)
        ray_west &= ~ROOK_ATTACKS_WEST[first_blocker_idx]

    all_moves_bb = ray_north | ray_south | ray_east | ray_west
    return all_moves_bb & ~friendly_pieces_bb


# --- Run All Pre-computations on Module Load ---
precompute_king_attacks()
precompute_rook_attacks()


class King(Piece):
    def __init__(self, colour, position, board):
        super().__init__(colour, position, board)
        self.type = 'King'
        self.notation = "K"
        # Piece-specific attributes...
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

        # Loop through the bits in the legal moves bitboard
        while legal_moves_bb:
            # Isolate the least significant bit (LSB)
            lsb = legal_moves_bb & -legal_moves_bb

            # Get the index of that bit
            target_square_index = lsb.bit_length() - 1

            if 0 <= target_square_index < 64:
                target_pos = INDEX_TO_SQUARE[target_square_index]
                target_piece = board.getPieceAt(target_pos)
                is_capture = target_piece is not None
                moves.append(Move(self, target_pos, is_capture))

            # Remove the LSB to process the next move in the next iteration
            legal_moves_bb &= legal_moves_bb - 1

        return moves
