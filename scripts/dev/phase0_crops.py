#!/usr/bin/env python3
"""Phase 0 (P0-02): native-resolution page images and bounded crops for owner review.

For each selected PDF page with exactly one embedded image:
- copies the embedded image stream byte for byte (no re-encode) as ``pNNN_full.<ext>``;
- decodes it once and writes overlapping grid tiles as lossless PNG ``pNNN_rRcC.png``;
- records native-pixel boxes ``[left, top, right, bottom]`` (left/top inclusive,
  right/bottom exclusive), hashes, page rotation and image transform.

No upscaling, resampling, OCR, network or cloud calls. Output must live under the
ignored ``.local/`` directory. A local ``index.html`` review sheet (no remote
resources) is written next to the crops. The assistant never opens these images;
the owner reviews them locally.

Usage (Windows: use ``python``)::

    python scripts/dev/phase0_crops.py
    python scripts/dev/phase0_crops.py --pages 18,35-36 --grid 2x2 --overlap 0.08
"""
from __future__ import annotations

import argparse
import hashlib
import html
import io
import json
import math
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF
import PIL
from PIL import Image

from phase0_inventory import DEFAULT_PDF, ROOT, ensure_private_path, sha256_file

# Printed p.2 note (PDF 4), intro (PDF 6), every traditional daily page (PDF 18-43, i.e.
# printed pp. 16-41; mapping unconfirmed, docs/SOURCE.md C-02), Drigganita start for method
# separation only (PDF 46), IST table (PDF 98).
DEFAULT_PAGES = "4,6,18-43,46,98"
DEFAULT_OUT = ROOT / ".local" / "crops"
DAILY_PDF_PAGES = range(18, 44)
PRINTED_OFFSET = 2  # PDF page = printed page + 2 on the daily pages (unconfirmed, C-02)

# Known notation from docs/SOURCE.md Part B, shown on the review sheet. Anything else the
# owner sees on a daily page is new and goes to docs/SOURCE.md B.3.
TOKENS_TO_LOOK_FOR = [
    ("ಬೆ.", "ಬೆಳಗ್ಗೆ, morning"),
    ("ಹ.", "ಹಗಲು, daytime"),
    ("ಸಾ.", "ಸಾಯಂಕಾಲ, evening"),
    ("ರಾ.", "ರಾತ್ರಿ, night"),
    ("ಬೆ.ಝಾ", "ಬೆಳಗ್ಗಿನ ಝಾವ, early morning"),
    ("ದಿನಪೂರ್ತಿ", "full day; also printed with a visible ರ್ instead of the arkavattu"),
    ("ಉಪರಿ", "ನಂತರ, after (which sense the rows use: unconfirmed)"),
    ("ವಾ.", "Vākya method? (unconfirmed)"),
    ("( … )", "marker and clock time"),
    ("paired numbers", "ghaṭi–vighaṭi from sunrise? (unconfirmed)"),
]


def parse_pages(spec: str) -> list[int]:
    pages: list[int] = []
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            start, end = (int(v) for v in part.split("-", 1))
            pages.extend(range(start, end + 1))
        else:
            pages.append(int(part))
    return sorted(set(pages))


def _axis_spans(length: int, count: int, overlap: float) -> list[tuple[int, int]]:
    size = min(length, math.ceil(length / (count - (count - 1) * overlap)))
    if count == 1:
        return [(0, length)]
    spans = []
    for i in range(count):
        start = round(i * (length - size) / (count - 1))
        spans.append((start, min(length, start + size)))
    return spans


def tile_boxes(width: int, height: int, cols: int, rows: int, overlap: float) -> list[tuple[int, int, int, int]]:
    """Grid boxes covering every pixel; row-major order; half-open native-pixel boxes."""
    if cols < 1 or rows < 1 or cols > width or rows > height:
        raise ValueError("cols/rows must be >= 1 and not exceed the image size")
    if not 0.0 <= overlap < 0.5:
        raise ValueError("overlap must be in [0, 0.5)")
    xs = _axis_spans(width, cols, overlap)
    ys = _axis_spans(height, rows, overlap)
    return [(left, top, right, bottom) for top, bottom in ys for left, right in xs]


def _png(image: Image.Image) -> bytes:
    buf = io.BytesIO()
    image.save(buf, format="PNG", optimize=False)
    return buf.getvalue()


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def make_crops(pdf_path: Path, pages: list[int], out_dir: Path, *, cols: int = 2, rows: int = 2,
               overlap: float = 0.08, root: Path = ROOT) -> dict:
    out = ensure_private_path(out_dir, root)
    doc = fitz.open(pdf_path)
    for number in pages:  # validate everything before writing anything
        if not 1 <= number <= doc.page_count:
            raise ValueError(f"PDF page {number} out of range 1..{doc.page_count}")
        found = len(doc[number - 1].get_images(full=True))
        if found != 1:
            raise ValueError(f"PDF page {number}: expected exactly one embedded image, found {found}")
    out.mkdir(parents=True, exist_ok=True)
    manifest: dict[str, Any] = {
        "source_pdf_sha256": sha256_file(Path(pdf_path)),
        "coordinate_convention": "native image pixels; [left, top, right, bottom]; left/top inclusive, right/bottom exclusive",
        "preprocessing": "none (embedded stream copied as-is; tiles decoded once, cropped, saved as lossless PNG; no resampling)",
        "grid": {"cols": cols, "rows": rows, "overlap": overlap},
        "tool": {"pymupdf": fitz.VersionBind, "pillow": PIL.__version__},
        "pages": [],
    }
    for number in pages:
        page = doc[number - 1]
        xref = page.get_images(full=True)[0][0]
        info = next((i for i in page.get_image_info(xrefs=True) if i["xref"] == xref), {})
        extracted = doc.extract_image(xref)
        raw, ext = extracted["image"], extracted["ext"]
        full_name = f"p{number:03d}_full.{ext}"
        (out / full_name).write_bytes(raw)
        image = Image.open(io.BytesIO(raw))
        image.load()
        if image.size != (extracted["width"], extracted["height"]):
            raise ValueError(f"PDF page {number}: decoded size {image.size} differs from declared size")
        conversion = None
        if image.mode == "CMYK":
            image, conversion = image.convert("RGB"), "CMYK->RGB"
        entry = {
            "pdf_page": number,
            "rotation": page.rotation,
            "image_xref": xref,
            "image_transform": [round(v, 6) for v in info.get("transform", ())],
            "image_bbox_pt": [round(v, 3) for v in info.get("bbox", ())],
            "native_width": image.size[0],
            "native_height": image.size[1],
            "mode": image.mode,
            "colour_conversion": conversion,
            "full_image": full_name,
            "source_image_sha256": _sha(raw),
            "crops": [],
        }
        width, height = image.size
        for index, box in enumerate(tile_boxes(width, height, cols, rows, overlap)):
            r, c = divmod(index, cols)
            name = f"p{number:03d}_r{r + 1}c{c + 1}.png"
            data = _png(image.crop(box))
            (out / name).write_bytes(data)
            entry["crops"].append({
                "crop_id": f"p{number:03d}-r{r + 1}c{c + 1}",
                "file": name,
                "bbox_native_px": list(box),
                "sha256": _sha(data),
            })
        manifest["pages"].append(entry)
    (out / "crops-manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (out / "index.html").write_text(_review_sheet(manifest), encoding="utf-8")
    return manifest


def _review_sheet(manifest: dict) -> str:
    esc = html.escape
    parts = [
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>",
        "<meta name='viewport' content='width=device-width, initial-scale=1'>",
        "<title>Tithi Phase 0 crops (private)</title>",
        "<style>body{font-family:system-ui,sans-serif;margin:1rem;max-width:100%}"
        "img{max-width:100%;border:1px solid #888}.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:.75rem}"
        "figure{margin:0}figcaption{font:12px monospace}.warn{padding:.5rem;border:2px solid #b00}"
        "table{border-collapse:collapse}td,th{border:1px solid #888;padding:.2rem .5rem;text-align:left}</style></head><body>",
        "<p class='warn'><strong>Private source material.</strong> Do not upload, share or screenshot into issues or chats. "
        "Cite evidence in docs/SOURCE.md (Part B) as crop_id, date row, column (e.g. p035-r1c2, 30 Nov row, Tithi column); "
        "keep raw readings in .local/.</p>",
        f"<p>Source SHA-256 <code>{esc(manifest['source_pdf_sha256'])}</code>. {esc(manifest['coordinate_convention'])}.</p>",
        "<section><h2>Tokens to look for</h2><p>Known notation (docs/SOURCE.md Part B). Anything else on a daily page "
        "is new: add it to docs/SOURCE.md B.3 with crop_id, date row, column.</p><table><tr><th>Token</th><th>Meaning</th></tr>",
    ]
    parts.extend(f"<tr><td>{esc(token)}</td><td>{esc(meaning)}</td></tr>" for token, meaning in TOKENS_TO_LOOK_FOR)
    parts.append("</table></section>")
    parts.append("<nav><strong>Pages:</strong> " + " ".join(
        f"<a href='#pdf-{p['pdf_page']:03d}'>{p['pdf_page']}</a>" for p in manifest["pages"]) + "</nav>")
    for page in manifest["pages"]:
        number = page["pdf_page"]
        printed = f" · printed p. {number - PRINTED_OFFSET}?" if number in DAILY_PDF_PAGES else ""
        parts.append(f"<section id='pdf-{number:03d}'><h2>PDF page {number}{printed} "
                     f"({page['native_width']}×{page['native_height']} px)</h2>")
        parts.append(f"<p><a href='{esc(page['full_image'])}'>Open full native image</a> (zoom in the browser)</p>")
        parts.append(f"<img loading='lazy' src='{esc(page['full_image'])}' alt='PDF page {page['pdf_page']} full'>")
        parts.append("<div class='tiles'>")
        for crop in page["crops"]:
            parts.append(
                f"<figure><a href='{esc(crop['file'])}'><img loading='lazy' src='{esc(crop['file'])}' alt='{esc(crop['crop_id'])}'></a>"
                f"<figcaption>{esc(crop['crop_id'])} box {crop['bbox_native_px']}</figcaption></figure>"
            )
        parts.append("</div></section>")
    parts.append("</body></html>")
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--pdf", type=Path, default=DEFAULT_PDF)
    parser.add_argument("--pages", default=DEFAULT_PAGES, help="1-based PDF pages, e.g. 18,35-36")
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--grid", default="2x2", help="COLSxROWS")
    parser.add_argument("--overlap", type=float, default=0.08)
    args = parser.parse_args(argv)
    if not args.pdf.is_file():
        print(f"BLOCKED: source PDF not found at {args.pdf}")
        return 3
    cols, rows = (int(v) for v in args.grid.lower().split("x"))
    manifest = make_crops(args.pdf, parse_pages(args.pages), args.out, cols=cols, rows=rows, overlap=args.overlap)
    crop_count = sum(len(p["crops"]) for p in manifest["pages"])
    print(f"pages={len(manifest['pages'])} crops={crop_count} grid={cols}x{rows} overlap={args.overlap}")
    print(f"written to ignored path: {ensure_private_path(args.out).relative_to(ROOT)} (open index.html locally)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
