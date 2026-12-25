# Changelog

All notable changes to **deepMind** (`dm-research-kit`) are documented in this file.
This project follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-12-25

### Added
- **MCTS PUCT & Chinchilla Scaling Calculator (`dm_research_kit/mcts.py`, #1):** AlphaZero/MuZero PUCT action selection, logistic Elo win probability, and Hoffmann et al. compute-optimal `N*`/`D*` LLM scaling planner.
- **AlphaFold Confidence Analyzer & CLI (`dm_research_kit/protein_confidence.py`, `dm_research_kit/cli.py`, #2):** Per-residue pLDDT confidence band classifier, Predicted Aligned Error (PAE) interface evaluator, SHA-256 summary digest, and `dmkit-cli`.
- **CI, SAST & Automated Packaging (`.github/workflows/ci.yml`, `.github/workflows/release.yml`):** Ruff lint, Bandit SAST, pytest suite, and automated wheel/sdist/`SHA256SUMS.txt` GitHub Releases.
