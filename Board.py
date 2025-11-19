from pieces.Pawn import Pawn
from pieces.Rook import Rook
from pieces.Knight import Knight
from pieces.Bishop import Bishop
from pieces.Queen import Queen
from pieces.King import King
from Piece import Piece
from zobrist import ZOBRIST_TABLE, ZOBRIST_BLACK_TO_MOVE, PIECE_TO_INDEX

from typing import List
from time import time

SQUARE_TO_BIT = {
    (col, row): (row - 1) * 8 + (col - 1)
    for row in range(1, 9) for col in range(1, 9)
}
# 8x8
class Board:
    def __init__(self, fen: str = None):
        self.pieces = []

        self.board_array = [None] * 64
        # --- NEW: Initialize Bitboards ---
        self.PIECE_TO_BB_INDEX = {
            ('Pawn', 'white'): 0, ('Knight', 'white'): 1, ('Bishop', 'white'): 2,
            ('Rook', 'white'): 3, ('Queen', 'white'): 4, ('King', 'white'): 5,
            ('Pawn', 'black'): 6, ('Knight', 'black'): 7, ('Bishop', 'black'): 8,
            ('Rook', 'black'): 9, ('Queen', 'black'): 10, ('King', 'black'): 11,
        }
        # Store bitboards in a list for fast integer indexing
        self.piece_bitboards = [0] * 12

        self.zobrist_hash = 0
        self.turn = 'white'
        if fen:
            self.setupFEN(fen)
        else:
            self.setup()

    # --- NEW: Helper functions to convert between position tuples and array indices ---
    def _pos_to_index(self, position):
        """Converts a (col, row) tuple to a 0-63 array index."""
        col, row = position
        return (row - 1) * 8 + (col - 1)

    def is_on_board(self, position):
        """Checks if a position (col, row) is within the 1-8 bounds of the board."""
        col, row = position
        return 1 <= col <= 8 and 1 <= row <= 8

    def setup(self):
        # Pawns
        for i in range(1,9):
            self.addPiece(Pawn('white', (i, 2), self))
            self.addPiece(Pawn('black', (i, 7), self))
        # Rooks
        self.addPiece(Rook('white', (1, 1), self))
        self.addPiece(Rook('white', (8, 1), self))
        self.addPiece(Rook('black', (1, 8), self))
        self.addPiece(Rook('black', (8, 8), self))
        # Knights
        self.addPiece(Knight('white', (2, 1), self))
        self.addPiece(Knight('white', (7, 1), self))
        self.addPiece(Knight('black', (2, 8), self))
        self.addPiece(Knight('black', (7, 8), self))
        # Bishops
        self.addPiece(Bishop('white', (3, 1), self))
        self.addPiece(Bishop('white', (6, 1), self))
        self.addPiece(Bishop('black', (3, 8), self))
        self.addPiece(Bishop('black', (6, 8), self))
        # Queens
        self.addPiece(Queen('white', (4, 1), self))
        self.addPiece(Queen('black', (4, 8), self))
        # Kings
        self.addPiece(King('white', (5, 1), self))
        self.addPiece(King('black', (5, 8), self))

        self._update_bitboards()
        self._calculate_initial_hash()

    def setupFEN(self, fen: str):
        """
        Sets up the board state from a FEN string.
        Note: This implementation only handles the piece placement part of the FEN.
        """
        # Clear the board before setting up the new position
        self.pieces = []

        # Map FEN characters to piece classes and colors
        fen_map = {
            'p': (Pawn, 'black'), 'r': (Rook, 'black'), 'n': (Knight, 'black'),
            'b': (Bishop, 'black'), 'q': (Queen, 'black'), 'k': (King, 'black'),
            'P': (Pawn, 'white'), 'R': (Rook, 'white'), 'N': (Knight, 'white'),
            'B': (Bishop, 'white'), 'Q': (Queen, 'white'), 'K': (King, 'white'),
        }

        # The first part of the FEN string is the piece placement
        placement_data = fen.split(' ')[0]
        ranks = placement_data.split('/')

        # FEN starts from rank 8 and goes down to 1
        for y, rank_str in enumerate(ranks):
            rank = 8 - y
            file = 1
            for char in rank_str:
                if char.isdigit():
                    # Skip the number of empty squares specified by the digit
                    file += int(char)
                elif char in fen_map:
                    # Get the piece type and color from our map
                    PieceClass, color = fen_map[char]
                    position = (file, rank)

                    # Create and add the piece to the board
                    self.addPiece(PieceClass(color, position, self))
                    file += 1

        self.turn = 'white' if fen.split(' ')[1] == 'w' else 'black'
        self._update_bitboards()
        self._calculate_initial_hash()

    def _calculate_initial_hash(self):
        """Calculates the Zobrist hash from scratch for the initial position."""
        self.zobrist_hash = 0
        for piece in self.pieces:
            piece_index = PIECE_TO_INDEX[(piece.type, piece.colour)]
            square_index = SQUARE_TO_BIT[piece.position]
            self.zobrist_hash ^= ZOBRIST_TABLE[piece_index][square_index]

        if self.turn == 'black':
            self.zobrist_hash ^= ZOBRIST_BLACK_TO_MOVE

    def _update_bitboards(self):
        """
        Recalculates all bitboards from the self.pieces list.
        This is slow, so we only call it during setup.
        """
        # Reset all bitboards
        self.white_pawns = self.white_knights = self.white_bishops = self.white_rooks = self.white_queens = self.white_king = 0
        self.black_pawns = self.black_knights = self.black_bishops = self.black_rooks = self.black_queens = self.black_king = 0

        piece_map = {
            ('Pawn', 'white'): 'white_pawns', ('Knight', 'white'): 'white_knights',
            ('Bishop', 'white'): 'white_bishops', ('Rook', 'white'): 'white_rooks',
            ('Queen', 'white'): 'white_queens', ('King', 'white'): 'white_king',
            ('Pawn', 'black'): 'black_pawns', ('Knight', 'black'): 'black_knights',
            ('Bishop', 'black'): 'black_bishops', ('Rook', 'black'): 'black_rooks',
            ('Queen', 'black'): 'black_queens', ('King', 'black'): 'black_king',
        }

        for piece in self.pieces:
            bit_pos = SQUARE_TO_BIT[piece.position]
            bitboard_name = piece_map[(piece.type, piece.colour)]
            # getattr/setattr lets us use the string name to get/set the attribute
            current_bb = getattr(self, bitboard_name)
            setattr(self, bitboard_name, current_bb | (1 << bit_pos))

        # Update convenience bitboards
        self.white_pieces = self.white_pawns | self.white_knights | self.white_bishops | self.white_rooks | self.white_queens | self.white_king
        self.black_pieces = self.black_pawns | self.black_knights | self.black_bishops | self.black_rooks | self.black_queens | self.black_king
        self.all_pieces = self.white_pieces | self.black_pieces

    def _toggle_bit(self, piece_type, colour, position):
        """Helper to flip a bit on the correct bitboard."""
        mask = 1 << SQUARE_TO_BIT[position]

        # 1. Update the specific piece bitboard using the pre-calculated index
        bb_index = self.PIECE_TO_BB_INDEX[(piece_type, colour)]
        self.piece_bitboards[bb_index] ^= mask

        # 2. Update the convenience bitboards
        if colour == 'white':
            self.white_pieces ^= mask
        else:
            self.black_pieces ^= mask
        self.all_pieces ^= mask



    def addPiece(self, piece):
        self.pieces.append(piece)
        index = self._pos_to_index(piece.position)
        self.board_array[index] = piece

    def removePiece(self, piece):
        self.pieces.remove(piece)
        index = self._pos_to_index(piece.position)
        self.board_array[index] = None

    def isEmpty(self, position):
        if not self.is_on_board(position):
            return True
        index = self._pos_to_index(position)
        return self.board_array[index] is None


    def getPieceAt(self, position):
        if not self.is_on_board(position):
            return None

        index = self._pos_to_index(position)
        return self.board_array[index]

    def isColourAt(self, position, colour):
        piece = self.getPieceAt(position)
        return piece is not None and piece.colour == colour

    def isEnemyAt(self, position, colour):
        piece = self.getPieceAt(position)
        return piece is not None and piece.colour != colour

    def attackedByPawn(self, position, pieceColour):
        """
        Checks if a square is attacked by an opponent's pawn using bitboards.
        'pieceColour' is the color of the PIECE on the square, so we check for attacks by the OPPONENT.
        """
        bit_pos = SQUARE_TO_BIT[position]
        target_bb = 1 << bit_pos

        if pieceColour == 'white':
            # Check for black pawn attacks. A black pawn at NW would attack by shifting SE (+9).
            # So, to find the attacker, we shift the *target square* NW (-9) and check for a pawn.
            # We must also be careful not to wrap around from the A-file to the H-file.
            NOT_A_FILE = 0xfefefefefefefefe  # a mask to prevent wrap-around
            NOT_H_FILE = 0x7f7f7f7f7f7f7f7f  # a mask to prevent wrap-around

            attackers = ((target_bb << 9) & NOT_A_FILE) | ((target_bb << 7) & NOT_H_FILE)
            return (self.black_pawns & attackers) != 0
        else: # pieceColour is 'black'
            # Check for white pawn attacks. A white pawn at SW would attack by shifting NE (+9).
            # So, to find the attacker, we shift the *target square* SW (-9) and check.
            NOT_A_FILE = 0xfefefefefefefefe
            NOT_H_FILE = 0x7f7f7f7f7f7f7f7f

            attackers = ((target_bb >> 7) & NOT_A_FILE) | ((target_bb >> 9) & NOT_H_FILE)
            return (self.white_pawns & attackers) != 0


    def makeMove(self, move: "Move"):
        start_pos = move.start_position
        end_pos = move.end_position
        moving_piece = move.piece

        start_index = self._pos_to_index(start_pos)
        end_index = self._pos_to_index(end_pos)
        target_piece = self.board_array[end_index]

        # --- START OF FIX ---
        # 1. "Pick up" the moving piece from its starting square
        self._toggle_bit(moving_piece.type, moving_piece.colour, start_pos)
        # --- END OF FIX ---

        moving_piece_idx = PIECE_TO_INDEX[(moving_piece.type, moving_piece.colour)]
        self.zobrist_hash ^= ZOBRIST_TABLE[moving_piece_idx][start_index]

        if target_piece:
            captured_piece_idx = PIECE_TO_INDEX[(target_piece.type, target_piece.colour)]
            self.zobrist_hash ^= ZOBRIST_TABLE[captured_piece_idx][end_index]
            move.captured_piece = target_piece
            self.pieces.remove(target_piece)

            # --- START OF FIX ---
            # 2. If a piece was captured, remove it from the bitboards
            self._toggle_bit(target_piece.type, target_piece.colour, end_pos)
            # --- END OF FIX ---


        self.zobrist_hash ^= ZOBRIST_TABLE[moving_piece_idx][end_index]
        self.zobrist_hash ^= ZOBRIST_BLACK_TO_MOVE
        self.turn = 'black' if self.turn == 'white' else 'white'

        self.board_array[start_index] = None
        self.board_array[end_index] = moving_piece
        moving_piece.move(end_pos)

        # 3. "Place" the moving piece on its new square
        self._toggle_bit(moving_piece.type, moving_piece.colour, end_pos)


    def undoMove(self, move: "Move"):
        start_pos = move.start_position
        end_pos = move.end_position
        moving_piece = move.piece

        start_index = self._pos_to_index(start_pos)
        end_index = self._pos_to_index(end_pos)
        moving_piece_idx = PIECE_TO_INDEX[(moving_piece.type, moving_piece.colour)]

        self.turn = 'black' if self.turn == 'white' else 'white'
        self.zobrist_hash ^= ZOBRIST_BLACK_TO_MOVE
        self.zobrist_hash ^= ZOBRIST_TABLE[moving_piece_idx][end_index]


        self._toggle_bit(moving_piece.type, moving_piece.colour, end_pos)


        moving_piece.move(start_pos)
        self.board_array[start_index] = moving_piece
        self.board_array[end_index] = move.captured_piece # Put captured piece (or None) back


        self._toggle_bit(moving_piece.type, moving_piece.colour, start_pos)

        if move.captured_piece:
            captured_piece = move.captured_piece
            captured_piece_idx = PIECE_TO_INDEX[(captured_piece.type, captured_piece.colour)]
            self.zobrist_hash ^= ZOBRIST_TABLE[captured_piece_idx][end_index]
            self.pieces.append(move.captured_piece)

            # If a piece was captured, "place" it back on the board
            self._toggle_bit(captured_piece.type, captured_piece.colour, end_pos)

            move.captured_piece = None

        self.zobrist_hash ^= ZOBRIST_TABLE[moving_piece_idx][start_index]





    def movePiece(self, piece, new_position):
        if piece in self.pieces:
            legalPositions = [move.position for move in piece.getLegalMoves(self)]
            if new_position in legalPositions:
                target_piece = self.getPieceAt(new_position)
                if target_piece and target_piece.colour != piece.colour:
                    self.removePiece(target_piece)
                piece.move(new_position)
            else:
                print(f"Invalid move for {piece.type} from {piece.position} to {new_position}")
        else:
            print("Piece not on board")

    def forceMovePiece(self, piece, new_position):
        target_piece = self.getPieceAt(new_position)
        if target_piece:
            self.removePiece(target_piece)
        piece.move(new_position)

    def movePieceByPositions(self, from_position, to_position, force=False):
        piece = self.getPieceAt(from_position)
        if piece:
            if force:
                self.forceMovePiece(piece, to_position)
            else:
                self.movePiece(piece, to_position)
        else:
            print("No piece at the starting position")

    def printBoard(self):
        for row in range(8,0, -1):
            s = ""
            for col in range(1, 9):
                piece = self.getPieceAt((col,row))
                symbol = piece.symbol + " " if piece else "◻ "
                s += symbol
            print(s)

    def boardHash(self):
        return self.zobrist_hash

    def getLegalMoves(self, colour):
        totalMoves = []
        pieces = self.getPiecesOfColour(colour)
        for piece in pieces:
            moves = piece.getLegalMoves(self)
            totalMoves += moves

        return totalMoves








    def getPiecesOfColour(self, colour) -> List["Piece"]:
        return [piece for piece in self.pieces if piece.colour == colour]

    def copy(self):
        new_board = Board()
        new_board.pieces = []
        for piece in self.pieces:
            piece_type = type(piece)
            new_piece = piece_type(piece.colour, piece.position, new_board)
            new_board.addPiece(new_piece)
        return new_board

    def getWinner(self):
        whiteKing = False
        blackKing = False
        for piece in self.pieces:
            if piece.type == "King":
                if piece.colour == "white":
                    whiteKing = True
                else:
                    blackKing = True
        if not whiteKing:
            return "black"
        elif not blackKing:
            return "white"
        else:
            return None
