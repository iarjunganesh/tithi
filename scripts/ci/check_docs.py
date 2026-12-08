#!/usr/bin/env python3
"""Repository documentation and boundary checks (not Tithi product tests).

Checks:
- required files exist and key docs are non-empty UTF-8;
- schemas and synthetic fixtures (including the v1 release fixture) are valid JSON, marked synthetic,
  and validate when ``jsonschema`` is installed;
- the "Repository map" table in AGENTS.md matches the top-level directories (dot-folders and
  folders ignored in .gitignore are excluded);
- nothing under ``.local/``, ``.tmp/`` or legacy ``private/`` is tracked (NOT_RUN without Git).

Usage (Windows: ``python``)::

    python scripts/ci/check_docs.py
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REQUIRED = [
    "README.md", "AGENTS.md", "CLAUDE.md", "HANDOFF.md", "CHANGELOG.md", "LICENSE",
    ".github/copilot-instructions.md", ".gitignore", ".env.example", ".markdownlint-cli2.jsonc",
    "docs/SPEC.md", "docs/PLAN.md", "docs/SOURCE.md", "schemas/README.md",
    "schemas/observation.schema.json", "schemas/transition.schema.json",
    "data/fixtures/synthetic-observation.json", "data/fixtures/synthetic-transition.json",
]
NON_EMPTY = ["README.md", "AGENTS.md", "HANDOFF.md", "docs/SPEC.md", "docs/PLAN.md"]
PRIVATE_DIRS = (".local", ".tmp", "private")


def parse_repo_map(agents_text: str) -> set[str]:
    """Top-level directory names listed in the first column of AGENTS.md's Repository map."""
    match = re.search(r"^## Repository map\s*$(.*?)(?=^## |\Z)", agents_text, re.M | re.S)
    if not match:
        return set()
    names = set()
    for line in match.group(1).splitlines():
        cell = re.match(r"^\|\s*`([^`/]+)/?`\s*\|", line)
        if cell:
            names.add(cell.group(1))
    return names


def _gitignored_top_dirs(root: Path) -> set[str]:
    path = root / ".gitignore"
    if not path.is_file():
        return set()
    names = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        hit = re.match(r"^/?([A-Za-z0-9_.-]+)/$", line.strip())
        if hit:
            names.add(hit.group(1))
    return names


def check_repo_map(root: Path) -> list[str]:
    agents = root / "AGENTS.md"
    listed = parse_repo_map(agents.read_text(encoding="utf-8")) if agents.is_file() else set()
    ignored = _gitignored_top_dirs(root)
    actual = {p.name for p in root.iterdir() if p.is_dir() and not p.name.startswith(".") and p.name not in ignored}
    errors = [f"top-level directory '{d}/' is missing from the AGENTS.md Repository map" for d in sorted(actual - listed)]
    errors += [f"Repository map lists '{d}/', which does not exist" for d in sorted(listed - actual)]
    return errors


def tracked_private_files(root: Path) -> list[str] | None:
    """Tracked files under private folders, or None when there is no Git repository."""
    if not (root / ".git").exists():
        return None
    result = subprocess.run(["git", "ls-files", "--", *PRIVATE_DIRS], cwd=root, capture_output=True, text=True, check=True)
    return [line for line in result.stdout.splitlines() if line]


def check_files_and_json(root: Path) -> tuple[list[str], str]:
    errors = [f"missing {name}" for name in REQUIRED if not (root / name).is_file()]
    for name in NON_EMPTY:
        path = root / name
        if path.is_file() and not path.read_text(encoding="utf-8").strip():
            errors.append(f"empty {name}")
    for path in sorted((root / "schemas").glob("*.json")):
        try:
            json.loads(path.read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            errors.append(f"invalid JSON in {path.name}: {exc}")
    try:
        from jsonschema import Draft202012Validator, FormatChecker  # optional
    except ImportError:
        Draft202012Validator = FormatChecker = None  # type: ignore[assignment,misc]
    for name in ("observation", "transition"):
        try:
            schema = json.loads((root / f"schemas/{name}.schema.json").read_text(encoding="utf-8"))
            fixture = json.loads((root / f"data/fixtures/synthetic-{name}.json").read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            errors.append(f"could not load {name} schema/fixture: {exc}")
            continue
        if fixture.get("edition_id") != "synthetic-test-only":
            errors.append(f"fixture not marked synthetic: {name}")
        if name == "transition" and fixture.get("verification_status") != "synthetic":
            errors.append("transition fixture is not synthetic")
        if Draft202012Validator is not None:
            Draft202012Validator.check_schema(schema)
            validator = Draft202012Validator(schema, format_checker=FormatChecker())
            errors.extend(f"{name}: {e.message}" for e in validator.iter_errors(fixture))
    return errors, "PASS" if Draft202012Validator is not None else "NOT_RUN (jsonschema not installed)"


RELEASE_FILES = ("manifest", "pakshas", "tithis")


def check_release_fixture(root: Path) -> list[str]:
    """The synthetic v1 release fixture is marked synthetic and, when jsonschema is installed, valid."""
    errors: list[str] = []
    folder = root / "data" / "fixtures" / "synthetic_release"
    try:
        from jsonschema import Draft202012Validator  # optional
    except ImportError:
        Draft202012Validator = None  # type: ignore[assignment,misc]
    for name in RELEASE_FILES:
        try:
            doc = json.loads((folder / f"{name}.json").read_text(encoding="utf-8"))
            schema = json.loads((root / f"schemas/release_{name}.schema.json").read_text(encoding="utf-8"))
        except (ValueError, OSError) as exc:
            errors.append(f"{name}: could not load fixture or schema: {exc}")
            continue
        if doc.get("edition_id") != "synthetic-test-only":
            errors.append(f"{name}: fixture edition is not synthetic-test-only")
        if name == "manifest" and doc.get("status") != "synthetic":
            errors.append("manifest: fixture status is not synthetic")
        if Draft202012Validator is not None:
            Draft202012Validator.check_schema(schema)
            errors.extend(f"{name}: {e.message}" for e in Draft202012Validator(schema).iter_errors(doc))
    return errors


def main() -> int:
    errors, schema_status = check_files_and_json(ROOT)
    errors += check_release_fixture(ROOT)
    errors += check_repo_map(ROOT)
    tracked = tracked_private_files(ROOT)
    if tracked:
        errors += [f"private file is tracked: {name}" for name in tracked]
    if errors:
        print("FAIL:\n" + "\n".join(errors), file=sys.stderr)
        return 1
    print("PASS: required files, JSON, synthetic markers, repository map.")
    print(f"Schema validation: {schema_status}")
    print("Private folders untracked: " + ("PASS" if tracked == [] else "NOT_RUN (no Git repository)"))
    print("No application, extraction, notification or deployment tests were run.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
