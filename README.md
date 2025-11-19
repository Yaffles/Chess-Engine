# Chess Engine


A performant chess engine built from scratch in Python

![Screenshot of your chessboard printed in the terminal](screenshot.png)

---

## Features

This chess engine was / is being built with a focus on creating a performant search algorithm.

*   **Alpha-Beta Pruning:** A Negamax alpha-beta search algorithm to efficiently evaluate.
*   **Bitboard Representation:** A hybrid board model that uses bitboards for fast, pre-computed move generation.
*   **Zobrist Hashing:** Incremental hash updates for board positions, allowing for a transposition table to cache evaluations.
*   **Move Ordering Heuristics:** Prioritizes promising moves in the search order to increase the effectiveness of alpha-beta pruning. This includes:
    *   **MVV-LVA:** (Most Valuable Victim - Least Valuable Attacker) for captures.
    *   **Principal Variation (Hash Move):** The best move from the transposition table is always searched first.



### How to Play

The engine is currently run from the main script. You can set the starting position and search depth.


1.  Run the script:
    ```sh
    python main_gui.py
    ```

2.  More more efficient / faster, install PyPy and run the script with it (need to manually install dependencies):
    ```sh
    pypy main_gui.py
    ```

## To-Do

*   [ ] Implement complete bitboard move generation.
*   [ ] Add more advanced move ordering.
*   [ ] Improve the evaluation function with more positional concepts.
*   [ ] Create a simple UCI (Universal Chess Interface) to allow the engine to play against other engines or GUIs.
