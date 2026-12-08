"""Tests for scripts/ci/check_docs.py (synthetic trees only)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "ci"))

import check_docs  # noqa: E402

AGENTS = """# AGENTS.md

## Repository map

| Path | What it holds |
| --- | --- |
| `docs/` | Spec and plan |
| `scripts/` | `ci/` and `dev/` |
| `ghost/` | Listed but missing |

## Next section

| `notmap/` | must be ignored |
"""


def _tree(tmp_path: Path) -> Path:
    for name in ("docs", "scripts", "extra", ".local", ".hidden", "private"):
        (tmp_path / name).mkdir()
    (tmp_path / ".gitignore").write_text("*.pdf\n/private/\n/.local/\n", encoding="utf-8")
    (tmp_path / "AGENTS.md").write_text(AGENTS, encoding="utf-8")
    return tmp_path


def test_parse_repo_map_reads_only_the_map_section():
    assert check_docs.parse_repo_map(AGENTS) == {"docs", "scripts", "ghost"}


def test_repo_map_reports_unlisted_and_missing_dirs(tmp_path):
    errors = check_docs.check_repo_map(_tree(tmp_path))
    assert any("extra" in e and "missing from" in e for e in errors)
    assert any("ghost" in e and "does not exist" in e for e in errors)
    assert not any(name in e for e in errors for name in ("private", ".local", ".hidden", "docs", "scripts"))


def test_repo_map_passes_when_in_sync(tmp_path):
    root = _tree(tmp_path)
    (root / "extra").rmdir()
    (root / "ghost").mkdir()
    assert check_docs.check_repo_map(root) == []


def test_tracked_private_is_not_run_without_git(tmp_path):
    assert check_docs.tracked_private_files(tmp_path) is None
