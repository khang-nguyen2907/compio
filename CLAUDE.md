# Developing Compio (Claude Code)

Follow [AGENTS.md](AGENTS.md) for Compio development rules, role boundaries, and [spec](skills/spec/SKILL.md)/[plan](skills/plan/SKILL.md)/[build](skills/build/SKILL.md) workflow.
Read [HANDOFF.md](HANDOFF.md) when picking up prior work in this checkout.
Keep shared workflow instructions in `skills/` and platform-specific plugin setup in [docs/INSTALLATION.md](docs/INSTALLATION.md).
Verify changes with `python3 scripts/validate.py`, `python3 -m unittest discover -s evals`, and `git diff --check`.
Keep private runtime state under `.compio/` out of packages and commits.
