# Developing Compio

Treat work on this repository as software engineering. For bounded changes, state the outcome and the verification gate in a short plan. For larger work, use [spec](skills/spec/SKILL.md), [plan](skills/plan/SKILL.md), and [build](skills/build/SKILL.md) with operator approval at each planning gate.

Use the same role and task boundaries when running Compio in this checkout. In a Master session, delegate independent execution and review through authorized, qualified routes. A worker follows only its assigned task. Read [HANDOFF.md](HANDOFF.md) when picking up prior work.

Keep shared workflow instructions in `skills/`. Platform manifests register the same package. The provider bridge is optional. Use [installation](docs/INSTALLATION.md) for native plugin loading or bridge setup.

Verify relevant work with `python3 scripts/validate.py`, `python3 -m unittest discover -s evals`, and `git diff --check`. Keep private runtime state under `.compio/` out of packages and commits.
