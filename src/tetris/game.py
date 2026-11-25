"""Core rules for the Tetris game."""

from dataclasses import dataclass, field
from random import Random

WIDTH, HEIGHT = 10, 20
DIFFICULTIES = {"쉬움": 1100, "보통": 850, "어려움": 600}


def fall_interval(level: int, difficulty: str = "보통") -> int:
    """낙하 간격(밀리초); 레벨과 난이도에 따라 점점 짧아진다."""
    base = DIFFICULTIES.get(difficulty, DIFFICULTIES["보통"])
    return max(45, base - (level - 1) * 70)


SHAPES = {
    "I": [[1, 1, 1, 1]],
    "O": [[1, 1], [1, 1]],
    "T": [[0, 1, 0], [1, 1, 1]],
    "S": [[0, 1, 1], [1, 1, 0]],
    "Z": [[1, 1, 0], [0, 1, 1]],
    "J": [[1, 0, 0], [1, 1, 1]],
    "L": [[0, 0, 1], [1, 1, 1]],
}
COLORS = {"I": "cyan", "O": "yellow", "T": "purple", "S": "green", "Z": "red", "J": "blue", "L": "orange"}


@dataclass
class Piece:
    kind: str
    x: int
    y: int
    shape: list[list[int]]

    @classmethod
    def spawn(cls, kind: str) -> "Piece":
        shape = [row[:] for row in SHAPES[kind]]
        return cls(kind, (WIDTH - len(shape[0])) // 2, 0, shape)


@dataclass
class Board:
    cells: list[list[str | None]] = field(default_factory=lambda: [[None] * WIDTH for _ in range(HEIGHT)])


def rotate(shape: list[list[int]], clockwise: bool = True) -> list[list[int]]:
    if clockwise:
        return [list(row) for row in zip(*shape[::-1])]
    return [list(row) for row in zip(*shape)][::-1]


def collides(board: Board, piece: Piece) -> bool:
    for dy, row in enumerate(piece.shape):
        for dx, value in enumerate(row):
            if not value:
                continue
            x, y = piece.x + dx, piece.y + dy
            if x < 0 or x >= WIDTH or y >= HEIGHT:
                return True
            if y >= 0 and board.cells[y][x] is not None:
                return True
    return False


def clear_lines(board: Board) -> int:
    remaining = [row for row in board.cells if any(cell is None for cell in row)]
    cleared = HEIGHT - len(remaining)
    board.cells = ([[None] * WIDTH for _ in range(cleared)] + remaining)
    return cleared


class Game:
    def __init__(self, seed: int | None = None):
        self.rng = Random(seed)
        self.reset()

    def _draw_kind(self) -> str:
        if not self.bag:
            self.bag = list(SHAPES)
            self.rng.shuffle(self.bag)
        return self.bag.pop()

    def reset(self) -> None:
        self.board = Board()
        self.bag: list[str] = []
        self.next_kind = self._draw_kind()
        self.current = Piece.spawn(self.next_kind)
        self.next_kind = self._draw_kind()
        self.hold_kind: str | None = None
        self.hold_used = False
        self.score = self.lines = 0
        self.level = 1
        self.state = "playing" if not collides(self.board, self.current) else "over"

    def move(self, dx: int, dy: int = 0) -> bool:
        candidate = Piece(self.current.kind, self.current.x + dx, self.current.y + dy, self.current.shape)
        if collides(self.board, candidate):
            return False
        self.current = candidate
        if dy > 0:
            self.score += dy
        return True

    def rotate(self, clockwise: bool = True) -> bool:
        candidate_shape = rotate(self.current.shape, clockwise)
        for offset in (0, -1, 1, -2, 2):
            candidate = Piece(self.current.kind, self.current.x + offset, self.current.y, candidate_shape)
            if not collides(self.board, candidate):
                self.current = candidate
                return True
        return False

    def hard_drop(self) -> int:
        distance = 0
        while self.move(0, 1):
            distance += 1
        self.score += distance
        self.lock()
        return distance

    def hold(self) -> bool:
        if self.hold_used or self.state != "playing":
            return False
        outgoing = self.current.kind
        if self.hold_kind is None:
            self.hold_kind = outgoing
            self._spawn_next()
        else:
            self.current = Piece.spawn(self.hold_kind)
            self.hold_kind = outgoing
        self.hold_used = True
        if collides(self.board, self.current):
            self.state = "over"
        return True

    def _spawn_next(self) -> None:
        self.current = Piece.spawn(self.next_kind)
        self.next_kind = self._draw_kind()
        self.hold_used = False
        if collides(self.board, self.current):
            self.state = "over"

    def lock(self) -> None:
        for dy, row in enumerate(self.current.shape):
            for dx, value in enumerate(row):
                if value:
                    x, y = self.current.x + dx, self.current.y + dy
                    if y < 0:
                        self.state = "over"
                        return
                    self.board.cells[y][x] = self.current.kind
        cleared = clear_lines(self.board)
        self.lines += cleared
        self.score += (0, 100, 300, 500, 800)[cleared] * self.level
        self.level = self.lines // 10 + 1
        self._spawn_next()

    def tick(self) -> None:
        if self.state != "playing":
            return
        if not self.move(0, 1):
            self.lock()

    def snapshot(self) -> dict:
        return {
            "board": self.board.cells,
            "current": {"kind": self.current.kind, "x": self.current.x, "y": self.current.y, "shape": self.current.shape},
            "next": self.next_kind,
            "hold": self.hold_kind,
            "score": self.score,
            "level": self.level,
            "lines": self.lines,
            "state": self.state,
        }
