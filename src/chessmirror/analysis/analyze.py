import io
from collections.abc import Callable
from dataclasses import dataclass

import chess
import chess.pgn

from chessmirror.analysis.winprob import MATE_CP, label, mover_win, win_drop

Evaluate = Callable[
    [chess.Board], int
]  # "a function: board in → centipawns (White's view) out"


@dataclass
class MoveResult:
    ply: int
    color: str  # "white" or "black"
    san: str  # the move as written, like "Nf3"
    win_before: float
    win_after: float
    drop: float
    label: str | None


def score_position(board: chess.Board, evaluate: Evaluate) -> int:
    """White-view score. Game-over positions are scored by us; only live ones go to the engine."""
    if board.is_checkmate():
        # the side to move has been mated
        return -MATE_CP if board.turn == chess.WHITE else MATE_CP
    if board.is_game_over():  # stalemate, insufficient material...
        return 0
    return evaluate(board)


def analyze_game(pgn: str, evaluate: Evaluate) -> list[MoveResult]:
    """Replay one game; evaluate each position once; judge every move from the mover's side."""
    game = chess.pgn.read_game(
        io.StringIO(pgn)
    )  # StringIO: makes a string readable like a file
    board = game.board()
    score = score_position(board, evaluate)  # the starting position
    results: list[MoveResult] = []

    for ply, move in enumerate(game.mainline_moves(), start=1):
        mover_is_white = board.turn == chess.WHITE
        san = board.san(move)  # written from the CURRENT position, so before the push
        board.push(move)
        new_score = score_position(board, evaluate)

        before = mover_win(score, mover_is_white)
        after = mover_win(new_score, mover_is_white)
        drop = win_drop(before, after)
        results.append(
            MoveResult(
                ply=ply,
                color="white" if mover_is_white else "black",
                san=san,
                win_before=before,
                win_after=after,
                drop=drop,
                label=label(drop),
            )
        )
        score = new_score  # this position's score is the next move's "before"

    return results
