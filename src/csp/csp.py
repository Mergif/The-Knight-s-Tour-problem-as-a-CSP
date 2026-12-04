"""Backtracking with Warnsdorff's degree heuristic."""


def csp_backtracking(knight):
    knight.explored_nodes += 1
    if len(knight.assignment) == 64:
        return knight

    # Score each current candidate by its legal onward degree. Since the
    # candidate is unvisited, temporarily adding it makes this count exclude it.
    scored_moves = []
    for move in knight.possibleMoves():
        knight.addMove(move)
        onward_count = len(knight.possibleMoves())
        knight.removeMove()
        scored_moves.append((onward_count, move))

    # Python's stable sort preserves the original fixed move order on ties.
    scored_moves.sort(key=lambda item: item[0])
    for _, move in scored_moves:
        if knight.consistent(move):
            knight.addMove(move)
            result = csp_backtracking(knight)
            if result is not None:
                return result
            knight.removeMove()
    return None
