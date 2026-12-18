#!/usr/bin/env python3
"""Pure Python stdlib OOXML (.docx) builder conforming to Nghi dinh 30/2020/ND-CP.

Zero external dependencies (uses only zipfile + xml.etree.ElementTree).
"""

from __future__ import annotations

import argparse
import json
import sys
import zipfile
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
XML_NS = "http://www.w3.org/XML/1998/namespace"

# A4 dimensions and Nghi dinh 30/2020/ND-CP margins in twips (1 mm = 56.6929 twips)
A4_WIDTH_TWIPS = "11906"   # 210mm
A4_HEIGHT_TWIPS = "16838"  # 297mm
MARGIN_TOP_TWIPS = "1247"     # 22mm (spec: 20-25mm)
MARGIN_BOTTOM_TWIPS = "1247"  # 22mm (spec: 20-25mm)
MARGIN_LEFT_TWIPS = "1814"    # 32mm (spec: 30-35mm)
MARGIN_RIGHT_TWIPS = "1021"   # 18mm (spec: 15-20mm)
HEADER_DIST_TWIPS = "709"     # 12.5mm
FOOTER_DIST_TWIPS = "709"     # 12.5mm

ET.register_namespace("w", W_NS)
ET.register_namespace("r", R_NS)


def w_tag(name: str) -> str:
    return f"{{{W_NS}}}{name}"


def r_tag(name: str) -> str:
    return f"{{{R_NS}}}{name}"


def _xml_bytes(elem: ET.Element) -> bytes:
    return ET.tostring(elem, encoding="utf-8", xml_declaration=True)


def _add_rpr(
    parent: ET.Element,
    *,
    sz: int = 28,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    color: str = "000000",
    font: str = "Times New Roman",
) -> ET.Element:
    rpr = ET.SubElement(parent, w_tag("rPr"))
    rfonts = ET.SubElement(rpr, w_tag("rFonts"))
    rfonts.set(w_tag("ascii"), font)
    rfonts.set(w_tag("hAnsi"), font)
    rfonts.set(w_tag("cs"), font)
    if bold:
        ET.SubElement(rpr, w_tag("b"))
    if italic:
        ET.SubElement(rpr, w_tag("i"))
    if underline:
        u = ET.SubElement(rpr, w_tag("u"))
        u.set(w_tag("val"), "single")
    col = ET.SubElement(rpr, w_tag("color"))
    col.set(w_tag("val"), color)
    sz_el = ET.SubElement(rpr, w_tag("sz"))
    sz_el.set(w_tag("val"), str(sz))
    szcs_el = ET.SubElement(rpr, w_tag("szCs"))
    szcs_el.set(w_tag("val"), str(sz))
    return rpr


def _add_run(
    p: ET.Element,
    text: str,
    *,
    sz: int = 28,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
) -> ET.Element:
    r = ET.SubElement(p, w_tag("r"))
    _add_rpr(r, sz=sz, bold=bold, italic=italic, underline=underline)
    t = ET.SubElement(r, w_tag("t"))
    if text.startswith(" ") or text.endswith(" "):
        t.set(f"{{{XML_NS}}}space", "preserve")
    t.text = text
    return r


def _add_paragraph(
    parent: ET.Element,
    text: str = "",
    *,
    align: str = "left",
    sz: int = 28,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    space_before: int = 0,
    space_after: int = 120,
    first_line: int = 0,
    line: int = 276,
    bold_prefix: str = "",
) -> ET.Element:
    p = ET.SubElement(parent, w_tag("p"))
    ppr = ET.SubElement(p, w_tag("pPr"))
    spacing = ET.SubElement(ppr, w_tag("spacing"))
    spacing.set(w_tag("before"), str(space_before))
    spacing.set(w_tag("after"), str(space_after))
    spacing.set(w_tag("line"), str(line))
    spacing.set(w_tag("lineRule"), "auto")
    if first_line:
        ind = ET.SubElement(ppr, w_tag("ind"))
        ind.set(w_tag("firstLine"), str(first_line))
    jc = ET.SubElement(ppr, w_tag("jc"))
    jc.set(w_tag("val"), align)

    if bold_prefix and text.startswith(bold_prefix):
        _add_run(p, bold_prefix, sz=sz, bold=True, italic=italic, underline=underline)
        rest = text[len(bold_prefix):]
        if rest:
            _add_run(p, rest, sz=sz, bold=bold, italic=italic, underline=underline)
    elif text:
        _add_run(p, text, sz=sz, bold=bold, italic=italic, underline=underline)
    return p


def _set_borderless_table(tbl: ET.Element, col_widths: list[int]) -> None:
    tblpr = ET.SubElement(tbl, w_tag("tblPr"))
    tblw = ET.SubElement(tblpr, w_tag("tblW"))
    tblw.set(w_tag("w"), str(sum(col_widths)))
    tblw.set(w_tag("type"), "dxa")
    borders = ET.SubElement(tblpr, w_tag("tblBorders"))
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = ET.SubElement(borders, w_tag(side))
        b.set(w_tag("val"), "none")
        b.set(w_tag("sz"), "0")
        b.set(w_tag("space"), "0")
        b.set(w_tag("color"), "auto")
    grid = ET.SubElement(tbl, w_tag("tblGrid"))
    for w in col_widths:
        gc = ET.SubElement(grid, w_tag("gridCol"))
        gc.set(w_tag("w"), str(w))


def _add_cell(tr: ET.Element, width: int) -> ET.Element:
    tc = ET.SubElement(tr, w_tag("tc"))
    tcpr = ET.SubElement(tc, w_tag("tcPr"))
    tcw = ET.SubElement(tcpr, w_tag("tcW"))
    tcw.set(w_tag("w"), str(width))
    tcw.set(w_tag("type"), "dxa")
    return tc


def _build_content_types() -> bytes:
    types = ET.Element("Types", xmlns=CT_NS)
    for ext, ctype in (
        ("rels", "application/vnd.openxmlformats-package.relationships+xml"),
        ("xml", "application/xml"),
    ):
        d = ET.SubElement(types, "Default")
        d.set("Extension", ext)
        d.set("ContentType", ctype)

    overrides = (
        ("/word/document.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"),
        ("/word/styles.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"),
        ("/word/header1.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"),
        ("/word/header2.xml", "application/vnd.openxmlformats-officedocument.wordprocessingml.header+xml"),
    )
    for part, ctype in overrides:
        o = ET.SubElement(types, "Override")
        o.set("PartName", part)
        o.set("ContentType", ctype)
    return _xml_bytes(types)


def _build_root_rels() -> bytes:
    rels = ET.Element("Relationships", xmlns=REL_NS)
    rel = ET.SubElement(rels, "Relationship")
    rel.set("Id", "rId1")
    rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument")
    rel.set("Target", "word/document.xml")
    return _xml_bytes(rels)


def _build_document_rels() -> bytes:
    rels = ET.Element("Relationships", xmlns=REL_NS)
    items = (
        ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles", "styles.xml"),
        ("rId2", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header", "header1.xml"),
        ("rId3", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/header", "header2.xml"),
    )
    for rid, rtype, target in items:
        rel = ET.SubElement(rels, "Relationship")
        rel.set("Id", rid)
        rel.set("Type", rtype)
        rel.set("Target", target)
    return _xml_bytes(rels)


def _build_styles(body_sz_hp: int) -> bytes:
    styles = ET.Element(w_tag("styles"))
    doc_defaults = ET.SubElement(styles, w_tag("docDefaults"))
    rpr_default = ET.SubElement(doc_defaults, w_tag("rPrDefault"))
    _add_rpr(rpr_default, sz=body_sz_hp, font="Times New Roman", color="000000")

    style = ET.SubElement(styles, w_tag("style"))
    style.set(w_tag("type"), "paragraph")
    style.set(w_tag("default"), "1")
    style.set(w_tag("styleId"), "Normal")
    name = ET.SubElement(style, w_tag("name"))
    name.set(w_tag("val"), "Normal")
    _add_rpr(style, sz=body_sz_hp, font="Times New Roman", color="000000")
    return _xml_bytes(styles)


def _build_default_header() -> bytes:
    """Centered Arabic page number at top (pages 2+)."""
    hdr = ET.Element(w_tag("hdr"))
    p = ET.SubElement(hdr, w_tag("p"))
    ppr = ET.SubElement(p, w_tag("pPr"))
    jc = ET.SubElement(ppr, w_tag("jc"))
    jc.set(w_tag("val"), "center")

    r1 = ET.SubElement(p, w_tag("r"))
    _add_rpr(r1, sz=26)
    fld_begin = ET.SubElement(r1, w_tag("fldChar"))
    fld_begin.set(w_tag("fldCharType"), "begin")

    r2 = ET.SubElement(p, w_tag("r"))
    _add_rpr(r2, sz=26)
    instr = ET.SubElement(r2, w_tag("instrText"))
    instr.set(f"{{{XML_NS}}}space", "preserve")
    instr.text = " PAGE "

    r3 = ET.SubElement(p, w_tag("r"))
    _add_rpr(r3, sz=26)
    fld_sep = ET.SubElement(r3, w_tag("fldChar"))
    fld_sep.set(w_tag("fldCharType"), "separate")

    r4 = ET.SubElement(p, w_tag("r"))
    _add_rpr(r4, sz=26)
    t = ET.SubElement(r4, w_tag("t"))
    t.text = "2"

    r5 = ET.SubElement(p, w_tag("r"))
    _add_rpr(r5, sz=26)
    fld_end = ET.SubElement(r5, w_tag("fldChar"))
    fld_end.set(w_tag("fldCharType"), "end")
    return _xml_bytes(hdr)


def _build_first_page_header() -> bytes:
    """Empty first-page header (ND 30 hides page number on page 1)."""
    hdr = ET.Element(w_tag("hdr"))
    ET.SubElement(hdr, w_tag("p"))
    return _xml_bytes(hdr)


def build_document_xml(data: dict[str, Any]) -> bytes:
    font_size_pt = int(data.get("font_size_pt", 14))
    if font_size_pt not in (13, 14):
        font_size_pt = 14
    body_sz_hp = font_size_pt * 2

    doc = ET.Element(w_tag("document"))
    body = ET.SubElement(doc, w_tag("body"))

    # Printable width: 11906 - 1814 - 1021 = 9071 twips
    col_left = 3810
    col_right = 5261

    # 1. Header block (2-column borderless table)
    hdr_tbl = ET.SubElement(body, w_tag("tbl"))
    _set_borderless_table(hdr_tbl, [col_left, col_right])
    tr = ET.SubElement(hdr_tbl, w_tag("tr"))

    tc_left = _add_cell(tr, col_left)
    governing = str(data.get("governing_org", "")).strip()
    if governing:
        _add_paragraph(tc_left, governing.upper(), align="center", sz=24, bold=False, space_after=40)
    issuing = str(data.get("issuing_org", "CƠ QUAN BAN HÀNH")).strip()
    _add_paragraph(tc_left, issuing.upper(), align="center", sz=26, bold=True, space_after=20)
    _add_paragraph(tc_left, "──────────", align="center", sz=20, bold=False, space_after=60)
    doc_number = str(data.get("doc_number", "01/QĐ-VBC")).strip()
    _add_paragraph(tc_left, f"Số: {doc_number}", align="center", sz=26, bold=False, space_after=120)

    tc_right = _add_cell(tr, col_right)
    _add_paragraph(
        tc_right,
        "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM",
        align="center",
        sz=25,
        bold=True,
        space_after=40,
    )
    _add_paragraph(
        tc_right,
        "Độc lập - Tự do - Hạnh phúc",
        align="center",
        sz=27,
        bold=True,
        underline=True,
        space_after=80,
    )
    location = str(data.get("location", "Hà Nội")).strip()
    date_str = str(data.get("date_str", "ngày 01 tháng 01 năm 2026")).strip()
    _add_paragraph(
        tc_right,
        f"{location}, {date_str}",
        align="center",
        sz=26,
        italic=True,
        space_after=120,
    )

    # 2. Document type & Subject
    doc_type = str(data.get("doc_type", "")).strip()
    if doc_type:
        _add_paragraph(
            body,
            doc_type.upper(),
            align="center",
            sz=body_sz_hp,
            bold=True,
            space_before=200,
            space_after=40,
        )
    subject = str(data.get("subject", "")).strip()
    if subject:
        _add_paragraph(
            body,
            subject,
            align="center",
            sz=body_sz_hp,
            bold=True,
            space_before=40 if doc_type else 200,
            space_after=40,
        )
        _add_paragraph(
            body,
            "────────────",
            align="center",
            sz=20,
            bold=False,
            space_before=0,
            space_after=180,
        )

    # 3. Body paragraphs
    for item in data.get("body_paragraphs", []):
        if isinstance(item, str):
            _add_paragraph(
                body,
                item,
                align="both",
                sz=body_sz_hp,
                first_line=567,
                space_after=120,
            )
        elif isinstance(item, dict):
            _add_paragraph(
                body,
                str(item.get("text", "")),
                align=str(item.get("align", "both")),
                sz=body_sz_hp,
                bold=bool(item.get("bold", False)),
                italic=bool(item.get("italic", False)),
                first_line=567 if item.get("indent", True) else 0,
                space_before=120 if item.get("bold", False) and not item.get("indent", True) else 0,
                space_after=120,
                bold_prefix=str(item.get("bold_prefix", "")),
            )

    # 4. Closing block: Recipients (left) & Signature (right)
    ftr_tbl = ET.SubElement(body, w_tag("tbl"))
    _set_borderless_table(ftr_tbl, [4350, 4721])
    ftr_tr = ET.SubElement(ftr_tbl, w_tag("tr"))

    tc_rec = _add_cell(ftr_tr, 4350)
    _add_paragraph(tc_rec, "Nơi nhận:", align="left", sz=24, bold=True, italic=True, space_before=180, space_after=40)
    for rec in data.get("recipients", ["Lưu: VT."]):
        _add_paragraph(tc_rec, f"- {rec}", align="left", sz=22, space_after=20, line=240)

    tc_sig = _add_cell(ftr_tr, 4721)
    signer_role = str(data.get("signer_role", "GIÁM ĐỐC")).strip()
    signer_name = str(data.get("signer_name", "Nguyễn Văn A")).strip()
    _add_paragraph(tc_sig, signer_role.upper(), align="center", sz=body_sz_hp, bold=True, space_before=180, space_after=600)
    _add_paragraph(tc_sig, signer_name, align="center", sz=body_sz_hp, bold=True, space_before=240, space_after=0)

    # 5. Section Properties (A4, ND 30 margins, differentFirstPage header)
    sect_pr = ET.SubElement(body, w_tag("sectPr"))
    hdr_default = ET.SubElement(sect_pr, w_tag("headerReference"))
    hdr_default.set(w_tag("type"), "default")
    hdr_default.set(r_tag("id"), "rId2")

    hdr_first = ET.SubElement(sect_pr, w_tag("headerReference"))
    hdr_first.set(w_tag("type"), "first")
    hdr_first.set(r_tag("id"), "rId3")

    pg_sz = ET.SubElement(sect_pr, w_tag("pgSz"))
    pg_sz.set(w_tag("w"), A4_WIDTH_TWIPS)
    pg_sz.set(w_tag("h"), A4_HEIGHT_TWIPS)

    pg_mar = ET.SubElement(sect_pr, w_tag("pgMar"))
    pg_mar.set(w_tag("top"), MARGIN_TOP_TWIPS)
    pg_mar.set(w_tag("right"), MARGIN_RIGHT_TWIPS)
    pg_mar.set(w_tag("bottom"), MARGIN_BOTTOM_TWIPS)
    pg_mar.set(w_tag("left"), MARGIN_LEFT_TWIPS)
    pg_mar.set(w_tag("header"), HEADER_DIST_TWIPS)
    pg_mar.set(w_tag("footer"), FOOTER_DIST_TWIPS)
    pg_mar.set(w_tag("gutter"), "0")

    ET.SubElement(sect_pr, w_tag("titlePg"))
    return _xml_bytes(doc)


def build_docx(data: dict[str, Any], output_path: Path) -> Path:
    font_size_pt = int(data.get("font_size_pt", 14))
    body_sz_hp = (font_size_pt if font_size_pt in (13, 14) else 14) * 2
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with zipfile.ZipFile(output_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("[Content_Types].xml", _build_content_types())
        zf.writestr("_rels/.rels", _build_root_rels())
        zf.writestr("word/_rels/document.xml.rels", _build_document_rels())
        zf.writestr("word/styles.xml", _build_styles(body_sz_hp))
        zf.writestr("word/header1.xml", _build_default_header())
        zf.writestr("word/header2.xml", _build_first_page_header())
        zf.writestr("word/document.xml", build_document_xml(data))
    return output_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Build a Nghi dinh 30/2020/ND-CP compliant .docx from JSON using pure Python stdlib."
    )
    parser.add_argument("-i", "--input", required=True, help="Path to input JSON document spec")
    parser.add_argument("-o", "--output", required=True, help="Path to output .docx file")
    args = parser.parse_args(argv)

    in_path = Path(args.input)
    if not in_path.is_file():
        print(f"[ERROR] Input file not found: {in_path}", file=sys.stderr)
        return 1

    data = json.loads(in_path.read_text(encoding="utf-8"))
    out_path = build_docx(data, Path(args.output))
    print(f"[OK] Built ND30 .docx: {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
