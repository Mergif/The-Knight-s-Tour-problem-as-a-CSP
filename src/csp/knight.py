"""State for a Knight's Tour search on an 8 by 8 board."""

BOARD_SIZE = 8
MOVES = [
    (-2, -1), (-2, 1), (-1, -2), (-1, 2),
    (1, -2), (1, 2), (2, -1), (2, 1),
]


class Knight:
    def __init__(self):
        self.position = (0, 0)
        self.assignment = [(0, 0)]
        self.visited = {(0, 0)}
        # Used by the solver to report the number of visited search states.
        self.explored_nodes = 0

    @staticmethod
    def inside_board(position):
        row, col = position
        return 0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE

    def possibleMoves(self):
        row, col = self.position
        candidates = [(row + dr, col + dc) for dr, dc in MOVES]
        return [move for move in candidates
                if self.inside_board(move) and move not in self.visited]

    def consistent(self, move):
        if not self.inside_board(move) or move in self.visited:
            return False
        row_delta = abs(move[0] - self.position[0])
        col_delta = abs(move[1] - self.position[1])
        return (row_delta, col_delta) in ((1, 2), (2, 1))

    def addMove(self, move):
        if not self.consistent(move):
            raise ValueError(f"Inconsistent knight move: {move}")
        self.assignment.append(move)
        self.visited.add(move)
        self.position = move

    def removeMove(self):
        if len(self.assignment) <= 1:
            raise ValueError("Cannot remove the starting square")
        removed = self.assignment.pop()
        self.visited.remove(removed)
        self.position = self.assignment[-1]
