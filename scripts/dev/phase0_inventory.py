#!/usr/bin/env python3
"""Phase 0 (P0-01): offline, read-only structural inventory of the source PDF.

Prints only aggregates (hash match, counts). The per-page inventory is written to an
ignored path under ``.local/``. No text content is ever printed or stored: only
character counts. CPU-only; no network, OCR or cloud calls.

Usage (Windows: use ``python``, not ``python3``)::

    python scripts/dev/phase0_inventory.py
    python scripts/dev/phase0_inventory.py --pdf .local/source/parabhava-2026-27.pdf --out .local/inventory/inventory.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

import fitz  # PyMuPDF

ROOT = Path(__file__).resolve().parents[2]
DEFAULT_PDF = ROOT / ".local" / "source" / "parabhava-2026-27.pdf"
DEFAULT_OUT = ROOT / ".local" / "inventory" / "inventory.json"
# Documented in docs/SOURCE.md (Part A) for the Parabhava 2026-27 edition.
DOCUMENTED_SHA256 = "b0dcfd3c8bd8a5c7fd837a91f4d95a69e88b213e4c45d3cea2a2df14708c46d4"


def ensure_private_path(path: Path, root: Path = ROOT) -> Path:
    """Return the resolved path if it lies under the ignored ``<root>/.local``; raise otherwise."""
    resolved = Path(path).resolve()
    private = (Path(root) / ".local").resolve()
    if not resolved.is_relative_to(private):
        raise ValueError(f"refusing to write outside {private}: {resolved}")
    return resolved


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def inventory(pdf_path: Path) -> dict:
    pdf_path = Path(pdf_path)
    doc = fitz.open(pdf_path)
    pages = []
    for index, page in enumerate(doc):
        infos = {info["xref"]: info for info in page.get_image_info(xrefs=True)}
        images = []
        for entry in page.get_images(full=True):
            xref, smask, width, height = entry[0], entry[1], entry[2], entry[3]
            info = infos.get(xref, {})
            images.append({
                "xref": xref,
                "width": width,
                "height": height,
                "filter": entry[8] if len(entry) > 8 else None,
                "colorspace": entry[5],
                "has_smask": bool(smask),
                "bbox_pt": [round(v, 3) for v in info.get("bbox", ())],
                "transform": [round(v, 6) for v in info.get("transform", ())],
            })
        pages.append({
            "pdf_page": index + 1,
            "rotation": page.rotation,
            "width_pt": round(page.rect.width, 3),
            "height_pt": round(page.rect.height, 3),
            "image_count": len(images),
            "images": images,
            "text_chars": len("".join(page.get_text().split())),
        })
    meta = doc.metadata or {}
    return {
        "sha256": sha256_file(pdf_path),
        "bytes": pdf_path.stat().st_size,
        "pdf_version": meta.get("format"),
        "producer": meta.get("producer"),
        "creation_date": meta.get("creationDate"),
        "page_count": doc.page_count,
        "pages": pages,
        "tool": {"pymupdf": fitz.VersionBind},
    }


def summarise(data: dict, expected_sha256: str | None) -> dict:
    pages = data["pages"]
    return {
        "hash_match": None if expected_sha256 is None else data["sha256"] == expected_sha256.lower(),
        "bytes": data["bytes"],
        "pdf_version": data["pdf_version"],
        "page_count": data["page_count"],
        "pages_with_one_image": sum(1 for p in pages if p["image_count"] == 1),
        "pages_not_one_image": [p["pdf_page"] for p in pages if p["image_count"] != 1],
        "total_text_chars": sum(p["text_chars"] for p in pages),
        "rotations": dict(Counter(str(p["rotation"]) for p in pages)),
        "image_filters": dict(Counter(str(i["filter"]) for p in pages for i in p["images"])),
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--expected-sha256", default=DOCUMENTED_SHA256, help="use 'none' to skip comparison")
    args = parser.parse_args(argv)
    if not args.pdf.is_file():
        print(f"BLOCKED: source PDF not found at {args.pdf}", file=sys.stderr)
        return 3
    out = ensure_private_path(args.out)
    expected = None if args.expected_sha256.lower() == "none" else args.expected_sha256
    data = inventory(args.pdf)
    summary = summarise(data, expected)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"summary": summary, "inventory": data}, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"inventory written to ignored path: {out.relative_to(ROOT) if out.is_relative_to(ROOT) else out}")
    return 2 if summary["hash_match"] is False else 0


if __name__ == "__main__":
    raise SystemExit(main())
