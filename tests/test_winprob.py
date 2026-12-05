import pytest

from chessmirror.analysis.winprob import BLUNDER, cp_to_win, label, mover_win, win_drop


def test_equal_position_is_fifty_percent():
    assert cp_to_win(0) == 50


def test_mirror_symmetry():
    # being +200 for you is the mirror image of being -200
    assert cp_to_win(200) + cp_to_win(-200) == pytest.approx(100)


def test_same_loss_matters_more_when_equal():
    lost_when_crushing = cp_to_win(1000) - cp_to_win(700)  # +10 → +7: about 4.6
    lost_when_equal = cp_to_win(0) - cp_to_win(-300)  # 0.0 → -3: about 25
    assert lost_when_equal > lost_when_crushing


def test_black_sees_the_mirror():
    assert mover_win(300, mover_is_white=False) == pytest.approx(cp_to_win(-300))


def test_improving_is_not_a_drop():
    assert win_drop(40.0, 55.0) == 0.0


def test_labels():
    assert label(BLUNDER + 1) == "blunder"
    assert label(12.0) == "mistake"
    assert label(7.0) == "inaccuracy"
    assert label(3.0) is None
