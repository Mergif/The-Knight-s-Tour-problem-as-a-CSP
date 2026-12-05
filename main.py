"""Run either Knight's Tour backtracking algorithm from the terminal."""

import time

from src.csp.backtracking import backtracking
from src.csp.csp import csp_backtracking
from src.csp.knight import Knight


def choose_algorithm():
    """Ask which solver to run; Warnsdorff is the default choice."""
    print("Knight's Tour (start: (0, 0))")
    print("1. Basic Backtracking")
    print("2. Backtracking with CSP Heuristics (Warnsdorff's Rule) [default]")
    while True:
        choice = input("Select algorithm (1 or 2, press Enter for 2): ").strip()
        if not choice:
            return "2"
        if choice in ("1", "2"):
            return choice
        print("Please enter 1 or 2.")


def display_solution(solution):
    """Print the move number assigned to each square in the tour."""
    board = [["  ." for _ in range(8)] for _ in range(8)]
    for move_number, (row, col) in enumerate(solution):
        board[row][col] = f"{move_number:3}"
    print("\n".join(" ".join(row) for row in board))


def run_solver(solver):
    """Run the selected solver on a fresh knight and report its results."""
    knight = Knight()
    start_time = time.perf_counter()
    result = solver(knight)
    elapsed = time.perf_counter() - start_time
    solution = result.assignment[:] if result is not None else None
    print(f"Solution found: {'yes' if solution is not None else 'no'}")
    print(f"Execution time: {elapsed:.6f} seconds")
    print(f"Explored search nodes: {knight.explored_nodes}")
    print("Time Complexity: O(8^N)")
    print("Space Complexity: O(N)")
    if solution is not None:
        display_solution(solution)
    return solution, elapsed, knight.explored_nodes


def main():
    choice = choose_algorithm()
    solver = backtracking if choice == "1" else csp_backtracking
    run_solver(solver)


if __name__ == "__main__":
    main()
