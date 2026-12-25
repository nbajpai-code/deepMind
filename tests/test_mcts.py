"""Unit tests for dm_research_kit.mcts."""

import pytest

from dm_research_kit.mcts import (
    PuctAction,
    chinchilla_optimal_plan,
    elo_expected_score,
    select_puct_action,
)


def test_select_puct_action_balances_exploration_and_value() -> None:
    actions = [
        PuctAction("a1", prior=0.2, visits=50, value_sum=20.0),
        PuctAction("a2", prior=0.7, visits=1, value_sum=0.6),
    ]
    chosen = select_puct_action(actions, c_puct=1.5)
    assert chosen.action == "a2"


def test_chinchilla_optimal_plan_70b_regime() -> None:
    # ~5.8e23 FLOPs corresponds to Chinchilla ~70B params / ~1.4T tokens
    plan = chinchilla_optimal_plan(5.88e23, tokens_per_param=20.0)
    assert 6.5e10 <= plan.optimal_params <= 7.5e10
    assert abs(plan.optimal_tokens / plan.optimal_params - 20.0) < 1e-6
    assert 1.7 <= plan.estimated_loss <= 2.3


def test_elo_expected_score_symmetry() -> None:
    assert abs(elo_expected_score(2000, 2000) - 0.5) < 1e-9
    p_a = elo_expected_score(2400, 2000)
    p_b = elo_expected_score(2000, 2400)
    assert abs((p_a + p_b) - 1.0) < 1e-9
    assert p_a > 0.9


def test_invalid_inputs_raise() -> None:
    with pytest.raises(ValueError):
        select_puct_action([])
    with pytest.raises(ValueError):
        chinchilla_optimal_plan(-1.0)
