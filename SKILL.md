---
name: vn-nd30-document-engine
description: Formats, builds, audits, and exports Vietnamese administrative documents (.docx and A4 HTML) conforming to Nghi dinh 30/2020/ND-CP using zero-dependency Python 3.12 stdlib OOXML, Node.js v26, Bash, and PowerShell. Use when generating Quyet dinh, Cong van, Thong bao, To trinh, Bao cao, or auditing .docx files for ND 30 layout compliance.
---

# vn-nd30-document-engine

Zero-dependency formatting and compliance engine for Vietnamese administrative documents under **Nghi dinh 30/2020/ND-CP**.

## When to Use

- Building A4 `.docx` files (`Quyet dinh`, `Cong van`, `Thong bao`, `To trinh`, `Bao cao`, `Bien ban`) with `Quoc hieu & Tieu ngu`, `Ten co quan`, `So/ky hieu`, `Dia danh & ngay thang`, `Noi dung`, `Noi nhan`, and `Chu ky`.
- Auditing an existing `.docx` file for Nghi dinh 30/2020/ND-CP page size, margins, `Times New Roman` font, `13pt - 14pt` body size, and top-center page numbering (`differentFirstPage`).
- Exporting an A4 HTML print preview from a structured JSON document specification.

## Workflow

1. **Prepare or validate JSON spec** (see `templates/sample-quyet-dinh.json` and `references/administrative-document-types.md`):
   ```bash
   node scripts/nd30_spec_check.ts -i templates/sample-quyet-dinh.json
   ```
2. **Build `.docx` using pure Python stdlib OOXML** (no `python-docx`):
   ```bash
   python scripts/build_nd30_docx.py -i templates/sample-quyet-dinh.json -o out.docx
   ```
3. **Audit `.docx` compliance**:
   ```bash
   python scripts/audit_nd30_docx.py out.docx
   ```
4. **Optional A4 HTML print preview**:
   ```bash
   node scripts/nd30_html_export.js -i templates/sample-quyet-dinh.json -o preview.html
   ```

## Layout Rules Reference

See `references/nd30-2020-layout-spec.md` for full OOXML twip measurements, margin ranges, typography, and header/footer rules.
