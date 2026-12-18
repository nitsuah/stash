---
up: "[[repos/avatar]]"
title: "avatar · CHANGELOG"
source: https://github.com/nitsuah/avatar/blob/main/docs/CHANGELOG.md
kind: repo-doc
repo: avatar
---

# Changelog

> 🧭 [avatar](../README.md) · [Features](./FEATURES.md) · [Roadmap](./ROADMAP.md) · [Tasks](./TASKS.md) · **Changelog** · [Metrics](./METRICS.md) <!-- nav -->

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- Added `AvatarGenerator`, a managed pipeline wrapper for web UIs, with tests (#81).

- Added a Gradio web UI (`python -m avatar.gradio_ui <model_path>`) for single-image avatar generation (#84).

- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.

- CI: add PR and weekly full-history Semgrep/Gitleaks scans through the pinned shared security workflow.

- Python deps: committed `config/requirements.lock` with SHA-256 hashes for reproducible installs; Dockerfile and CI now install from lock with `--require-hashes` and verify freshness via `pip-compile` diff (#80).

### Added
- README now documents how to reproduce the training command with `build_training_command` (#58).
- CI: pull requests now run the shared risk guard check (`.github/workflows/risk-guard.yml`) (#70).
- Added root `CONTRIBUTING.md` with shared project guidance (#59).
- Added `scripts/run_notebook.sh` to execute notebooks headlessly with nbconvert (#60).
- Added `promo/spots.json` with the 28 documented showcase features (#61).
- Added batch generation mode and seed interpolation roadmap items (#16).
- Added a dataset validation cell ("Step 6.5") to `notebooks/DreamBooth_Stable_Diffusion.ipynb` that raises a clear error before training if any concept has fewer than 3 or more than 10 images.
- Added edge case tests for `avatar.utils` in `tests/test_utils_edge_cases.py` covering tier boundaries, image count bounds, Pillow fallback path, and command building (#64).

### Changed

- Pinned patched transitive floors in `config/requirements.txt` (anyio 4.16.0, certifi 2026.10.23, idna 3.20, nbconvert 7.17.2, urllib3 2.8.0) so the repo-health scan stops resolving old vulnerable versions, and moved the repo-health workflow to shared kit `nitsuah/.github@a0df883` (the `7d3c243` kit shipped msgpack 1.2.1 in its own `uv.lock`).
- Added .claude/ to .gitignore so local Claude Code tooling no longer leaves the checkout dirty.
- Agent instructions (`.github/copilot-instructions.md`) now require closing tracked work in the same PR: update `docs/TASKS.md`, `docs/ROADMAP.md` and this changelog before the last push, and confirm `git diff origin/main...HEAD --stat` includes them before merge; added `.github/pull_request_template.md` with a "Closes TASKS item(s)" checklist.
- Raised the Python floor to 3.12 (previously aligned to 3.11) across CI (`.github/workflows/ci.yml`), the Dockerfile base image, and `pyproject.toml` ruff/black targets; updated the README's Python version note accordingly. This unblocks Dependabot PR #23 (numpy 2.4.6 -> 2.5.3), which requires Python >=3.12.
- Documentation audit: corrected inaccuracies in README, FEATURES.md, ROADMAP.md, and TASKS.md to accurately reflect the DreamBooth/Stable Diffusion pipeline.
- Pinned exact versions in `config/requirements.txt` (previously unpinned), resolved against the Python 3.12 base image.
- Expanded the vague "User feedback integration" roadmap item into a proper scoping note with open questions, rather than guessing at an implementation.
- Bumped `actions/checkout` from v6 to v7 in CI (#17).
- Bumped `actions/setup-python` from v6 to v7 in CI (#18).
- Bumped `pandas` 3.1.0 -> 3.1.1 (#54) and `notebook` 7.6.4 -> 7.6.5; `pip-audit` reports no known vulnerabilities in `config/requirements.txt`.
- Dependency bumps: numpy 2.5.3 (#23), pandas 3.0.6 (#26), matplotlib 3.11.2 (#27).
- README "Copy Colab file" link now opens this repo's own notebook instead of the archived buildspace `diffusers` fork.
- Planning docs reset for 2027 (`pmo-ff`): completed roadmap items condensed into FEATURES, open 2026 items carried into 2027 Q1, breadcrumb navigation + README docs index added.

### Removed

- `.env.example` trimmed to the one variable that is actually read (`JUPYTER_TOKEN`, via `config/docker-compose.yml`). Dropped the unused `AUTH_SECRET`, `PASSWORD_SALT`, `API_KEY`, `ENVIRONMENT`, `PORT`, and commented-out `DATABASE_URL`, `OTHER_API_URL`, `MAX_UPLOAD_SIZE` entries, plus the generic "AGENT INSTRUCTIONS" header.

### Fixed
- `create_concepts_list` now rejects empty names and names containing path separators or `..` (#66).
- Reject negative image counts before calculating recommended training steps (#65).

- `avatar/utils.py::count_images_in_directory` and `validate_image_count` now verify each file with Pillow, like the notebook's Step 6.5 cell, with real-image test fixtures and a corrupt-file test (#35).
- Added explicit `contents: read` permission to CI build job to resolve GITHUB_TOKEN scope warning (#19).
- Step 6.5's dataset-count check now opens+verifies each file with Pillow instead
  of filtering by `.jpg`/`.jpeg`/`.png` suffix, matching `DreamBoothDataset`'s
  actual accept-any-Pillow-openable-file contract — previously undercounted
  concept directories using other image extensions, producing a false
  "not enough images" error.

### Security

- Pinned `actions/setup-python` to a commit SHA in CI (CWE-494), verified
  against the tag via the GitHub API before applying.

## [0.1.0] - 2024-06-01

### Added
- Project initialization

[Unreleased]: https://github.com/nitsuah/avatar/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/nitsuah/avatar/releases/tag/v0.1.0
