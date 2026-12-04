
# Project 3: Knight's Tour with CSP

This project finds a Knight's Tour on an 8×8 board. The knight starts at `(0, 0)`, visits every square exactly once, and uses only legal knight moves.

## Run the graphical interface

Install Pillow once, then launch the GUI:

```sh
python -m pip install -r requirements.txt
python gui.py
```

The GUI runs the smart Warnsdorff solver. Press **SOLVE** to find and animate a tour. Use **PAUSE/PLAY** to pause or continue and **REPLAY** to restart the animation.

## Run the terminal program

```sh
python main.py
```

Press Enter to run Warnsdorff's Rule, or enter `1` for basic backtracking. The terminal program reports the run time and explored search nodes and prints the tour.

## Validate the solvers

```sh
python tests.py
```

The checks validate knight state operations and confirm both solver results visit all 64 unique squares legally.

## Project files

- `gui.py`: simple Tkinter board, solver launch, and tour animation.
- `main.py`: terminal menu, timing, search-node count, and text board.
- `src/csp/knight.py`: knight state, move generation, consistency, and backtracking operations.
- `src/csp/backtracking.py`: fixed-order recursive backtracking.
- `src/csp/csp.py`: recursive backtracking ordered by Warnsdorff's Rule.
- `src/csp/__init__.py`: public names exported by the CSP package.
- `src/__init__.py`: marks `src` as a Python package.
- `tests.py`: state and solution validation for both solvers.
- `assets/board.png`, `assets/knight.png`, `assets/PressStart2P-Regular.ttf`: GUI artwork.
- `Project 3.pdf`: professor's assignment.

The GUI uses Pillow and Tkinter. The solvers and terminal program use only the Python standard library.

