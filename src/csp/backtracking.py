"""Plain recursive backtracking in the move list's fixed order."""


def backtracking(knight):
    knight.explored_nodes += 1
    if len(knight.assignment) == 64:
        return knight

    all_possible_moves = knight.possibleMoves()
    for move in all_possible_moves:
        if knight.consistent(move):
            knight.addMove(move)
            result = backtracking(knight)
            if result is not None:
                return result
            knight.removeMove()
    return None
