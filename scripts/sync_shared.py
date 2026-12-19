"""Copy canonical files from ``shared/`` into the cogs that vendor them.

Red Downloader installs each cog on its own, so a cog cannot import from a sibling package.
Shared code therefore lives once in ``shared/`` and is vendored byte-for-byte into each cog
listed in ``shared/manifest.json``.

    python scripts/sync_shared.py          # rewrite the copies
    python scripts/sync_shared.py --check  # exit 1 if any copy is missing or has drifted
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_manifest(root: Path = ROOT) -> dict[str, list[str]]:
    """Return ``{shared file name: [cog, ...]}``."""
    return json.loads((root / "shared" / "manifest.json").read_text(encoding="utf-8"))


def _normalized(path: Path) -> bytes:
    """Read a file with line endings normalised, so Windows checkouts compare equal."""
    return path.read_bytes().replace(b"\r\n", b"\n")


def find_drift(root: Path = ROOT) -> list[str]:
    """Return a description of every missing or differing vendored copy."""
    problems: list[str] = []
    for name, cogs in load_manifest(root).items():
        canonical = root / "shared" / name
        if not canonical.is_file():
            problems.append(f"shared/{name}: listed in the manifest but missing")
            continue
        expected = _normalized(canonical)
        for cog in cogs:
            copy_path = root / cog / name
            if not (root / cog / "info.json").is_file():
                problems.append(f"{cog}/{name}: {cog} is not a cog directory")
            elif not copy_path.is_file():
                problems.append(f"{cog}/{name}: missing (run scripts/sync_shared.py)")
            elif _normalized(copy_path) != expected:
                problems.append(f"{cog}/{name}: differs from shared/{name} (run scripts/sync_shared.py)")
    return problems


def sync(root: Path = ROOT) -> list[str]:
    """Rewrite every vendored copy and return the paths that changed."""
    changed: list[str] = []
    for name, cogs in load_manifest(root).items():
        expected = (root / "shared" / name).read_bytes()
        for cog in cogs:
            target = root / cog / name
            if not target.is_file() or _normalized(target) != expected.replace(b"\r\n", b"\n"):
                target.write_bytes(expected)
                changed.append(f"{cog}/{name}")
    return changed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="report drift instead of rewriting copies")
    args = parser.parse_args()
    if args.check:
        problems = find_drift()
        for problem in problems:
            print(problem, file=sys.stderr)
        return 1 if problems else 0
    for path in sync():
        print(f"updated {path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
