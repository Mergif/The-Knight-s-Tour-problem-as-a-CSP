"""Direct state and correctness checks for both Knight's Tour solvers."""

from src.csp.backtracking import backtracking
from src.csp.csp import csp_backtracking
from src.csp.knight import Knight


def validate_solution(solution):
    assert solution[0] == (0, 0)
    assert len(solution) == 64
    assert len(set(solution)) == 64
    assert all(0 <= row < 8 and 0 <= col < 8 for row, col in solution)
    for first, second in zip(solution, solution[1:]):
        delta = (abs(first[0] - second[0]), abs(first[1] - second[1]))
        assert delta in ((1, 2), (2, 1))


def check_state_operations():
    knight = Knight()
    assert knight.position == (0, 0)
    assert knight.assignment == [(0, 0)]
    assert knight.visited == {(0, 0)}
    assert knight.possibleMoves() == [(1, 2), (2, 1)]
    assert knight.consistent((1, 2))
    assert not knight.consistent((1, 1))
    knight.addMove((1, 2))
    assert knight.position == (1, 2)
    assert (1, 2) in knight.visited and knight.assignment[-1] == (1, 2)
    knight.removeMove()
    assert knight.position == (0, 0)
    assert knight.assignment == [(0, 0)] and knight.visited == {(0, 0)}


def main():
    check_state_operations()
    results = []
    for name, solver in (("Basic", backtracking), ("Warnsdorff", csp_backtracking)):
        knight = Knight()
        solution = solver(knight)
        assert solution is not None, f"{name} solver did not find a tour"
        validate_solution(solution.assignment)
        results.append((name, knight.explored_nodes, solution.assignment[:]))
        print(f"{name}: valid tour; explored {knight.explored_nodes} nodes")
    print("All state and solution checks passed.")
    return results


if __name__ == "__main__":
    main()
