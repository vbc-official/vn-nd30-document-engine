# vn-nd30-document-engine

Zero-dependency Vietnam administrative document formatting engine conforming to **Nghi dinh 30/2020/ND-CP** (Phu luc I).

## Capabilities

- **Pure Python OOXML Builder (`scripts/build_nd30_docx.py`)**: Generates valid, Microsoft Word-compatible A4 `.docx` documents using only Python 3.12 standard library (`zipfile` + `xml.etree.ElementTree`, zero `python-docx` dependency).
- **Pure Python OOXML Auditor (`scripts/audit_nd30_docx.py`)**: Inspects any `.docx` archive (`word/document.xml`, `word/styles.xml`, `word/header*.xml`) and verifies A4 page size, ND 30 margins, `Times New Roman` font, `13pt - 14pt` body size, and `differentFirstPage` centered page numbering.
- **Spec Validator (`scripts/nd30_spec_check.ts`)**: Node.js v26 native TypeScript validator for JSON document specifications.
- **A4 HTML Print Preview (`scripts/nd30_html_export.js`)**: Renders JSON document specifications into print-ready A4 HTML using `templates/nd30-a4-template.html`.
- **Shell & PowerShell Wrappers**: `scripts/run_nd30.sh` (POSIX Bash) and `scripts/Invoke-Nd30Engine.ps1` (Windows PowerShell).

## Quick Start

### 1. Validate a Document Spec

```bash
node scripts/nd30_spec_check.ts -i templates/sample-quyet-dinh.json
```

### 2. Build an ND 30/2020/ND-CP `.docx`

```bash
python scripts/build_nd30_docx.py -i templates/sample-quyet-dinh.json -o output.docx
```

### 3. Audit a `.docx` for ND 30 Compliance

```bash
python scripts/audit_nd30_docx.py output.docx
```

### 4. Export A4 HTML Print Preview

```bash
node scripts/nd30_html_export.js -i templates/sample-quyet-dinh.json -o preview.html
```

## Layout Defaults (Nghi dinh 30/2020/ND-CP)

- **Paper**: A4 (`210mm x 297mm`, `11906 x 16838` twips)
- **Margins**: Top `22mm` (`1247` twips), Bottom `22mm` (`1247` twips), Left `32mm` (`1814` twips), Right `18mm` (`1021` twips)
- **Font**: `Times New Roman`, `13pt` or `14pt` (`w:sz` = `26` or `28`), `#000000`
- **Page Numbering**: Centered at top margin (`differentFirstPage` enabled so page 1 is hidden)

## License

MIT License (c) 2026 VBC
