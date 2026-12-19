#!/usr/bin/env python3
"""Copy the shared Compio package into a new local installation source."""

import argparse
from pathlib import Path
import shutil
import subprocess


ROOT = Path(__file__).resolve().parents[1]
PACKAGE_PATHS = (".claude-plugin", ".codex-plugin", "agents", "assets", "docs", "scripts",
                 "skills", "LICENSE", "README.md", "plugin.json")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path, help="new directory for the local package")
    destination = parser.parse_args().destination.resolve()
    if destination.is_relative_to(ROOT) and not destination.is_relative_to(ROOT / ".compio"):
        parser.error("use a destination outside the checkout or under its ignored .compio directory")

    listed = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *PACKAGE_PATHS], cwd=ROOT,
    )
    paths = sorted({Path(path) for path in listed.decode().split("\0") if path and (ROOT / path).exists()})
    for path in paths:
        source = ROOT / path
        if not source.is_file() or source.resolve() != source:
            parser.error(f"package member must be a regular checkout file: {path}")

    try:
        destination.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        parser.error("select a new destination for this package snapshot")
    for path in paths:
        target = destination / path
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / path, target)
    print(destination)


if __name__ == "__main__":
    main()
