import math

K = 0.00368208  # Lichess's constant, fitted on real games
MATE_CP = 10_000  # "mate in N" is treated as a huge centipawn score

# win% drop thresholds: starting guesses, calibrated against Chess.com in S1.2
INACCURACY = 5.0
MISTAKE = 10.0
BLUNDER = 15.0


def cp_to_win(cp: int) -> float:
    """Centipawns from one side's point of view → that side's win% (0 to 100)."""
    return 50 + 50 * (2 / (1 + math.exp(-K * cp)) - 1)


def mover_win(white_cp: int, mover_is_white: bool) -> float:
    """Stockfish scores from White's point of view; convert to the mover's win%."""
    cp = white_cp if mover_is_white else -white_cp  # centipawns mirror around 0
    return cp_to_win(cp)


def win_drop(win_before: float, win_after: float) -> float:
    """How much win% a move threw away. Never negative: improving isn't a drop."""
    return max(0.0, win_before - win_after)


def label(drop: float) -> str | None:
    """Turn a win% drop into a label, checking the worst case first."""
    if drop >= BLUNDER:
        return "blunder"
    if drop >= MISTAKE:
        return "mistake"
    if drop >= INACCURACY:
        return "inaccuracy"
    return None
