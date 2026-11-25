from tetris.game import Board, Game, Piece, SHAPES, clear_lines, collides, fall_interval, rotate


def test_board_has_standard_dimensions():
    board = Board()
    assert len(board.cells) == 20
    assert all(len(row) == 10 for row in board.cells)


def test_piece_spawn_and_collision_boundaries():
    piece = Piece("O", 4, 0, [[1, 1], [1, 1]])
    assert not collides(Board(), piece)
    assert collides(Board(), Piece("O", -1, 0, piece.shape))
    assert collides(Board(), Piece("O", 9, 0, piece.shape))


def test_rotate_clockwise_and_counterclockwise():
    shape = [[1, 0], [1, 1]]
    assert rotate(shape) == [[1, 1], [1, 0]]
    assert rotate(shape, clockwise=False) == [[0, 1], [1, 1]]


def test_clear_lines_compacts_board_and_scores_count():
    board = Board()
    board.cells[18] = ["X"] * 10
    board.cells[19] = ["X"] * 10
    board.cells[17][0] = "Y"
    cleared = clear_lines(board)
    assert cleared == 2
    assert board.cells[0] == [None] * 10
    assert board.cells[19][0] == "Y"


def test_locking_piece_clears_line_and_updates_score_and_level():
    game = Game(seed=1)
    game.board.cells[19] = ["X"] * 10
    game.board.cells[19][3:7] = [None] * 4
    game.current = Piece("I", 3, 19, [[1, 1, 1, 1]])
    game.lock()
    assert game.lines == 1
    assert game.score == 100
    assert game.level == 1
    assert game.board.cells[19] == [None] * 10


def test_seeded_seven_bag_contains_each_tetromino_once():
    game = Game(seed=12)
    seen = [game.current.kind, game.next_kind]
    seen.extend(game._draw_kind() for _ in range(5))
    assert set(seen) == set(SHAPES)
    assert len(seen) == 7


def test_hold_can_be_used_only_once_per_piece():
    game = Game(seed=8)
    first = game.current.kind
    assert game.hold()
    assert game.hold_kind == first
    active = game.current.kind
    assert not game.hold()
    assert game.current.kind == active


def test_hard_drop_locks_piece_and_adds_drop_points():
    game = Game(seed=3)
    assert game.hard_drop() >= 0
    assert game.score >= 0
    assert game.current.y == 0
    assert game.state == "playing"
    assert any(cell is not None for row in game.board.cells for cell in row)


def test_difficulty_controls_initial_speed_and_levels_accelerate():
    assert fall_interval(1, "쉬움") == 1100
    assert fall_interval(1, "보통") == 850
    assert fall_interval(1, "어려움") == 600
    assert fall_interval(2, "보통") < fall_interval(1, "보통")
    assert fall_interval(99, "어려움") == 45
