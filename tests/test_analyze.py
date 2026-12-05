from chessmirror.analysis.analyze import analyze_game

FOOLS_MATE = "1. f3 e5 2. g4 Qh4# 0-1"
# fake Stockfish scores, White's view, one per position the engine is asked about:
#   start   after f3   after e5   after g4
SCORES = [30, -50, -40, -900]


def run(scores):
    remaining = list(scores)  # a fresh copy each time
    results = analyze_game(FOOLS_MATE, lambda board: remaining.pop(0))
    return results, remaining


def test_one_result_per_move():
    results, _ = run(SCORES)
    assert len(results) == 4


def test_plies_and_colors():
    results, _ = run(SCORES)
    assert [r.color for r in results] == ["white", "black", "white", "black"]
    assert results[1].ply == 2  # second item = Black's first move


def test_moves_are_written_as_san():
    results, _ = run(SCORES)
    assert results[3].san == "Qh4#"


def test_labels_from_fake_scores():
    results, _ = run(SCORES)
    # f3: about 7.4 lost → inaccuracy; g4: about 43 lost → blunder
    assert [r.label for r in results] == ["inaccuracy", None, "blunder", None]


def test_checkmate_position_never_reaches_the_engine():
    _, remaining = run(SCORES)
    assert remaining == []  # all 4 scores used, and no 5th request (it would crash pop)
