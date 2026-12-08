"""Synthetic-only tests for the Phase 0 inventory and crop tools.

No real source material is used: every PDF here is generated in a temp directory.
"""
import hashlib
import io
import json
import sys
from pathlib import Path

import fitz  # PyMuPDF
import pytest
from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts" / "dev"
sys.path.insert(0, str(SCRIPTS))

import phase0_crops as crops  # noqa: E402
import phase0_inventory as inv  # noqa: E402


def _pattern_image(width: int, height: int) -> Image.Image:
    img = Image.new("RGB", (width, height))
    img.putdata([(x % 256, y % 256, (x * 7 + y * 13) % 256) for y in range(height) for x in range(width)])
    return img


def _png_bytes(img: Image.Image) -> bytes:
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


@pytest.fixture()
def synthetic(tmp_path):
    """Page 1: one 300x200 image. Page 2: two images. Page 3: no image, text 'ABC'."""
    src = _pattern_image(300, 200)
    doc = fitz.open()
    p1 = doc.new_page(width=600, height=400)
    p1.insert_image(p1.rect, stream=_png_bytes(src))
    p2 = doc.new_page(width=600, height=400)
    p2.insert_image(fitz.Rect(0, 0, 300, 200), stream=_png_bytes(_pattern_image(30, 20)))
    p2.insert_image(fitz.Rect(300, 200, 600, 400), stream=_png_bytes(_pattern_image(40, 10)))
    p3 = doc.new_page(width=600, height=400)
    p3.insert_text((50, 50), "ABC")
    root = tmp_path / "repo"
    (root / ".local" / "source").mkdir(parents=True)
    pdf = root / ".local" / "source" / "synthetic.pdf"
    doc.save(pdf)
    return {"root": root, "pdf": pdf, "src": src}


# --- inventory -------------------------------------------------------------

def test_inventory_counts_and_hash(synthetic):
    pdf = synthetic["pdf"]
    expected = hashlib.sha256(pdf.read_bytes()).hexdigest()
    data = inv.inventory(pdf)
    assert data["sha256"] == expected
    assert data["bytes"] == pdf.stat().st_size
    assert data["page_count"] == 3
    assert [p["image_count"] for p in data["pages"]] == [1, 2, 0]
    assert [p["pdf_page"] for p in data["pages"]] == [1, 2, 3]
    assert data["pages"][0]["images"][0]["width"] == 300
    assert data["pages"][0]["images"][0]["height"] == 200
    assert [p["text_chars"] for p in data["pages"]] == [0, 0, 3]


def test_summary_reports_match_and_mismatch(synthetic):
    data = inv.inventory(synthetic["pdf"])
    ok = inv.summarise(data, expected_sha256=data["sha256"])
    assert ok["hash_match"] is True
    assert ok["pages_not_one_image"] == [2, 3]
    assert ok["total_text_chars"] == 3
    bad = inv.summarise(data, expected_sha256="0" * 64)
    assert bad["hash_match"] is False
    assert inv.summarise(data, expected_sha256=None)["hash_match"] is None


def test_summary_contains_no_text_content(synthetic):
    summary = inv.summarise(inv.inventory(synthetic["pdf"]), expected_sha256=None)
    assert "ABC" not in json.dumps(summary)


def test_private_output_guard(synthetic):
    root = synthetic["root"]
    assert inv.ensure_private_path(root / ".local" / "inventory" / "x.json", root)
    with pytest.raises(ValueError):
        inv.ensure_private_path(root / "data" / "x.json", root)
    with pytest.raises(ValueError):
        inv.ensure_private_path(root / ".local" / ".." / "docs" / "x.json", root)
    with pytest.raises(ValueError):
        inv.ensure_private_path(root / "private" / "x.json", root)  # legacy folder no longer accepted


# --- tiles -----------------------------------------------------------------

@pytest.mark.parametrize("w,h,cols,rows,overlap", [(300, 200, 2, 2, 0.08), (2293, 1574, 2, 2, 0.08), (101, 37, 3, 2, 0.1), (50, 50, 1, 1, 0.0)])
def test_tile_boxes_cover_every_pixel_within_bounds(w, h, cols, rows, overlap):
    boxes = crops.tile_boxes(w, h, cols, rows, overlap)
    assert len(boxes) == cols * rows
    for left, top, right, bottom in boxes:
        assert 0 <= left < right <= w and 0 <= top < bottom <= h
    # Grid coverage on each axis: union of [left,right) spans 0..w, of [top,bottom) spans 0..h, no gaps.
    xs = sorted({(b[0], b[2]) for b in boxes})
    ys = sorted({(b[1], b[3]) for b in boxes})
    assert xs[0][0] == 0 and max(r for _, r in xs) == w
    assert ys[0][0] == 0 and max(b for _, b in ys) == h
    for (l1, r1), (l2, r2) in zip(xs, xs[1:]):
        assert l2 <= r1, "gap between columns"
    for (t1, b1), (t2, b2) in zip(ys, ys[1:]):
        assert t2 <= b1, "gap between rows"
    if overlap > 0 and cols > 1:
        assert xs[1][0] < xs[0][1], "expected horizontal overlap"


def test_tile_boxes_rejects_bad_args():
    with pytest.raises(ValueError):
        crops.tile_boxes(100, 100, 0, 1, 0.1)
    with pytest.raises(ValueError):
        crops.tile_boxes(100, 100, 2, 2, 0.6)


# --- crops -----------------------------------------------------------------

def test_crops_are_lossless_native_regions(synthetic):
    root, pdf, src = synthetic["root"], synthetic["pdf"], synthetic["src"]
    out = root / ".local" / "crops"
    manifest = crops.make_crops(pdf, [1], out, cols=2, rows=2, overlap=0.08, root=root)
    page = manifest["pages"][0]
    assert page["pdf_page"] == 1
    assert (page["native_width"], page["native_height"]) == (300, 200)
    full = out / page["full_image"]
    doc = fitz.open(pdf)
    raw = doc.extract_image(doc[0].get_images(full=True)[0][0])["image"]
    assert full.read_bytes() == raw, "full image must be the embedded stream, byte for byte"
    assert page["source_image_sha256"] == hashlib.sha256(raw).hexdigest()
    assert len(page["crops"]) == 4
    for c in page["crops"]:
        left, top, right, bottom = c["bbox_native_px"]
        tile = Image.open(out / c["file"]).convert("RGB")
        assert tile.size == (right - left, bottom - top)
        assert tile.tobytes() == src.crop((left, top, right, bottom)).tobytes()
        assert c["sha256"] == hashlib.sha256((out / c["file"]).read_bytes()).hexdigest()
    assert manifest["preprocessing"].startswith("none")
    assert (out / "crops-manifest.json").is_file()
    html = (out / "index.html").read_text(encoding="utf-8")
    assert "http://" not in html and "https://" not in html, "review sheet must not load remote resources"


def test_crops_rerun_is_idempotent(synthetic):
    root, pdf = synthetic["root"], synthetic["pdf"]
    out = root / ".local" / "crops"
    first = crops.make_crops(pdf, [1], out, cols=2, rows=2, overlap=0.08, root=root)
    second = crops.make_crops(pdf, [1], out, cols=2, rows=2, overlap=0.08, root=root)
    assert [c["sha256"] for c in first["pages"][0]["crops"]] == [c["sha256"] for c in second["pages"][0]["crops"]]


def test_crops_refuse_pages_without_exactly_one_image(synthetic):
    root, pdf = synthetic["root"], synthetic["pdf"]
    with pytest.raises(ValueError):
        crops.make_crops(pdf, [2], root / ".local" / "crops", cols=2, rows=2, overlap=0.08, root=root)
    with pytest.raises(ValueError):
        crops.make_crops(pdf, [3], root / ".local" / "crops", cols=2, rows=2, overlap=0.08, root=root)
    with pytest.raises(ValueError):
        crops.make_crops(pdf, [9], root / ".local" / "crops", cols=2, rows=2, overlap=0.08, root=root)


def test_crops_validate_all_pages_before_writing(synthetic):
    root, pdf = synthetic["root"], synthetic["pdf"]
    out = root / ".local" / "crops"
    with pytest.raises(ValueError):
        crops.make_crops(pdf, [1, 2], out, cols=2, rows=2, overlap=0.08, root=root)
    assert not out.exists() or not any(out.iterdir()), "no partial output when a later page is invalid"


def test_crops_refuse_output_outside_private(synthetic):
    root, pdf = synthetic["root"], synthetic["pdf"]
    with pytest.raises(ValueError):
        crops.make_crops(pdf, [1], root / "data" / "crops", cols=2, rows=2, overlap=0.08, root=root)


# --- review sheet ------------------------------------------------------------

def _manifest(pages: list[int]) -> dict:
    """Minimal synthetic manifest: enough for the review sheet, no image files."""
    return {
        "source_pdf_sha256": "0" * 64,
        "coordinate_convention": "native image pixels",
        "pages": [
            {
                "pdf_page": n,
                "native_width": 10,
                "native_height": 10,
                "full_image": f"p{n:03d}_full.jpeg",
                "crops": [{"crop_id": f"p{n:03d}-r1c1", "file": f"p{n:03d}_r1c1.png", "bbox_native_px": [0, 0, 10, 10]}],
            }
            for n in pages
        ],
    }


def test_default_pages_cover_every_daily_page():
    # Printed pp. 16-41 are PDF 18-43 (SOURCE.md C-02, unconfirmed); all 26 must be cropped.
    assert set(range(18, 44)) <= set(crops.parse_pages(crops.DEFAULT_PAGES))


def test_review_sheet_links_to_every_page():
    sheet = crops._review_sheet(_manifest([4, 35, 98]))
    for n in (4, 35, 98):
        assert f"id='pdf-{n:03d}'" in sheet
        assert f"href='#pdf-{n:03d}'" in sheet


def test_review_sheet_marks_printed_page_unconfirmed_on_daily_pages_only():
    sheet = crops._review_sheet(_manifest([35, 98]))
    assert "printed p. 33?" in sheet
    assert "printed p. 96" not in sheet


def test_review_sheet_lists_known_tokens_to_look_for():
    sheet = crops._review_sheet(_manifest([35]))
    for token in ("ಬೆ.", "ಹ.", "ಸಾ.", "ರಾ.", "ಬೆ.ಝಾ", "ದಿನಪೂರ್ತಿ", "ಉಪರಿ", "ವಾ."):
        assert token in sheet, token
    assert "B.3" in sheet, "new tokens go to docs/SOURCE.md B.3"
    assert "http://" not in sheet and "https://" not in sheet


def test_review_sheet_marks_only_unconfirmed_tokens():
    # Owner decision 2026-11-29: no "(owner)" tags; flag only what is still unconfirmed.
    sheet = crops._review_sheet(_manifest([35]))
    assert "(owner)" not in sheet
    assert "(unconfirmed)" in sheet


def test_review_sheet_uses_date_row_column_evidence_format():
    sheet = crops._review_sheet(_manifest([35]))
    assert "crop_id, date row, column" in sheet
    assert "crop_id and box only" not in sheet
