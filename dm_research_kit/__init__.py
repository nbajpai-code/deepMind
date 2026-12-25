"""DeepMind Research Quantitative Toolkit (MCTS, Chinchilla Scaling, AlphaFold Confidence)."""

from dm_research_kit.__version__ import __version__
from dm_research_kit.mcts import (
    ChinchillaPlan,
    PuctAction,
    chinchilla_optimal_plan,
    elo_expected_score,
    select_puct_action,
)

__all__ = [
    "__version__",
    "ChinchillaPlan",
    "PuctAction",
    "chinchilla_optimal_plan",
    "elo_expected_score",
    "select_puct_action",
]
