# Scarecrow Engineering Conventions

## Branching & Commits
- Main branch protected; feature branches follow `feature/<topic>` or `bugfix/<ticket>`.
- Commit messages use imperative mood with concise summary (`Fix tracking gating`).
- Rebase locally and keep history linear when possible.

## Code Style
- Python formatting via `black` (line length 88) + `isort` (profile `black`).
- Lint with `ruff`; treat warnings as errors. Disable rules sparingly and justify in code comments.
- Type-check with `mypy --strict`. Public functions must include complete type hints.
- Document modules/classes/functions with Google-style docstrings when part of the public API.

## Testing
- Write pytest tests under `tests/` mirroring package structure.
- Provide smoke tests for streaming paths and latency guards where realistic.
- Use fixtures to share dummy frames and config objects; avoid brittle file-path assertions.
- Include regression tests for discovered bugs before fixing them.

## Data Handling
- Treat `data/raw/` as immutable. Derived artifacts belong in `data/interim/` or `data/processed/`.
- Validate schemas with `pandera` / `pydantic` prior to training or inference.
- Anonymize identifying metadata before exporting outside the team.

## Configuration
- All runtime behavior must be configurable via Hydra configs in `src/config/`.
- Avoid hard-coded device IDs, thresholds, or credentials-use config keys or environment variables.

## Communication
- Reference `CONTEXT.md` in Copilot/Codex conversations for shared understanding.
- Capture experiment details in MLflow with run name `{date}_{task}_{model}_{data}_{sha8}`.
- Share profiler traces or latency studies alongside new performance claims.
