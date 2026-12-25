"""Zero-dependency CLI for dm-research-kit."""

from __future__ import annotations

import argparse
import json
from typing import List, Optional

from dm_research_kit.__version__ import __version__
from dm_research_kit.mcts import chinchilla_optimal_plan, elo_expected_score
from dm_research_kit.protein_confidence import summarize_plddt


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dmkit-cli", description="DeepMind Research Quantitative CLI")
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    ch = sub.add_parser("chinchilla", help="Compute Chinchilla compute-optimal N* and D*")
    ch.add_argument("flops", type=float, help="Training compute budget in FLOPs (e.g. 5.88e23)")
    ch.add_argument("--ratio", type=float, default=20.0, help="Tokens per parameter ratio")

    elo = sub.add_parser("elo", help="Compute expected Elo win probability")
    elo.add_argument("rating_a", type=float)
    elo.add_argument("rating_b", type=float)

    pl = sub.add_parser("plddt", help="Summarize AlphaFold pLDDT confidence scores")
    pl.add_argument("scores", nargs="+", type=float, help="Space-separated pLDDT scores (0..100)")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "chinchilla":
        print(json.dumps(chinchilla_optimal_plan(args.flops, tokens_per_param=args.ratio).to_dict(), indent=2))
    elif args.command == "elo":
        p = elo_expected_score(args.rating_a, args.rating_b)
        print(json.dumps({"rating_a": args.rating_a, "rating_b": args.rating_b, "expected_score_a": round(p, 4)}, indent=2))
    elif args.command == "plddt":
        print(json.dumps(summarize_plddt(args.scores).to_dict(), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
