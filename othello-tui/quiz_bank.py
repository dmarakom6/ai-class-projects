"""Question bank for quiz.py.

Every snippet is taken from src/othello_tui. The blanks are the points the
quiz asks about; the distractors are wrong but plausible completions.
"""

from __future__ import annotations

from dataclasses import dataclass

KIND_LABELS = {
    "fill": "COMPLETE THE CODE",
    "why": "WHY THIS CODE",
    "trace": "TRACE THE CODE",
}

KIND_STYLES = {
    "fill": "cyan",
    "why": "magenta",
    "trace": "yellow",
}


@dataclass(frozen=True)
class Question:
    qid: str
    kind: str
    source: str
    prompt: str
    options: tuple[str, ...]
    correct: int
    explanation: str
    code: str = ""


QUESTIONS: list[Question] = [
    # ------------------------------------------------------------------
    # Complete the code
    # ------------------------------------------------------------------
    Question(
        qid="fill-isvalid-neighbor",
        kind="fill",
        source="board.py",
        prompt=(
            "In `is_valid_move`, what must the first square after the candidate "
            "move contain for this direction to be worth exploring?"
        ),
        code="""
            for dr, dc in DIRECTIONS:
                # the next square must hold an opponent piece
                r, c = row + dr, col + dc
                if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                        and self.game_board[r][c] == ______):
                    continue
        """,
        options=("-letter", "letter", "EMPTY", "BOARD_SIZE"),
        correct=0,
        explanation=(
            "A sandwich must start with at least one opponent piece. `-letter` "
            "is the opponent of `letter`; if the neighbour is empty, ours, or "
            "off the board, this direction cannot capture anything, so the loop "
            "continues with the next direction."
        ),
    ),
    Question(
        qid="fill-isvalid-close",
        kind="fill",
        source="board.py",
        prompt="What closes the run so that the move is legal?",
        code="""
            r += dr
            c += dc
            # skip the rest of the opponent's run
            while (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                   and self.game_board[r][c] == -letter):
                r += dr
                c += dc
            # a piece of ours at the end closes the sandwich
            if (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                    and self.game_board[r][c] == ______):
                is_valid = True
                break
        """,
        options=("letter", "-letter", "EMPTY", "0"),
        correct=0,
        explanation=(
            "After skipping the opponent's pieces, the far end must be one of "
            "our own pieces; that is the other half of the sandwich. An empty "
            "square or the board edge means no capture, so the move stays "
            "invalid."
        ),
    ),
    Question(
        qid="fill-make-flip",
        kind="fill",
        source="board.py",
        prompt="When the run is closed, what does every captured square become?",
        code="""
            while (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                   and self.game_board[r][c] == -letter):
                line.append((r, c))
                r += dr
                c += dc
            if (line and 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                    and self.game_board[r][c] == letter):
                for flip_row, flip_col in line:
                    self.game_board[flip_row][flip_col] = ______
        """,
        options=("letter", "-letter", "EMPTY", "self.last_player"),
        correct=0,
        explanation=(
            "All opponent pieces between the new piece and the closing piece "
            "are flipped to the mover's letter. That is the capture."
        ),
    ),
    Question(
        qid="fill-start-diag",
        kind="fill",
        source="board.py",
        prompt="Which letter occupies the main diagonal of the starting grid?",
        code="""
            middle = BOARD_SIZE // 2
            grid[middle - 1][middle - 1] = grid[middle][middle] = ______
            grid[middle - 1][middle] = grid[middle][middle - 1] = X
        """,
        options=("O", "X", "EMPTY", "BOARD_SIZE"),
        correct=0,
        explanation=(
            "The two O pieces sit on the main diagonal and the two X pieces on "
            "the other diagonal. With `last_player=O` by default, that leaves X "
            "to move first."
        ),
    ),
    Question(
        qid="fill-last-player",
        kind="fill",
        source="board.py",
        prompt=(
            "What default `last_player` makes a fresh board give the first turn "
            "to X?"
        ),
        code="""
            def __init__(self, game_board: Grid | None = None,
                         last_player: int = ______) -> None:
        """,
        options=("O", "X", "EMPTY", "None"),
        correct=0,
        explanation=(
            "`last_player` means 'who moved last'. Saying O moved last implies "
            "X is next, and X always opens the game. A pass is not recorded "
            "here, which is why the game loop handles passes itself."
        ),
    ),
    Question(
        qid="fill-pbounds",
        kind="fill",
        source="player.py",
        prompt="Which initial alpha/beta window starts the search?",
        code="""
            self.visited_nodes = 0
            if self.player_letter == X:
                return self.max_value_ab(board, 0, ______, ______)
            return self.min_value_ab(board, 0, ______, ______)
        """,
        options=(
            "-math.inf, math.inf",
            "math.inf, -math.inf",
            "0, 0",
            "-BOARD_SIZE, BOARD_SIZE",
        ),
        correct=0,
        explanation=(
            "Before any node has been searched there is no bound: MAX starts "
            "with floor -infinity and MIN with ceiling +infinity. A reversed "
            "window would prune immediately."
        ),
    ),
    Question(
        qid="fill-max-cut",
        kind="fill",
        source="player.py",
        prompt="Which bound cuts the rest of MAX's children?",
        code="""
            for child in children:
                move = self.min_value_ab(child, depth + 1, alpha, beta)
                if move.value > max_move.value:
                    max_move = Move(child.last_move.row,
                                    child.last_move.col, move.value)
                if max_move.value >= ______:
                    # MIN would never allow this line
                    return max_move
        """,
        options=("beta", "alpha", "-math.inf", "self.max_depth"),
        correct=0,
        explanation=(
            "`beta` is MIN's ceiling. If MAX already has a move worth at least "
            "beta, MIN would avoid this branch, so the remaining children "
            "cannot change the result."
        ),
    ),
    Question(
        qid="fill-min-cut",
        kind="fill",
        source="player.py",
        prompt="Which bound cuts the rest of MIN's children?",
        code="""
            for child in children:
                move = self.max_value_ab(child, depth + 1, alpha, beta)
                if move.value < min_move.value:
                    min_move = Move(child.last_move.row,
                                    child.last_move.col, move.value)
                if min_move.value <= ______:
                    # MAX would never allow this line
                    return min_move
        """,
        options=("alpha", "beta", "math.inf", "0"),
        correct=0,
        explanation=(
            "`alpha` is MAX's floor. If MIN can force a value at or below "
            "alpha, MAX would avoid this branch, so MIN can stop searching."
        ),
    ),
    Question(
        qid="fill-pass-coords",
        kind="fill",
        source="player.py",
        prompt="Which coordinates must MAX return when it has no move?",
        code="""
            children = board.get_children(X)
            if not children:
                # X must pass: O plays on the same board, no ply is spent
                passed = self.min_value_ab(board, depth, alpha, beta)
                return Move(______, ______, passed.value)
        """,
        options=(
            "-1, -1",
            "0, 0",
            "board.last_move.row, board.last_move.col",
            "passed.row, passed.col",
        ),
        correct=0,
        explanation=(
            "`Move(-1, -1)` is the 'no move' sentinel. The recursive call "
            "returns O's move, not X's; handing those coordinates back as MAX's "
            "move is exactly the pass bug that corrupts the game."
        ),
    ),
    Question(
        qid="fill-leaf-coords",
        kind="fill",
        source="player.py",
        prompt=(
            "A leaf reports the move that led to the position. Which "
            "coordinates go in the Move?"
        ),
        code="""
            if board.is_terminal() or depth == self.max_depth:
                return Move(______, ______, board.evaluate())
        """,
        options=(
            "board.last_move.row, board.last_move.col",
            "-1, -1",
            "depth, depth",
            "0, 0",
        ),
        correct=0,
        explanation=(
            "The leaf has no new move of its own; it returns the move stored on "
            "the board together with the position's score. The parent then "
            "carries its own child coordinates into the result."
        ),
    ),
    Question(
        qid="fill-sort-key",
        kind="fill",
        source="board.py",
        prompt="Which key puts the most valuable squares first?",
        code="""
            # best-looking squares first, so alpha-beta prunes more
            children.sort(key=lambda child:
                          ______[child.last_move.row][child.last_move.col])
        """,
        options=("-WEIGHTS", "WEIGHTS", "self.game_board", "DIRECTIONS"),
        correct=0,
        explanation=(
            "The table gives the square's value to whoever occupies it, so both "
            "players want high-weight squares early. The minus sign sorts from "
            "high to low; the sign is the same for X and O because the square "
            "is valuable to either side."
        ),
    ),
    Question(
        qid="fill-terminal-sum",
        kind="fill",
        source="board.py",
        prompt="How does `evaluate` score a finished board exactly?",
        code="""
            if self.is_terminal():
                for row in self.game_board:
                    score += ______
                return score
        """,
        options=("sum(row)", "max(row)", "row.count(X)", "self.evaluate()"),
        correct=0,
        explanation=(
            "Cells are +1 for X and -1 for O, so the plain sum of a row is X "
            "pieces minus O pieces on that row. Summing all rows gives the "
            "exact final difference."
        ),
    ),
    Question(
        qid="fill-pass-turn",
        kind="fill",
        source="main.py",
        prompt=(
            "What must the game loop do when the current player has no move?"
        ),
        code="""
            if not any(board.is_valid_move(row, col, current)
                       for row in range(BOARD_SIZE)
                       for col in range(BOARD_SIZE)):
                print(f"{SYMBOLS[current]} has no valid move and must pass.")
                ______
                continue
        """,
        options=("current = -current", "board.last_player = current", "current = X", "break"),
        correct=0,
        explanation=(
            "A pass makes no board move, so `board.last_player` does not "
            "advance. The loop must flip the turn itself; otherwise the same "
            "player is asked to move again."
        ),
    ),
    Question(
        qid="fill-alpha-update",
        kind="fill",
        source="player.py",
        prompt="How does MAX update its floor after a child?",
        code="""
            if max_move.value >= beta:
                return max_move
            alpha = ______(alpha, max_move.value)
        """,
        options=("max", "min", "sum", "abs"),
        correct=0,
        explanation=(
            "`alpha` is the best value MAX can already guarantee, so it can "
            "only rise: `max(alpha, max_move.value)`."
        ),
    ),
    Question(
        qid="fill-beta-update",
        kind="fill",
        source="player.py",
        prompt="How does MIN update its ceiling after a child?",
        code="""
            if min_move.value <= alpha:
                return min_move
            beta = ______(beta, min_move.value)
        """,
        options=("min", "max", "sum", "abs"),
        correct=0,
        explanation=(
            "`beta` is the best value MIN can already guarantee for itself "
            "(the lowest score MAX can be held to), so it can only fall: "
            "`min(beta, min_move.value)`."
        ),
    ),
    # ------------------------------------------------------------------
    # Explain the code
    # ------------------------------------------------------------------
    Question(
        qid="why-line",
        kind="why",
        source="board.py",
        prompt="Why is `if line` needed in `make_move`?",
        code="""
            while (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                   and self.game_board[r][c] == -letter):
                line.append((r, c))
                r += dr
                c += dc
            if (line and 0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                    and self.game_board[r][c] == letter):
                for flip_row, flip_col in line:
                    self.game_board[flip_row][flip_col] = letter
        """,
        options=(
            "At least one opponent piece must be captured; an empty run is not a legal move.",
            "It guarantees the run reaches the edge of the board.",
            "It stops the new piece from overwriting one of our own pieces.",
            "It checks that `DIRECTIONS` is not empty.",
        ),
        correct=0,
        explanation=(
            "A legal Othello move must outflank and flip something. If the loop "
            "collected nothing, then there are no captured pieces and the "
            "condition fails, even if one of our pieces happens to sit further "
            "away."
        ),
    ),
    Question(
        qid="why-continue",
        kind="why",
        source="board.py",
        prompt=(
            "Why does `is_valid_move` use `continue` instead of returning "
            "`False` here?"
        ),
        code="""
            for dr, dc in DIRECTIONS:
                r, c = row + dr, col + dc
                if not (0 <= r < BOARD_SIZE and 0 <= c < BOARD_SIZE
                        and self.game_board[r][c] == -letter):
                    continue
                ...
        """,
        options=(
            "This only rules out one direction; the other seven may still form a sandwich.",
            "It skips the opponent's whole run in one step.",
            "An occupied neighbour makes the whole square invalid.",
            "It returns `False` after the loop.",
        ),
        correct=0,
        explanation=(
            "The test is inside the loop over the eight directions. One failed "
            "direction is only one failed direction; the square is legal if any "
            "direction outflanks."
        ),
    ),
    Question(
        qid="why-depth-pass",
        kind="why",
        source="player.py",
        prompt="Why is `depth` not incremented when X passes?",
        code="""
            children = board.get_children(X)
            if not children:
                passed = self.min_value_ab(board, depth, alpha, beta)
                return Move(-1, -1, passed.value)
        """,
        options=(
            "A pass spends no ply: the same board is now searched for the opponent.",
            "Only MAX is allowed to increase the depth.",
            "The depth counts players, not moves.",
            "It keeps the search from visiting more nodes.",
        ),
        correct=0,
        explanation=(
            "Depth counts plies, and a ply is a real move. Since the board is "
            "unchanged, the opponent searches the same position at the same "
            "depth; the turn alternation already happened by calling the other "
            "value function."
        ),
    ),
    Question(
        qid="why-pass-coords",
        kind="why",
        source="player.py",
        prompt=(
            "Why return `(-1, -1)` rather than the coordinates inside `passed`?"
        ),
        code="""
            passed = self.min_value_ab(board, depth, alpha, beta)
            return Move(-1, -1, passed.value)
        """,
        options=(
            "`(-1, -1)` means 'no move'; the recursive coordinates are the opponent's move, and playing them for X would corrupt the game.",
            "`Move` clamps every negative value to -1.",
            "The recursive call always returns `(-1, -1)` too.",
            "`(-1, -1)` is the highest-weight corner.",
        ),
        correct=0,
        explanation=(
            "The value is valid for the position, but the move belongs to the "
            "other player. The sentinel tells the caller to pass instead of "
            "playing a move that was never X's."
        ),
    ),
    Question(
        qid="why-sort",
        kind="why",
        source="board.py",
        prompt="What does this move ordering buy the alpha-beta search?",
        code="""
            children.sort(key=lambda child:
                          -WEIGHTS[child.last_move.row][child.last_move.col])
        """,
        options=(
            "Likely-strong moves are searched first, so more branches are cut and fewer boards are visited.",
            "`evaluate()` returns more accurate scores.",
            "The first child is guaranteed to be the game-theoretic best move.",
            "Boards no longer need to be copied.",
        ),
        correct=0,
        explanation=(
            "Alpha-beta prunes most when the best move is examined early. "
            "Ordering by the piece-square table is a cheap heuristic that makes "
            "the same depth much cheaper; the notes record roughly 4x fewer "
            "nodes at depth 6."
        ),
    ),
    Question(
        qid="why-strict-gt",
        kind="why",
        source="player.py",
        prompt="Why strict `>` instead of `>=`?",
        code="""
            if move.value > max_move.value:
                max_move = Move(child.last_move.row,
                                child.last_move.col, move.value)
        """,
        options=(
            "Strict `>` keeps the first of equal-valued moves, preserving the sorted order.",
            "`>=` is unsafe because values are floats.",
            "`>=` would let MIN choose among ties.",
            "`>=` would stop alpha from being updated.",
        ),
        correct=0,
        explanation=(
            "Ties are common, especially with a coarse evaluation. Keeping the "
            "first keeps the move that the ordering put in front; replacing on "
            "every tie would throw that ordering away."
        ),
    ),
    Question(
        qid="why-copy",
        kind="why",
        source="board.py",
        prompt=(
            "Why must `get_children` call `make_move` on `self.copy()` and not "
            "on `self`?"
        ),
        code="""
            child = self.copy()
            child.make_move(row, col, letter)
            children.append(child)
        """,
        options=(
            "Playing on `self` would mutate the parent while the search still reads it, corrupting the tree.",
            "`make_move` is only implemented for copies.",
            "Each child needs a different piece-square table.",
            "Copying resets `visited_nodes`.",
        ),
        correct=0,
        explanation=(
            "A search node must stay fixed while its children are explored. "
            "Mutating the parent would change the position behind the search's "
            "back and make sibling evaluations meaningless."
        ),
    ),
    Question(
        qid="why-main-turn",
        kind="why",
        source="main.py",
        prompt="Why does `main` flip `current` itself after a pass?",
        code="""
            print(f"{SYMBOLS[current]} has no valid move and must pass.")
            current = -current
            continue
        """,
        options=(
            "The board only advances `last_player` on real moves; after a pass it would still name the same player.",
            "`make_move` always resets the turn to X.",
            "`Board` does not store `last_player` at all.",
            "It stops the human from choosing a move.",
        ),
        correct=0,
        explanation=(
            "`last_player` is updated inside `make_move`. A pass never calls "
            "`make_move`, so deriving the turn from the board goes stale. The "
            "loop owns the turn and flips it explicitly."
        ),
    ),
    Question(
        qid="why-raise",
        kind="why",
        source="board.py",
        prompt="What does this guard prevent?",
        code="""
            if not self.is_valid_move(row, col, letter):
                raise ValueError(
                    f"({row}, {col}) is not a legal move for {SYMBOLS[letter]}."
                )
        """,
        options=(
            "An illegal move being applied silently, e.g. overwriting a piece and corrupting the rest of the search.",
            "The search from visiting too many boards.",
            "The human from passing when no move exists.",
            "Pieces from being flipped in the wrong direction.",
        ),
        correct=0,
        explanation=(
            "Without it, `make_move` would happily place a piece on an occupied "
            "square or make a move that flips nothing. One such move poisons "
            "every later evaluation in that game."
        ),
    ),
    Question(
        qid="why-terminal-sum",
        kind="why",
        source="board.py",
        prompt=(
            "Why is a finished game scored with a plain sum instead of the "
            "weight table?"
        ),
        code="""
            if self.is_terminal():
                for row in self.game_board:
                    score += sum(row)
                return score
        """,
        options=(
            "Cells are +1 for X and -1 for O, so the sum is exactly the final piece difference.",
            "The weight table is only defined for the middle game.",
            "`sum(row)` counts empty squares as one point.",
            "The sum counts pieces but ignores their colour.",
        ),
        correct=0,
        explanation=(
            "When no moves remain, the actual result matters more than "
            "positional advice. With X=+1, O=-1, and EMPTY=0, the sum is X minus "
            "O: the exact margin."
        ),
    ),
    Question(
        qid="why-last-player",
        kind="why",
        source="board.py",
        prompt="Why does a fresh board record O as the player who moved last?",
        code="""
            def __init__(self, game_board: Grid | None = None,
                         last_player: int = O) -> None:
        """,
        options=(
            "So the board reports X as the side to move, and X always opens the game.",
            "Because O has more pieces in the starting position.",
            "Because the constructor performs a pass for O.",
            "Because `EMPTY` cannot be a last player.",
        ),
        correct=0,
        explanation=(
            "The field is a turn marker: last player O implies next player X. "
            "It also matches the starting placement, where O's pieces occupy "
            "the main diagonal."
        ),
    ),
    Question(
        qid="why-weights",
        kind="why",
        source="board.py",
        prompt=(
            "Why are corners worth 100 while the squares diagonally next to "
            "them are -50?"
        ),
        code="""
            WEIGHTS: Grid = [
                [100, -20, 10, 5, 5, 10, -20, 100],
                [-20, -50, -2, -2, -2, -2, -50, -20],
                ...
            ]
        """,
        options=(
            "Corners can never be flipped; the adjacent squares are traps that can hand the corner to the opponent.",
            "Corner squares hold two pieces each.",
            "The negative values keep the total score negative for X.",
            "The search visits corners last.",
        ),
        correct=0,
        explanation=(
            "A corner piece is permanent, so it is extremely valuable. The "
            "diagonal neighbours are dangerous because playing there often "
            "gives the opponent access to the corner, hence the large penalty."
        ),
    ),
    # ------------------------------------------------------------------
    # Trace the code
    # ------------------------------------------------------------------
    Question(
        qid="trace-move-default",
        kind="trace",
        source="move.py",
        prompt="What does this print?",
        code="""
            from move import Move

            m = Move()
            print(m)
        """,
        options=(
            "Move(row=-1, col=-1, value=0)",
            "Move(row=0, col=0, value=0)",
            "Move(row=-1, col=-1, value=-inf)",
            "Move(row=None, col=None, value=0)",
        ),
        correct=0,
        explanation=(
            "`Move` is a dataclass with defaults `row=-1`, `col=-1`, `value=0`. "
            "The sentinel coordinates mean 'no move'."
        ),
    ),
    Question(
        qid="trace-start-eval",
        kind="trace",
        source="board.py",
        prompt="What does this print for the starting position?",
        code="""
            board = Board()
            print(board.evaluate())
        """,
        options=("0", "2", "-2", "100"),
        correct=0,
        explanation=(
            "The game is not terminal, so the weight table is used. The four "
            "central squares all have weight 1: X owns two (+2) and O owns two "
            "(-2), so the total is 0."
        ),
    ),
    Question(
        qid="trace-legal-first",
        kind="trace",
        source="board.py",
        prompt="Which square is a legal first move for X?",
        code="""
            board = Board()
            for cell in [(2, 2), (2, 3), (3, 3), (0, 0)]:
                print(cell, board.is_valid_move(*cell, X))
        """,
        options=("(2, 3)", "(2, 2)", "(3, 3)", "(0, 0)"),
        correct=0,
        explanation=(
            "At (2,3), the square below is O at (3,3) and the square after it "
            "is X at (4,3), so placing X at (2,3) outflanks one O. (2,2) leads "
            "to two O pieces but no closing X; (3,3) is occupied; (0,0) has no "
            "adjacent O."
        ),
    ),
    Question(
        qid="trace-counts",
        kind="trace",
        source="board.py",
        prompt="What does this print?",
        code="""
            board = Board()
            board.make_move(2, 3, X)
            x = sum(row.count(X) for row in board.game_board)
            o = sum(row.count(O) for row in board.game_board)
            print(x, o)
        """,
        options=("4 1", "3 2", "4 0", "2 3"),
        correct=0,
        explanation=(
            "X starts with 2 pieces, adds the new piece at (2,3), and flips the "
            "O at (3,3): 4 X. O is left with only the piece at (4,4)."
        ),
    ),
    Question(
        qid="trace-symbols",
        kind="trace",
        source="board.py",
        prompt="What does this print?",
        code="""
            print(SYMBOLS[-X])
            print(-O)
        """,
        options=("O then 1", "X then 1", "O then -1", "- then 0"),
        correct=0,
        explanation=(
            "`X=1` and `O=-1`, so `-X=O` and `SYMBOLS[O]=='O'`. Likewise "
            "`-O=X=1`."
        ),
    ),
    Question(
        qid="trace-terminal-eval",
        kind="trace",
        source="board.py",
        prompt=(
            "Suppose the board is terminal, with 33 X pieces and 31 O pieces. "
            "What does `evaluate()` return?"
        ),
        code="""
            # The board is terminal: no legal move remains for either side.
            print(board.evaluate())
        """,
        options=("2", "33", "64", "-2"),
        correct=0,
        explanation=(
            "On a terminal board `evaluate` sums the cells: "
            "33 x (+1) + 31 x (-1) = 2."
        ),
    ),
    Question(
        qid="trace-last-move",
        kind="trace",
        source="board.py",
        prompt="What does this print?",
        code="""
            board = Board()
            print(board.last_move)
            print(board.last_player)
        """,
        options=(
            "Move(row=-1, col=-1, value=0) then -1",
            "Move(row=0, col=0, value=0) then 0",
            "Move(row=-1, col=-1, value=0) then 1",
            "Move(row=7, col=7, value=0) then 1",
        ),
        correct=0,
        explanation=(
            "A new board has no move yet (`Move()` defaults) and records O=-1 "
            "as last player, which makes X the side to move."
        ),
    ),
    Question(
        qid="trace-terminal-start",
        kind="trace",
        source="board.py",
        prompt="What does this print for a fresh board?",
        code="""
            print(Board().is_terminal())
        """,
        options=("False", "True", "Raises ValueError", "None"),
        correct=0,
        explanation=(
            "`is_terminal` returns True only when no empty square has a legal "
            "move for either side. The opening position has legal moves, so it "
            "prints False."
        ),
    ),
]
