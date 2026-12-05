import chess
import chess.engine

from chessmirror.analysis.winprob import MATE_CP

DEPTH = 12  # how far Stockfish looks ahead; fixed so every position gets equal effort


def white_cp(
    engine: chess.engine.SimpleEngine, board: chess.Board, depth: int = DEPTH
) -> int:
    """Ask a running Stockfish to evaluate one position. Centipawns from White's view."""
    info = engine.analyse(board, chess.engine.Limit(depth=depth))
    return info["score"].white().score(mate_score=MATE_CP)  # mate in N → about ±MATE_CP
