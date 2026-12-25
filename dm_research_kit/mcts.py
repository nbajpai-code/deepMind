"""AlphaZero/MuZero PUCT tree search, Elo rating, and Chinchilla scaling law calculators."""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass
from typing import Dict, List


@dataclass(frozen=True)
class PuctAction:
    """Candidate action statistics at a Monte Carlo Tree Search (MCTS) node."""

    action: str
    prior: float
    visits: int
    value_sum: float

    @property
    def q_value(self) -> float:
        return self.value_sum / self.visits if self.visits > 0 else 0.0

    def puct_score(self, parent_visits: int, c_puct: float = 1.5) -> float:
        exploration = c_puct * self.prior * math.sqrt(max(parent_visits, 1)) / (1 + self.visits)
        return self.q_value + exploration


@dataclass(frozen=True)
class ChinchillaPlan:
    """Compute-optimal LLM parameter & token allocation under Chinchilla (Hoffmann et al., 2022)."""

    compute_flops: float
    optimal_params: float
    optimal_tokens: float
    tokens_per_param: float
    estimated_loss: float

    def to_dict(self) -> Dict[str, float]:
        return asdict(self)


def select_puct_action(actions: List[PuctAction], c_puct: float = 1.5) -> PuctAction:
    """Select the action maximizing AlphaZero's PUCT formula Q(s,a) + U(s,a)."""
    if not actions:
        raise ValueError("actions list cannot be empty.")
    if c_puct <= 0:
        raise ValueError("c_puct must be positive.")
    parent_visits = sum(max(a.visits, 0) for a in actions)
    return max(actions, key=lambda a: (a.puct_score(parent_visits, c_puct=c_puct), a.prior))


def elo_expected_score(rating_a: float, rating_b: float) -> float:
    """Standard logistic expected win probability for player A vs player B."""
    return 1.0 / (1.0 + 10.0 ** ((rating_b - rating_a) / 400.0))


def chinchilla_optimal_plan(
    compute_flops: float,
    tokens_per_param: float = 20.0,
) -> ChinchillaPlan:
    """Estimate compute-optimal model size N* and training tokens D* for budget C = 6*N*D.

    Uses the Hoffmann et al. (DeepMind, 2022) rule-of-thumb D = 20 * N and
    parametric loss L(N, D) = 1.69 + 406.4 / N^0.34 + 410.7 / D^0.28.
    """
    if compute_flops <= 0:
        raise ValueError("compute_flops must be positive.")
    if tokens_per_param <= 0:
        raise ValueError("tokens_per_param must be positive.")

    optimal_n = math.sqrt(compute_flops / (6.0 * tokens_per_param))
    optimal_d = tokens_per_param * optimal_n
    loss = 1.69 + 406.4 / (optimal_n ** 0.34) + 410.7 / (optimal_d ** 0.28)
    return ChinchillaPlan(
        compute_flops=compute_flops,
        optimal_params=round(optimal_n, 2),
        optimal_tokens=round(optimal_d, 2),
        tokens_per_param=tokens_per_param,
        estimated_loss=round(loss, 4),
    )
