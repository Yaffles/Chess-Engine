
import pygame
import sys
from time import time
import random


from Board import Board
from Evaluator import Evaluator
from Move import Move


WIDTH, HEIGHT = 800, 800  # Screen dimensions
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
LIGHT_SQUARE = (238, 238, 210)
DARK_SQUARE = (118, 150, 86)
HIGHLIGHT_COLOR = (255, 255, 0, 100) # Yellow with transparency


pygame.init()
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Chess Game")


PIECE_IMAGES = {}

def load_images():
    """Load all chess piece images from the 'images' folder."""
    pieces = ['wP', 'wR', 'wN', 'wB', 'wQ', 'wK', 'bP', 'bR', 'bN', 'bB', 'bQ', 'bK']
    for piece in pieces:
        try:
            # The image files should be in a subdirectory named 'images'
            PIECE_IMAGES[piece] = pygame.transform.scale(
                pygame.image.load(f"images/{piece}.png"), (SQUARE_SIZE, SQUARE_SIZE)
            )
        except pygame.error as e:
            print(f"Error loading image for {piece}: {e}")
            print("\nEnsure you have a folder named 'images' with all the required piece PNG files.")
            sys.exit()
    print("Images loaded successfully.")

# --- Drawing Functions ---
def draw_board(win):
    """Draws the chessboard squares."""
    for row in range(ROWS):
        for col in range(COLS):
            color = LIGHT_SQUARE if (row + col) % 2 == 0 else DARK_SQUARE
            pygame.draw.rect(win, color, (col * SQUARE_SIZE, row * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE))

def draw_pieces(win, board):
    """Draws the pieces on the board based on the board state."""
    for row in range(ROWS):  # Pygame row: 0 to 7 (top to bottom)
        for col in range(COLS):  # Pygame col: 0 to 7 (left to right)

            # --- COORDINATE TRANSLATION ---
            # Convert Pygame's (row, col) to your board's (x, y) coordinates
            # Your system has (1,1) at the bottom-left
            board_x = col + 1
            board_y = 8 - row

            piece = board.getPieceAt((board_x, board_y)) # Use translated coordinates
            if piece is not None:
                # The key for PIECE_IMAGES should match the piece's symbol (e.g., 'wP')
                key = piece.colour[0] + piece.notation.upper()

                # Draw the piece at the original Pygame screen coordinates
                win.blit(PIECE_IMAGES[key], (col * SQUARE_SIZE, row * SQUARE_SIZE))

def highlight_moves(win, moves):
    """Draws transparent circles on squares for legal moves."""
    if not moves:
        return

    s = pygame.Surface((SQUARE_SIZE, SQUARE_SIZE), pygame.SRCALPHA)
    s.fill(HIGHLIGHT_COLOR)

    for move in moves:
        # move.position is in your board's coordinate system (e.g., (1,1) for a1)
        board_x, board_y = move.end_position

        # --- COORDINATE TRANSLATION ---
        # Convert your board's (x,y) to Pygame's grid (col, row)
        col = board_x - 1
        row = 8 - board_y

        # Draw the highlight on the correct screen square
        win.blit(s, (col * SQUARE_SIZE, row * SQUARE_SIZE))



# --- Main Game Loop ---
def main():
    """The main function to run the chess game."""
    run = True
    clock = pygame.time.Clock()

    board = Board()
    evaluator = Evaluator(board)
    load_images()

    selected_piece = None
    selected_piece_pos = None
    legal_moves_for_selected = []

    current_player = "white" # Start with white's turn

    while run:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            # --- Player's Turn (Mouse Input) ---
            if current_player == "black" and event.type == pygame.MOUSEBUTTONDOWN:
                mouseX, mouseY = pygame.mouse.get_pos()

                # Get Pygame grid coordinates
                col = mouseX // SQUARE_SIZE
                row = mouseY // SQUARE_SIZE

                # --- COORDINATE TRANSLATION ---
                board_pos = (col + 1, 8 - row)

                if selected_piece_pos == board_pos: # Deselect piece
                    selected_piece = None
                    selected_piece_pos = None
                    legal_moves_for_selected = []
                    continue

                # Check if a valid move is being made
                is_legal_move = False
                for move in legal_moves_for_selected:
                    # move.end_position is already in board coordinates
                    if move.end_position == board_pos:
                        # movePieceByPositions expects board coordinates
                        board.makeMove(move)

                        print(f"Player move: {move.getNotation()}")

                        selected_piece = None
                        selected_piece_pos = None
                        legal_moves_for_selected = []
                        is_legal_move = True
                        current_player = "white" # Switch to AI's turn
                        break

                if is_legal_move:
                    continue

                # Select a piece
                piece = board.getPieceAt(board_pos) # Use translated board coordinates
                if piece and piece.colour == "black":
                    selected_piece = piece
                    selected_piece_pos = board_pos # Store selection in board coordinates
                    legal_moves_for_selected = piece.getLegalMoves(board)
                else:
                    selected_piece = None
                    selected_piece_pos = None
                    legal_moves_for_selected = []



        # --- AI's Turn ---
        if current_player == "white":
            draw_board(WIN)
            if selected_piece:
                highlight_moves(WIN, legal_moves_for_selected)
            draw_pieces(WIN, board)

            pygame.display.flip()
            winner = board.getWinner()
            if winner:
                print(f"{winner.capitalize()} wins!")
                run = False
                continue

            print("AI is thinking...")
            start_time = time()

            # Using your existing evaluator to get the best move for black
            bestMove, bestEval = evaluator.getBestMove(5) # Depth can be adjusted

            end_time = time()
            print(f"AI found move: {bestMove.getNotation()} with eval {bestEval} in {end_time - start_time:.2f}s")

            board.makeMove(bestMove)
            current_player = "black"


        # --- Drawing everything ---
        draw_board(WIN)
        if selected_piece:
            highlight_moves(WIN, legal_moves_for_selected)
        draw_pieces(WIN, board)

        pygame.display.flip()

        # --- Check for game over ---
        winner = board.getWinner()
        if winner:
            print(f"{winner.capitalize()} wins!")
            run = False

        clock.tick(60) # Limit FPS to 60

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
