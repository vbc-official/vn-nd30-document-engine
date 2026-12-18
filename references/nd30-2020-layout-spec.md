# Nghi dinh 30/2020/ND-CP Layout Specification

Reference specification for formatting Vietnamese administrative documents under **Nghi dinh 30/2020/ND-CP** (Phu luc I - The thuc, ky thuat trinh bay van ban hanh chinh va ban sao van ban).

## 1. Page Setup (Kho giay & Dinh le)

- **Paper size**: A4 (`210mm x 297mm`)
  - OOXML `w:pgSz`: `w:w="11906"` `w:h="16838"` (twips, 1 mm = 56.6929 twips)
- **Orientation**: Portrait (default for standard administrative text)
- **Margins**:
  - **Top**: `20mm - 25mm` (engine default: `22mm` = `1247` twips)
  - **Bottom**: `20mm - 25mm` (engine default: `22mm` = `1247` twips)
  - **Left**: `30mm - 35mm` (engine default: `32mm` = `1814` twips)
  - **Right**: `15mm - 20mm` (engine default: `18mm` = `1021` twips)

## 2. Typography (Phong chu & Co chu)

- **Font family**: `Times New Roman` (Unicode)
- **Text color**: `#000000` (black)
- **Body font size**: `13pt` (`w:sz="26"`) or `14pt` (`w:sz="28"`)
- **Line spacing**: `1.0` to `1.15` (minimum 12pt)
- **Paragraph spacing**: Minimum `6pt` (`120` twips) before or after
- **First-line indent**: `10mm` (`567` twips) to `12.7mm` (`720` twips) for body paragraphs

## 3. Page Numbering (Danh so trang)

- **Position**: Centered at the top margin (`header`)
- **Format**: Arabic numerals (`1, 2, 3, ...`)
- **Font**: Times New Roman, `13pt - 14pt`, regular
- **First page rule**: Page number MUST NOT be displayed on page 1 (`differentFirstPage` / `w:titlePg` enabled with an empty first-page header).

## 4. Document Header Block (Phan dau trang 1)

Implemented as a 2-column borderless table (`w:tblBorders` set to `none`):

| Left Column (40-45% width) | Right Column (55-60% width) |
| :--- | :--- |
| Governing agency (optional, 12-13pt, uppercase, regular, centered) | `CONG HOA XA HOI CHU NGHIA VIET NAM` (12-13pt, uppercase, bold, centered) |
| Issuing organization (12-13pt, uppercase, bold, centered) | `Doc lap - Tu do - Hanh phuc` (13-14pt, title case, bold, centered) |
| Short centered underline (1/3 to 1/2 text width) | Centered underline matching motto width |
| `So: .../QD-...` (13pt, regular, centered) | `Dia danh, ngay ... thang ... nam ...` (13-14pt, italic, centered) |

## 5. Document Title & Abstract (Ten loai & Trich yeu)

- **Document Type (`Ten loai`)**: Uppercase, `13pt - 14pt`, bold, centered (e.g., `QUYET DINH`, `THONG BAO`, `BAO CAO`). Omitted for `Cong van` (which places `V/v ...` under `So/ky hieu`).
- **Abstract (`Trich yeu`)**: `13pt - 14pt`, bold, centered, followed by a short centered divider line (1/3 to 1/2 text width).

## 6. Body & Closing Block (Noi dung, Noi nhan & Chu ky)

- **Body**: Left-aligned or justified (`both`), `13pt - 14pt`, regular.
- **Closing 2-column borderless table**:
  - **Left column (`Noi nhan`)**: `Noi nhan:` (12pt, bold italic), followed by recipient lines (`- ...;`, 11pt, regular).
  - **Right column (`Chu ky`)**: Signing authority (13-14pt, uppercase, bold, centered), signature space (4-5 blank lines), and signer full name (13-14pt, bold, centered).
