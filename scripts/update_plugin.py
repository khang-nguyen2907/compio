#!/usr/bin/env python3
"""Update installed Compio plugins across Antigravity, Codex, and Claude Code."""

from __future__ import annotations

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
from typing import Sequence

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import stage_plugin  # noqa: E402


ROOT = Path(__file__).resolve().parents[1]
VALID_TARGETS = ("gemini", "codex", "claude")
PLUGIN_REF = "compio@compio-local"
TARGET_BINARIES = {
    "gemini": "agy",
    "codex": "codex",
    "claude": "claude",
}

_STRICT_TOKEN = r"(?<![A-Za-z0-9_-])--strict(?![A-Za-z0-9_-])"
_STRICT_QUOTED = rf"['\"]?{_STRICT_TOKEN}['\"]?"
_STRICT_UNSUPPORTED_PATTERNS = (
    re.compile(
        rf"\b(?:unknown|unrecognized|unsupported|unexpected)\s+(?:[a-z]+\s+)?(?:flag|option|argument)s?[:\s]+{_STRICT_QUOTED}",
        re.I,
    ),
    re.compile(
        rf"\binvalid\s+(?:[a-z]+\s+)?(?:flag|option)s?[:\s]+{_STRICT_QUOTED}",
        re.I,
    ),
    re.compile(
        r"\bflag provided but not defined[:\s]+['\"]?-?-?strict['\"]?(?![A-Za-z0-9_-])",
        re.I,
    ),
    re.compile(
        rf"{_STRICT_QUOTED}(?::\s*|\s+)is\s+(?:unknown|unrecognized|unsupported|not\s+(?:a\s+)?(?:valid\s+)?(?:flag|option|supported))\b",
        re.I,
    ),
    re.compile(
        rf"{_STRICT_QUOTED}(?::\s*|\s+)(?:an?\s+)?(?:unknown|unrecognized|unsupported)\s+(?:flag|option|argument)\b",
        re.I,
    ),
    re.compile(
        rf"{_STRICT_QUOTED}\s*(?::\s*|\s+)(?:no such file(?: or directory)?|does not exist|not a directory|cannot access)\b",
        re.I,
    ),
    re.compile(
        rf"\b(?:plugin(?: directory| path)?|directory|path|stat|open|access|find|read|failed to stat)\s+{_STRICT_QUOTED}\s*(?::\s*|\s+)(?:no such file(?: or directory)?|does not exist|not a directory|cannot access)\b",
        re.I,
    ),
    re.compile(
        rf"\b(?:too many arguments|accepts (?:at most )?1 arg|expected 1 argument|takes 1 (?:positional )?argument|unexpected (?:positional )?argument|extra (?:positional )?argument)s?[:\s]+{_STRICT_QUOTED}",
        re.I,
    ),
)

_MARKETPLACE_SUBJECT = r"(?<![/\\\w-])(?:marketplace|compio-local)(?!\.\w|[/\\\w-])"
_PLUGIN_SUBJECT = r"(?<![/\\\w-])(?:compio@compio-local|plugin|compio)(?!\.\w|[/\\\w-])"
_CONFLICT_RE = re.compile(
    r"\b(?:different\s+(?:path|source|location|url|repo|repository|directory|dir|version)|another\s+(?:path|source|location|directory|dir)|conflict(?:s|ing)?|mismatch(?:ed)?)\b",
    re.I,
)
_ALREADY_REGISTERED_RE = re.compile(
    rf"(?:{_MARKETPLACE_SUBJECT}[^\n]*\balready\s+(?:registered|exists?|added|configured|present)\b|\balready\s+(?:registered|exists?|added|configured|present)\b[^\n]*{_MARKETPLACE_SUBJECT}|\bduplicate\s+marketplace\b)",
    re.I,
)
_ALREADY_INSTALLED_RE = re.compile(
    rf"(?:{_PLUGIN_SUBJECT}[^\n]*\balready\s+(?:added|installed|exists?|registered|present)\b|\balready\s+(?:added|installed|exists?|registered|present)\b[^\n]*{_PLUGIN_SUBJECT})",
    re.I,
)
_NOT_INSTALLED_RE = re.compile(
    rf"(?:{_PLUGIN_SUBJECT}[^\n]*\bnot\s+(?:yet\s+)?(?:installed|found)\b|\bnot\s+(?:yet\s+)?(?:installed|found)\b[^\n]*{_PLUGIN_SUBJECT})",
    re.I,
)


class UpdateError(RuntimeError):
    """Raised when a plugin update step fails closed."""


def parse_targets(raw_targets: Sequence[str] | None) -> tuple[str, list[str]]:
    """Parse and normalize --target arguments into (mode, targets).

    mode is either 'auto' or 'explicit'.
    """
    if raw_targets is None:
        return "auto", list(VALID_TARGETS)

    seen: list[str] = []
    allowed = {"auto", "all", *VALID_TARGETS}
    for raw in raw_targets:
        token = raw.strip()
        if not token:
            raise ValueError("empty --target token")
        if token.startswith("{") or token.endswith("}"):
            if not (token.startswith("{") and token.endswith("}")):
                raise ValueError(f"unmatched braces in --target token: {raw!r}")
            token = token[1:-1]
        if "{" in token or "}" in token:
            raise ValueError(f"unexpected brace in --target token: {raw!r}")
        for part in token.split(","):
            name = part.strip().lower()
            if not name:
                raise ValueError(f"empty target in --target token: {raw!r}")
            if name not in allowed:
                raise ValueError(
                    f"unknown target {name!r}; expected one of auto, all, {', '.join(VALID_TARGETS)}"
                )
            if name not in seen:
                seen.append(name)

    if not seen:
        raise ValueError("no targets specified")
    if "auto" in seen and len(seen) > 1:
        raise ValueError("cannot combine 'auto' with other targets")
    if "all" in seen and len(seen) > 1:
        raise ValueError("cannot combine 'all' with other targets")
    if seen == ["auto"]:
        return "auto", list(VALID_TARGETS)
    if seen == ["all"]:
        return "explicit", list(VALID_TARGETS)
    return "explicit", seen


def find_cli(target: str) -> str | None:
    """Resolve the host CLI executable for a target."""
    binary = TARGET_BINARIES[target]
    found = shutil.which(binary)
    if found:
        return found
    if target == "gemini":
        fallback = Path.home() / ".local" / "bin" / "agy"
        if fallback.is_file() and os.access(fallback, os.X_OK):
            return str(fallback)
    return None


def _is_unsupported_strict_flag(output: str) -> bool:
    return any(pattern.search(output) for pattern in _STRICT_UNSUPPORTED_PATTERNS)


def _combined_output(result: subprocess.CompletedProcess[str]) -> str:
    return "\n".join(part for part in (result.stdout, result.stderr) if part).strip()


def _format_cmd(cmd: Sequence[str]) -> str:
    return subprocess.list2cmdline([str(part) for part in cmd])


def _emit_output(result: subprocess.CompletedProcess[str]) -> None:
    if result.stdout:
        print(result.stdout, end="" if result.stdout.endswith("\n") else "\n")
    if result.stderr:
        print(result.stderr, end="" if result.stderr.endswith("\n") else "\n", file=sys.stderr)


def _run_cmd(
    cmd: Sequence[str],
    *,
    cwd: Path | None = None,
    check: bool = True,
    context: str | None = None,
) -> subprocess.CompletedProcess[str]:
    print(f"$ {_format_cmd(cmd)}")
    try:
        result = subprocess.run(
            list(cmd),
            cwd=cwd,
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError as exc:
        label = f"{context}: " if context else ""
        raise UpdateError(f"{label}failed to execute {cmd[0]!r}: {exc}") from exc
    _emit_output(result)
    if check and result.returncode != 0:
        label = f"{context}: " if context else ""
        raise UpdateError(
            f"{label}command failed with exit code {result.returncode}: {_format_cmd(cmd)}"
        )
    return result


def _get_head_sha(root: Path) -> str:
    try:
        result = subprocess.run(
            ["git", "-C", str(root), "rev-parse", "--short", "HEAD"],
            text=True,
            capture_output=True,
            check=False,
        )
    except OSError:
        return "unknown"
    if result.returncode != 0:
        return "unknown"
    return result.stdout.strip() or "unknown"


def _copy_codex_agents(codex_dir: Path, agents_dest: Path) -> int:
    source_dir = codex_dir / "codex-agents"
    toml_files = sorted(source_dir.glob("*.toml"))
    if not toml_files:
        raise UpdateError(f"no codex agent TOML files found in {source_dir}")
    agents_dest.mkdir(parents=True, exist_ok=True)
    for src in toml_files:
        dest = agents_dest / src.name
        fd, tmp_name = tempfile.mkstemp(prefix=f".{src.name}.", dir=agents_dest)
        os.close(fd)
        tmp_path = Path(tmp_name)
        try:
            shutil.copy2(src, tmp_path)
            os.replace(tmp_path, dest)
        except Exception:
            if tmp_path.exists():
                tmp_path.unlink(missing_ok=True)
            raise
    print(f"Copied {len(toml_files)} Codex agent TOML file(s) to {agents_dest}")
    return len(toml_files)


def _matches_idempotent(output: str, pattern: re.Pattern[str]) -> bool:
    return bool(pattern.search(output)) and not _CONFLICT_RE.search(output)


def _run_idempotent_cmd(
    cmd: Sequence[str],
    *,
    tolerate_re: re.Pattern[str],
    tolerate_note: str,
    context: str,
) -> subprocess.CompletedProcess[str]:
    result = _run_cmd(cmd, check=False, context=context)
    if result.returncode == 0:
        return result
    if _matches_idempotent(_combined_output(result), tolerate_re):
        print(f"Note: {tolerate_note}")
        return result
    raise UpdateError(
        f"{context}: command failed with exit code {result.returncode}: {_format_cmd(cmd)}"
    )


def _validate_gemini_staged(cli_bin: str, staged_dir: Path) -> None:
    strict_cmd = [cli_bin, "plugin", "validate", str(staged_dir), "--strict"]
    result = _run_cmd(strict_cmd, check=False, context="gemini validate")
    if result.returncode == 0:
        return
    if _is_unsupported_strict_flag(_combined_output(result)):
        print("Note: 'agy plugin validate' rejected --strict; retrying without --strict.")
        fallback_cmd = [cli_bin, "plugin", "validate", str(staged_dir)]
        _run_cmd(fallback_cmd, check=True, context="gemini validate")
        return
    raise UpdateError(
        f"gemini validate: command failed with exit code {result.returncode}: {_format_cmd(strict_cmd)}"
    )


def _install_target_after_swap(
    target: str,
    cli_bin: str,
    final_dir: Path,
    codex_agents_dir: Path,
) -> None:
    if target == "gemini":
        _run_cmd([cli_bin, "plugin", "install", str(final_dir)], context="gemini install")
        _run_cmd([cli_bin, "plugin", "list"], context="gemini list")
        return

    if target == "codex":
        _run_idempotent_cmd(
            [cli_bin, "plugin", "marketplace", "add", str(final_dir)],
            tolerate_re=_ALREADY_REGISTERED_RE,
            tolerate_note="Codex marketplace 'compio-local' is already registered.",
            context="codex marketplace add",
        )
        _run_idempotent_cmd(
            [cli_bin, "plugin", "add", PLUGIN_REF],
            tolerate_re=_ALREADY_INSTALLED_RE,
            tolerate_note=f"Codex plugin '{PLUGIN_REF}' is already added.",
            context="codex plugin add",
        )
        _run_cmd(
            [cli_bin, "plugin", "list", "--marketplace", "compio-local"],
            context="codex plugin list",
        )
        _copy_codex_agents(final_dir, codex_agents_dir)
        return

    if target == "claude":
        _run_idempotent_cmd(
            [cli_bin, "plugin", "marketplace", "add", str(final_dir)],
            tolerate_re=_ALREADY_REGISTERED_RE,
            tolerate_note="Claude marketplace 'compio-local' is already registered.",
            context="claude marketplace add",
        )
        update_cmd = [cli_bin, "plugin", "update", PLUGIN_REF]
        result = _run_cmd(update_cmd, check=False, context="claude plugin update")
        if result.returncode == 0:
            return
        if _matches_idempotent(_combined_output(result), _NOT_INSTALLED_RE):
            print(f"Note: Claude plugin '{PLUGIN_REF}' is not installed yet; installing.")
            _run_cmd(
                [cli_bin, "plugin", "install", PLUGIN_REF],
                context="claude plugin install",
            )
            return
        raise UpdateError(
            f"claude plugin update: command failed with exit code {result.returncode}: {_format_cmd(update_cmd)}"
        )

    raise UpdateError(f"unsupported target: {target}")


def _update_target(
    target: str,
    cli_bin: str,
    *,
    root: Path,
    codex_agents_dir: Path,
) -> None:
    compio_dir = root / ".compio"
    compio_dir.mkdir(parents=True, exist_ok=True)
    final_dir = compio_dir / f"plugin-{target}"

    temp_parent = Path(tempfile.mkdtemp(prefix=f".staging-{target}-", dir=compio_dir))
    temp_dir = temp_parent / f"plugin-{target}"
    backup_parent: Path | None = None
    backup_dir: Path | None = None
    swapped = False
    completed = False
    rollback_failed = False

    print(f"\n=== Updating {target} ===")
    try:
        print(f"Staging {target} package to {temp_dir}")
        try:
            stage_plugin.stage(temp_dir, target=target)
        except Exception as exc:
            raise UpdateError(f"{target} staging failed: {exc}") from exc

        if target == "gemini":
            _validate_gemini_staged(cli_bin, temp_dir)

        if final_dir.exists() or final_dir.is_symlink():
            backup_parent = Path(tempfile.mkdtemp(prefix=f".backup-{target}-", dir=compio_dir))
            backup_dir = backup_parent / final_dir.name
            final_dir.rename(backup_dir)

        try:
            temp_dir.rename(final_dir)
            swapped = True
        except BaseException as swap_exc:
            if backup_dir is not None and (backup_dir.exists() or backup_dir.is_symlink()):
                if not (final_dir.exists() or final_dir.is_symlink()):
                    try:
                        backup_dir.rename(final_dir)
                    except BaseException as rollback_exc:
                        rollback_failed = True
                        raise UpdateError(
                            f"{swap_exc} (rollback failed: {rollback_exc}; backup preserved at {backup_dir})"
                        ) from swap_exc
            raise

        _install_target_after_swap(target, cli_bin, final_dir, codex_agents_dir)
        completed = True
    except BaseException as exc:
        if swapped:
            try:
                if final_dir.exists() or final_dir.is_symlink():
                    final_dir.rename(temp_parent / f"rolled-back-{target}")
                if backup_dir is not None and (backup_dir.exists() or backup_dir.is_symlink()):
                    backup_dir.rename(final_dir)
            except BaseException as rollback_exc:
                rollback_failed = True
                if backup_dir is not None and (backup_dir.exists() or backup_dir.is_symlink()):
                    raise UpdateError(
                        f"{exc} (rollback failed: {rollback_exc}; backup preserved at {backup_dir})"
                    ) from exc
                raise UpdateError(f"{exc} (rollback failed: {rollback_exc})") from exc
        if isinstance(exc, (UpdateError, KeyboardInterrupt, SystemExit)):
            raise
        if isinstance(exc, Exception):
            raise UpdateError(f"{target} update failed: {exc}") from exc
        raise
    finally:
        if temp_parent.exists():
            shutil.rmtree(temp_parent, ignore_errors=True)
        if backup_parent is not None and backup_parent.exists() and not rollback_failed:
            if completed or backup_dir is None or not (backup_dir.exists() or backup_dir.is_symlink()):
                shutil.rmtree(backup_parent, ignore_errors=True)


def _print_dry_run_target(
    target: str,
    cli_bin: str,
    *,
    root: Path,
    codex_agents_dir: Path,
) -> None:
    final_dir = root / ".compio" / f"plugin-{target}"
    staged_example = root / ".compio" / f".staging-{target}-XXXXXX" / f"plugin-{target}"
    print(f"\n=== [dry-run] Would update {target} ===")
    print(f"stage_plugin.stage({staged_example}, target={target!r})")
    if target == "gemini":
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'validate', str(staged_example), '--strict'])}")
        print(f"  (fallback without --strict only if CLI rejects --strict)")
        print(f"swap {staged_example} -> {final_dir} (with backup/rollback)")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'install', str(final_dir)])}")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'list'])}")
    elif target == "codex":
        print(f"swap {staged_example} -> {final_dir} (with backup/rollback)")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'marketplace', 'add', str(final_dir)])}")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'add', PLUGIN_REF])}")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'list', '--marketplace', 'compio-local'])}")
        print(f"mkdir -p {codex_agents_dir}")
        print(f"copy {final_dir / 'codex-agents'}/*.toml -> {codex_agents_dir}/")
    elif target == "claude":
        print(f"swap {staged_example} -> {final_dir} (with backup/rollback)")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'marketplace', 'add', str(final_dir)])}")
        print(f"$ {_format_cmd([cli_bin, 'plugin', 'update', PLUGIN_REF])}")
        print(f"  (fallback to 'plugin install {PLUGIN_REF}' only if not installed yet)")


def _print_summary(
    head_sha: str,
    updated: Sequence[str],
    skipped: Sequence[str],
    *,
    dry_run: bool,
) -> None:
    label = "Would update" if dry_run else "Updated"
    suffix = " (dry run; no changes made)" if dry_run else ""
    print(f"\nSummary{suffix}:")
    print(f"  HEAD: {head_sha}")
    print(f"  {label}: {', '.join(updated) if updated else 'none'}")
    print(f"  Skipped: {', '.join(skipped) if skipped else 'none'}")


def run_update(
    *,
    mode: str,
    requested_targets: Sequence[str],
    no_pull: bool = False,
    skip_validate: bool = False,
    dry_run: bool = False,
    codex_agents_dir: Path | None = None,
    root: Path = ROOT,
) -> int:
    """Run plugin updates for the resolved targets.

    ``root`` controls the checkout path used for git, validate.py, and the
    ``.compio/`` staging/backup destination; package staging reads sources from
    ``stage_plugin.ROOT``.
    """
    agents_dest = (codex_agents_dir or (Path.home() / ".codex" / "agents")).expanduser().resolve()
    resolved_bins: dict[str, str] = {}
    skipped: list[str] = []

    for target in requested_targets:
        cli_bin = find_cli(target)
        if cli_bin is None:
            if mode == "auto":
                print(f"Skipping {target}: '{TARGET_BINARIES[target]}' not found.")
                skipped.append(target)
                continue
            raise UpdateError(
                f"requested target {target!r} requires CLI '{TARGET_BINARIES[target]}', which was not found."
            )
        resolved_bins[target] = cli_bin

    if not resolved_bins:
        raise UpdateError(
            "no supported host CLIs detected (checked: agy, codex, claude)."
        )

    selected = list(resolved_bins)

    if not no_pull:
        pull_cmd = ["git", "-C", str(root), "pull", "--ff-only"]
        if dry_run:
            print(f"[dry-run] $ {_format_cmd(pull_cmd)}")
        else:
            try:
                _run_cmd(pull_cmd, context="git pull")
            except UpdateError as exc:
                raise UpdateError(
                    f"{exc}. Resolve local edits or a diverged branch, or rerun with --no-pull."
                ) from exc

    if not skip_validate:
        validate_cmd = [sys.executable, str(root / "scripts" / "validate.py")]
        if dry_run:
            print(f"[dry-run] $ {_format_cmd(validate_cmd)}")
        else:
            _run_cmd(validate_cmd, cwd=root, context="validate")

    updated: list[str] = []
    for target in selected:
        if dry_run:
            _print_dry_run_target(
                target,
                resolved_bins[target],
                root=root,
                codex_agents_dir=agents_dest,
            )
        else:
            _update_target(
                target,
                resolved_bins[target],
                root=root,
                codex_agents_dir=agents_dest,
            )
        updated.append(target)

    _print_summary(_get_head_sha(root), updated, skipped, dry_run=dry_run)
    return 0


def _parse_nonempty_path(raw: str) -> Path:
    if not raw.strip():
        raise argparse.ArgumentTypeError("path must not be empty or whitespace")
    return Path(raw)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description=(
            "Pull (optional), validate, stage safely under .compio/, and update installed "
            "Compio plugins across Antigravity (gemini), Codex (codex), and Claude Code (claude)."
        )
    )
    parser.add_argument(
        "--target",
        action="extend",
        nargs="+",
        default=None,
        metavar="TARGET",
        help=(
            "targets to update: auto (default), all, gemini, codex, claude; "
            "supports brace-expanded, quoted {codex,gemini}, comma-separated, or repeated forms"
        ),
    )
    parser.add_argument(
        "--no-pull",
        action="store_true",
        help="skip 'git pull --ff-only' before validating and staging",
    )
    parser.add_argument(
        "--skip-validate",
        action="store_true",
        help="skip running scripts/validate.py before staging and installing",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="print actions/commands without modifying git, .compio/, Codex agents, or installed plugins",
    )
    parser.add_argument(
        "--codex-agents-dir",
        type=_parse_nonempty_path,
        default=Path.home() / ".codex" / "agents",
        metavar="PATH",
        help="directory where Codex codex-agents/*.toml files are copied (default: ~/.codex/agents)",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        mode, targets = parse_targets(args.target)
    except ValueError as exc:
        parser.error(str(exc))

    try:
        return run_update(
            mode=mode,
            requested_targets=targets,
            no_pull=args.no_pull,
            skip_validate=args.skip_validate,
            dry_run=args.dry_run,
            codex_agents_dir=args.codex_agents_dir,
            root=ROOT,
        )
    except UpdateError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
