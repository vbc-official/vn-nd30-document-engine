#!/usr/bin/env python3
"""Pure Python stdlib OOXML (.docx) compliance auditor for Nghi dinh 30/2020/ND-CP.

Inspects word/document.xml, word/styles.xml, and word/header*.xml inside any .docx
without external dependencies.
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from dataclasses import asdict, dataclass
from pathlib import Path
from xml.etree import ElementTree as ET

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"

TWIPS_PER_MM = 56.6929133858


def w_tag(name: str) -> str:
    return f"{{{W_NS}}}{name}"


def r_tag(name: str) -> str:
    return f"{{{R_NS}}}{name}"


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


def _twips_to_mm(twips: int) -> float:
    return round(twips / TWIPS_PER_MM, 1)


def _extract_header_text(xml_bytes: bytes) -> tuple[bool, bool, str]:
    root = ET.fromstring(xml_bytes)
    has_page_field = False
    is_centered = False
    text_parts: list[str] = []

    for p in root.findall(f".//{w_tag('p')}"):
        jc = p.find(f"{w_tag('pPr')}/{w_tag('jc')}")
        if jc is not None and jc.get(w_tag("val")) == "center":
            is_centered = True
        for instr in p.findall(f".//{w_tag('instrText')}"):
            if instr.text and "PAGE" in instr.text.upper():
                has_page_field = True
        for fld in p.findall(f".//{w_tag('fldSimple')}"):
            instr_attr = fld.get(w_tag("instr"), "")
            if "PAGE" in instr_attr.upper():
                has_page_field = True
        for t in p.findall(f".//{w_tag('t')}"):
            if t.text:
                text_parts.append(t.text)

    return has_page_field, is_centered, "".join(text_parts).strip()


def audit_docx(docx_path: Path) -> list[CheckResult]:
    results: list[CheckResult] = []
    if not docx_path.is_file():
        return [CheckResult("file_exists", False, f"File not found: {docx_path}")]

    try:
        with zipfile.ZipFile(docx_path, "r") as zf:
            names = set(zf.namelist())
            if "word/document.xml" not in names:
                return [CheckResult("ooxml_structure", False, "Missing word/document.xml")]

            doc_root = ET.fromstring(zf.read("word/document.xml"))
            styles_root = ET.fromstring(zf.read("word/styles.xml")) if "word/styles.xml" in names else None
            rels_root = (
                ET.fromstring(zf.read("word/_rels/document.xml.rels"))
                if "word/_rels/document.xml.rels" in names
                else None
            )

            # 1. Paper size A4 (210mm x 297mm -> ~11906 x 16838 twips)
            sect_pr = doc_root.find(f".//{w_tag('sectPr')}")
            if sect_pr is None:
                results.append(CheckResult("page_size_a4", False, "Missing w:sectPr"))
                return results

            pg_sz = sect_pr.find(w_tag("pgSz"))
            if pg_sz is not None:
                w_val = int(pg_sz.get(w_tag("w"), "0"))
                h_val = int(pg_sz.get(w_tag("h"), "0"))
                a4_ok = (11850 <= w_val <= 11960) and (16780 <= h_val <= 16900)
                results.append(
                    CheckResult(
                        "page_size_a4",
                        a4_ok,
                        f"{_twips_to_mm(w_val)}mm x {_twips_to_mm(h_val)}mm ({w_val}x{h_val} twips)",
                    )
                )
            else:
                results.append(CheckResult("page_size_a4", False, "Missing w:pgSz"))

            # 2. Margins (Top 20-25mm, Bottom 20-25mm, Left 30-35mm, Right 15-20mm)
            pg_mar = sect_pr.find(w_tag("pgMar"))
            if pg_mar is not None:
                top_mm = _twips_to_mm(int(pg_mar.get(w_tag("top"), "0")))
                bottom_mm = _twips_to_mm(int(pg_mar.get(w_tag("bottom"), "0")))
                left_mm = _twips_to_mm(int(pg_mar.get(w_tag("left"), "0")))
                right_mm = _twips_to_mm(int(pg_mar.get(w_tag("right"), "0")))
                margins_ok = (
                    20.0 <= top_mm <= 25.0
                    and 20.0 <= bottom_mm <= 25.0
                    and 30.0 <= left_mm <= 35.0
                    and 15.0 <= right_mm <= 20.0
                )
                results.append(
                    CheckResult(
                        "margins_nd30",
                        margins_ok,
                        f"Top={top_mm}mm, Bottom={bottom_mm}mm, Left={left_mm}mm, Right={right_mm}mm",
                    )
                )
            else:
                results.append(CheckResult("margins_nd30", False, "Missing w:pgMar"))

            # 3. Font family (Times New Roman)
            fonts_found: set[str] = set()
            for root in (doc_root, styles_root):
                if root is None:
                    continue
                for rf in root.findall(f".//{w_tag('rFonts')}"):
                    for attr in ("ascii", "hAnsi", "cs"):
                        val = rf.get(w_tag(attr))
                        if val:
                            fonts_found.add(val)
            font_ok = bool(fonts_found) and all(f == "Times New Roman" for f in fonts_found)
            results.append(
                CheckResult(
                    "font_times_new_roman",
                    font_ok,
                    f"Fonts: {', '.join(sorted(fonts_found)) or 'none'}",
                )
            )

            # 4. Body font size (13pt or 14pt -> 26 or 28 half-points)
            body_sizes: set[int] = set()
            if styles_root is not None:
                for sz in styles_root.findall(f".//{w_tag('sz')}"):
                    val = sz.get(w_tag("val"))
                    if val and val.isdigit():
                        body_sizes.add(int(val))
            for p in doc_root.findall(f".//{w_tag('body')}/{w_tag('p')}"):
                for sz in p.findall(f".//{w_tag('sz')}"):
                    val = sz.get(w_tag("val"))
                    if val and val.isdigit():
                        v = int(val)
                        if v >= 24:
                            body_sizes.add(v)
            size_ok = any(s in (26, 28) for s in body_sizes)
            pts = ", ".join(f"{s / 2:.1f}pt" for s in sorted(body_sizes)) or "none"
            results.append(CheckResult("body_font_size_13_14pt", size_ok, f"Detected sizes: {pts}"))

            # 5. Page numbering (top center, hidden on page 1 via titlePg)
            title_pg = sect_pr.find(w_tag("titlePg")) is not None
            rel_map: dict[str, str] = {}
            if rels_root is not None:
                for rel in rels_root.findall(f"{{{REL_NS}}}Relationship"):
                    rid = rel.get("Id", "")
                    target = rel.get("Target", "")
                    rel_map[rid] = target

            default_hdr_ok = False
            first_hdr_clean = True
            hdr_detail_parts: list[str] = [f"titlePg={title_pg}"]

            for href in sect_pr.findall(w_tag("headerReference")):
                htype = href.get(w_tag("type"), "default")
                rid = href.get(r_tag("id"), "")
                target = rel_map.get(rid, "")
                part_name = target if target.startswith("word/") else f"word/{target.lstrip('/')}"
                if part_name in names:
                    has_page, centered, txt = _extract_header_text(zf.read(part_name))
                    if htype == "default":
                        default_hdr_ok = has_page and centered
                        hdr_detail_parts.append(f"default({part_name}: page={has_page}, center={centered})")
                    elif htype == "first":
                        first_hdr_clean = not has_page and txt == ""
                        hdr_detail_parts.append(f"first({part_name}: empty={first_hdr_clean})")

            page_num_ok = title_pg and default_hdr_ok and first_hdr_clean
            results.append(CheckResult("page_numbering_nd30", page_num_ok, "; ".join(hdr_detail_parts)))

    except zipfile.BadZipFile:
        results.append(CheckResult("ooxml_structure", False, "Invalid ZIP/.docx archive"))

    return results


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Audit a .docx file against Nghi dinh 30/2020/ND-CP layout rules."
    )
    parser.add_argument("docx", help="Path to the .docx file to audit")
    parser.add_argument("--json", action="store_true", help="Emit JSON report")
    args = parser.parse_args(argv)

    results = audit_docx(Path(args.docx))
    all_passed = all(r.passed for r in results)

    if args.json:
        print(json.dumps({"passed": all_passed, "checks": [asdict(r) for r in results]}, indent=2))
    else:
        for r in results:
            status = "PASS" if r.passed else "FAIL"
            print(f"[{status}] {r.name}: {r.detail}")
        print(f"Summary: {'ALL CHECKS PASSED' if all_passed else 'AUDIT FAILED'}")

    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
