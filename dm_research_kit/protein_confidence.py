"""AlphaFold pLDDT confidence band classifier and Predicted Aligned Error (PAE) analyzer."""

from __future__ import annotations

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Dict, List, Sequence


@dataclass(frozen=True)
class ConfidenceSummary:
    """AlphaFold2/3 per-residue pLDDT structural confidence breakdown."""

    residue_count: int
    mean_plddt: float
    very_high_pct: float  # >= 90
    confident_pct: float  # 70..90
    low_pct: float        # 50..70
    very_low_pct: float   # < 50 (likely disordered)
    quality_tier: str
    digest_sha256: str

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def summarize_plddt(scores: Sequence[float]) -> ConfidenceSummary:
    """Classify per-residue pLDDT scores (0..100) into AlphaFold confidence bands."""
    if not scores:
        raise ValueError("scores sequence cannot be empty.")
    cleaned = [float(s) for s in scores]
    if any(s < 0.0 or s > 100.0 for s in cleaned):
        raise ValueError("All pLDDT scores must lie in [0.0, 100.0].")

    n = len(cleaned)
    vh = sum(1 for s in cleaned if s >= 90.0)
    conf = sum(1 for s in cleaned if 70.0 <= s < 90.0)
    low = sum(1 for s in cleaned if 50.0 <= s < 70.0)
    vlow = n - vh - conf - low
    mean_val = round(sum(cleaned) / n, 2)

    if mean_val >= 90.0:
        tier = "VERY_HIGH"
    elif mean_val >= 70.0:
        tier = "CONFIDENT"
    elif mean_val >= 50.0:
        tier = "LOW"
    else:
        tier = "DISORDERED_OR_UNRESOLVED"

    sig = json.dumps({"n": n, "mean": mean_val, "vh": vh, "vlow": vlow}, sort_keys=True)
    digest = hashlib.sha256(sig.encode("utf-8")).hexdigest()

    return ConfidenceSummary(
        residue_count=n,
        mean_plddt=mean_val,
        very_high_pct=round(100.0 * vh / n, 2),
        confident_pct=round(100.0 * conf / n, 2),
        low_pct=round(100.0 * low / n, 2),
        very_low_pct=round(100.0 * vlow / n, 2),
        quality_tier=tier,
        digest_sha256=digest,
    )


def evaluate_interface_pae(pae_matrix: Sequence[Sequence[float]], interface_cutoff_a: float = 5.0) -> Dict[str, float]:
    """Compute mean PAE (Angstroms) and fraction of residue pairs below interface_cutoff_a."""
    if not pae_matrix or not pae_matrix[0]:
        raise ValueError("pae_matrix must be a non-empty 2D sequence.")
    n = len(pae_matrix)
    vals: List[float] = []
    for row in pae_matrix:
        if len(row) != n:
            raise ValueError("pae_matrix must be square.")
        for v in row:
            if v < 0:
                raise ValueError("PAE distances must be non-negative.")
            vals.append(float(v))

    mean_pae = sum(vals) / len(vals)
    confident_pairs = sum(1 for v in vals if v <= interface_cutoff_a)
    return {
        "matrix_size": float(n),
        "mean_pae_angstrom": round(mean_pae, 3),
        "confident_pair_fraction": round(confident_pairs / len(vals), 4),
    }
