import math

import pytest

from mnq_atr_sizer import main, size_position


def test_basic_floor():
    # 100 / (12 * 2) = 4.16 -> 4 contracts, risk $96
    r = size_position(risk_dollars=100, stop_points=12, atr_points=10)
    assert r.contracts == 4
    assert r.total_risk == pytest.approx(96.0)
    assert not r.skip


def test_exact_division():
    # 200 / (10 * 2) = 10 exactly
    r = size_position(200, 10, 10)
    assert r.contracts == 10


def test_skip_when_stop_too_wide():
    # stop 16 / ATR 10 = 1.6x > 1.5x
    r = size_position(500, 16, 10)
    assert r.skip
    assert r.contracts == 0
    assert "1.60x ATR" in r.reason


def test_boundary_exactly_1_5x_is_allowed():
    r = size_position(500, 15, 10)
    assert not r.skip
    assert r.contracts == 16  # 500 / 30 = 16.67


def test_custom_limit():
    r = size_position(500, 16, 10, max_stop_atr=2.0)
    assert not r.skip


def test_skip_when_budget_below_one_contract():
    r = size_position(10, 8, 10)
    assert r.skip
    assert r.contracts == 0
    assert "smaller than one contract" in r.reason


@pytest.mark.parametrize("risk,stop,atr", [(0, 5, 5), (100, -1, 5), (100, 5, 0), (math.nan, 5, 5)])
def test_invalid_inputs_raise(risk, stop, atr):
    with pytest.raises(ValueError):
        size_position(risk, stop, atr)


def test_cli_take(capsys):
    assert main(["--risk", "100", "--stop", "12", "--atr", "10"]) == 0
    out = capsys.readouterr().out
    assert "Contracts:          4" in out
    assert "TAKE" in out


def test_cli_bad_input_exit_code(capsys):
    assert main(["--risk", "100", "--stop", "0", "--atr", "10"]) == 2
    assert "must be a positive number" in capsys.readouterr().err
