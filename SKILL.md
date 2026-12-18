---
name: vn-nd30-document-engine
description: Định dạng, khởi tạo, kiểm định và xuất văn bản hành chính Việt Nam (.docx và HTML khổ A4) tuân thủ Nghị định 30/2020/NĐ-CP bằng Python 3.12 stdlib OOXML, Node.js v26, Bash và PowerShell không cần thư viện ngoài. Sử dụng khi tạo Quyết định, Công văn, Thông báo, Tờ trình, Báo cáo hoặc kiểm định thể thức file .docx.
---

# Động cơ Văn bản Hành chính Chuẩn Nghị định 30/2020/NĐ-CP (`vn-nd30-document-engine`)

Công cụ định dạng và kiểm định thể thức văn bản hành chính Việt Nam theo **Nghị định 30/2020/NĐ-CP** không phụ thuộc thư viện ngoài.

## Khi nào sử dụng

- Tạo file `.docx` khổ A4 (`Quyết định`, `Công văn`, `Thông báo`, `Tờ trình`, `Báo cáo`, `Biên bản`) đầy đủ `Quốc hiệu và Tiêu ngữ`, `Tên cơ quan`, `Số/ký hiệu`, `Địa danh và ngày tháng`, `Nội dung`, `Nơi nhận` và `Chữ ký`.
- Kiểm định file `.docx` có sẵn theo Nghị định 30/2020/NĐ-CP về khổ giấy, căn lề, phông chữ `Times New Roman`, cỡ chữ `13pt - 14pt` và đánh số trang căn giữa phía trên (`differentFirstPage`).
- Xuất bản xem trước HTML khổ A4 để in ấn từ file JSON đặc tả văn bản có cấu trúc.

## Quy trình thực hiện

1. **Chuẩn bị hoặc kiểm tra JSON đặc tả** (xem `templates/sample-quyet-dinh.json` và `references/administrative-document-types.md`):
   ```bash
   node scripts/nd30_spec_check.ts -i templates/sample-quyet-dinh.json
   ```
2. **Tạo file `.docx` bằng Python stdlib OOXML thuần** (không cần `python-docx`):
   ```bash
   python scripts/build_nd30_docx.py -i templates/sample-quyet-dinh.json -o out.docx
   ```
3. **Kiểm định tuân thủ thể thức `.docx`**:
   ```bash
   python scripts/audit_nd30_docx.py out.docx
   ```
4. **Xuất HTML khổ A4 xem trước (tùy chọn)**:
   ```bash
   node scripts/nd30_html_export.js -i templates/sample-quyet-dinh.json -o preview.html
   ```

## Tài liệu quy chuẩn bố cục

Xem `references/nd30-2020-layout-spec.md` để biết đầy đủ thông số OOXML twips, khoảng lề hợp lệ, quy tắc phông chữ và đầu trang/chân trang.
