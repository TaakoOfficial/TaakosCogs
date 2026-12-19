"""Vendored copies of shared/ modules must stay byte-identical to the canonical file."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def _load_sync_module():
    spec = importlib.util.spec_from_file_location("sync_shared", ROOT / "scripts" / "sync_shared.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_vendored_copies_match_canonical_files() -> None:
    sync_shared = _load_sync_module()
    assert sync_shared.find_drift(ROOT) == [], "run `python scripts/sync_shared.py` to refresh vendored copies"


def test_drift_is_detected(tmp_path: Path) -> None:
    sync_shared = _load_sync_module()
    (tmp_path / "shared").mkdir()
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "info.json").write_text("{}", encoding="utf-8")
    (tmp_path / "shared" / "manifest.json").write_text('{"mod.py": ["demo"]}', encoding="utf-8")
    (tmp_path / "shared" / "mod.py").write_text("A = 1\n", encoding="utf-8")

    assert any("missing" in item for item in sync_shared.find_drift(tmp_path))
    assert sync_shared.sync(tmp_path) == ["demo/mod.py"]
    assert sync_shared.find_drift(tmp_path) == []
    (tmp_path / "demo" / "mod.py").write_text("A = 2\n", encoding="utf-8")
    assert any("differs" in item for item in sync_shared.find_drift(tmp_path))
    # CRLF checkouts of an identical file are not drift.
    (tmp_path / "demo" / "mod.py").write_bytes(b"A = 1\r\n")
    assert sync_shared.find_drift(tmp_path) == []
