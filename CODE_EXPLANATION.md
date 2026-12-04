# Project Code Explanation

This guide explains what each project file, class, and function does. It focuses on how the parts work together rather than describing source line by line.

## Project overview

The project solves the Knight's Tour on an 8×8 board. The knight starts at `(0, 0)`, visits every square once, and uses legal knight moves only.

There are two independent solvers:

- **Basic backtracking** tries legal moves in a fixed order.
- **Warnsdorff backtracking** tries the move with the fewest legal onward moves first. If that choice reaches a dead end, it backtracks and tries another move. It is deterministic and does not use random movement.

The GUI uses Warnsdorff's solver. The terminal program allows choosing either solver and defaults to Warnsdorff.

## `src/csp/knight.py` — search state

This file defines the chessboard size, the possible knight offsets, and the `Knight` class.

### Constants

- `BOARD_SIZE`: sets the board to 8×8.
- `MOVES`: contains the eight legal changes to `(row, column)`. Their fixed order also determines tie order in the heuristic solver.

### `Knight` class

A `Knight` instance represents one point in a solver's search.

- `position`: the knight's current square.
- `assignment`: the sequence of squares in the tour so far, starting with `(0, 0)`.
- `visited`: a set used to prevent revisiting squares.
- `explored_nodes`: number of recursive search states visited by a solver.

Methods:

- `inside_board(position)`: returns whether a coordinate is within the 8×8 board.
- `possibleMoves()`: returns in-bounds, unvisited destinations reachable by one knight move from the current square.
- `consistent(move)`: checks board bounds, that the square is unvisited, and that the move has the proper knight shape.
- `addMove(move)`: validates a move and updates the current position, ordered assignment, and visited set.
- `removeMove()`: removes the last move and restores the prior position. The starting square cannot be removed.

Together, `assignment` and `visited` implement the path and all-different constraint. The move methods enforce legal movement and board boundaries.

## `src/csp/backtracking.py` — basic solver

### `backtracking(knight)`

This is the basic recursive backtracking algorithm.

1. Count the current recursive state.
2. Return the knight state if its assignment has 64 squares.
3. Get legal unvisited moves in the fixed `MOVES` order.
4. Add each move and recursively search from it.
5. If a branch fails, call `removeMove()` to restore the state and try the next move.
6. Return `None` if no candidate completes the tour.

It does not use heuristics or random selection. Its fixed order makes the search repeatable, though it can explore many more states than the Warnsdorff solver.

## `src/csp/csp.py` — heuristic solver

### `csp_backtracking(knight)`

This is a separate recursive solver that uses Warnsdorff's degree heuristic at every step.

For each legal candidate, it temporarily moves the knight there and counts that square's legal onward moves. It restores the original state after counting, then sorts candidates from the fewest onward moves to the most. Stable sorting preserves the original move order when scores tie.

It then tries candidates recursively. A dead end triggers `removeMove()` and the next candidate is considered. The heuristic guides the order; backtracking still allows other branches to be explored.

## `src/csp/__init__.py` and `src/__init__.py` — Python packages

These files let Python import the project modules using paths such as `src.csp.knight`.

`src/csp/__init__.py` also makes `Knight`, `MOVES`, `backtracking`, and `csp_backtracking` the public names of the CSP package. `src/__init__.py` marks the top-level `src` directory as a package.

## `main.py` — terminal program

Functions:

- `choose_algorithm()`: displays both solver options. Enter selects Warnsdorff by default; entering `1` selects basic backtracking.
- `display_solution(solution)`: prints the tour as an 8×8 grid whose cells show their move numbers.
- `run_solver(solver)`: creates a fresh `Knight`, times the selected solver, reports whether it found a tour and how many nodes it explored, then displays the tour.
- `main()`: gets the selection, chooses the corresponding solver, and calls `run_solver`.

Run it from the project folder with `python main.py`.

## `gui.py` — graphical interface

### `KnightTourGUI` class

This class builds and operates the simple Tkinter window. It loads the board and knight artwork from `assets/`, shows the tour, and provides **SOLVE**, **PAUSE/PLAY**, and **REPLAY** buttons.

Important state:

- `path` stores the solved sequence of board coordinates.
- `step` is the number of tour squares currently shown.
- `running` records whether the animation is playing.
- `searching` prevents starting a duplicate solve while one is active.
- `result_queue` carries the solver result from the background worker to Tkinter's main thread.
- `after_id` tracks the scheduled animation callback so it can be cancelled.

Methods:

- `__init__(root)`: loads the assets, initializes animation state, builds the window, and registers window-close handling.
- `solve()`: starts Warnsdorff's solver on a background thread so the interface remains responsive while it searches.
- `check_result()`: checks the result queue. When a tour is ready, it enables playback controls and starts the animation.
- `draw_board()`: resizes and draws the board, highlights visited squares, draws the route and move numbers, and places the knight sprite on its latest square.
- `advance()`: advances the animation by one square and schedules the next step until the tour is complete.
- `toggle_pause()`: pauses or resumes playback.
- `replay()`: resets the step and plays the tour from its beginning.
- `close()`: cancels a pending animation callback and closes the window.

The module-level `main()` creates the Tkinter root window, creates `KnightTourGUI`, and starts Tkinter's event loop. The GUI always uses Warnsdorff; use the terminal program to compare both solvers.

Run it with `python gui.py` from the project folder.

## `tests.py` — validation

Functions:

- `validate_solution(solution)`: checks the start square, path length, uniqueness, board bounds, and legal knight moves between consecutive squares.
- `check_state_operations()`: checks the initial state, legal move generation, consistency checks, and that adding then removing a move restores the original state.
- `main()`: runs the state checks, executes both solvers on separate fresh `Knight` objects, validates both tours, and prints each solver's explored-node count.

Run the checks with `python tests.py`. The basic solver can take significantly longer because it uses no move-ordering heuristic.

## Assets and dependencies

- `assets/board.png`: pastel chessboard artwork used by the GUI.
- `assets/knight.png`: knight sprite shown during animation.
- `assets/PressStart2P-Regular.ttf`: pixel-style font used for move labels.
- `requirements.txt`: lists Pillow, which the GUI uses for image cropping, resizing, drawing, and conversion to Tkinter images. Tkinter is included with many Python installations but may need to be installed separately on some Linux systems.
- `Project 3.pdf`: the professor's assignment description.
