"""Unit tests for dm_research_kit.protein_confidence and CLI."""

import json

import pytest

from dm_research_kit.cli import main
from dm_research_kit.protein_confidence import evaluate_interface_pae, summarize_plddt


def test_summarize_plddt_bands() -> None:
    res = summarize_plddt([95.0, 92.5, 80.0, 60.0, 40.0])
    assert res.residue_count == 5
    assert res.very_high_pct == 40.0
    assert res.confident_pct == 20.0
    assert res.low_pct == 20.0
    assert res.very_low_pct == 20.0
    assert res.quality_tier == "CONFIDENT"
    assert len(res.digest_sha256) == 64


def test_evaluate_interface_pae() -> None:
    pae = [[1.0, 3.5], [3.5, 1.0]]
    out = evaluate_interface_pae(pae, interface_cutoff_a=5.0)
    assert out["mean_pae_angstrom"] == 2.25
    assert out["confident_pair_fraction"] == 1.0


def test_cli_chinchilla_and_plddt(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["chinchilla", "5.88e23"]) == 0
    ch = json.loads(capsys.readouterr().out)
    assert ch["optimal_params"] > 6e10

    assert main(["plddt", "95", "92", "91"]) == 0
    pl = json.loads(capsys.readouterr().out)
    assert pl["quality_tier"] == "VERY_HIGH"
