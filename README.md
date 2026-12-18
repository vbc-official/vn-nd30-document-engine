# vn-nd30-document-engine

Động cơ định dạng và kiểm định văn bản hành chính Việt Nam không phụ thuộc thư viện ngoài, tuân thủ **Nghị định 30/2020/NĐ-CP** (Phụ lục I).

## Tính năng chính

- **Trình tạo OOXML thuần Python (`scripts/build_nd30_docx.py`)**: Tạo file `.docx` khổ A4 tương thích Microsoft Word chỉ bằng thư viện chuẩn Python 3.12 (`zipfile` và `xml.etree.ElementTree`, không cần `python-docx`).
- **Trình kiểm định OOXML thuần Python (`scripts/audit_nd30_docx.py`)**: Kiểm tra trực tiếp các thành phần bên trong file `.docx` (`word/document.xml`, `word/styles.xml`, `word/header*.xml`) về kích thước trang A4, lề chuẩn NĐ 30, phông chữ `Times New Roman`, cỡ chữ nội dung `13pt - 14pt` và đánh số trang căn giữa phía trên có ẩn trang đầu (`differentFirstPage`).
- **Trình kiểm tra cấu trúc đặc tả (`scripts/nd30_spec_check.ts`)**: Công cụ Node.js v26 TypeScript gốc kiểm tra tính hợp lệ của file JSON đặc tả văn bản.
- **Xuất bản xem trước HTML khổ A4 (`scripts/nd30_html_export.js`)**: Kết xuất JSON đặc tả văn bản thành HTML chuẩn in ấn khổ A4 dựa trên mẫu `templates/nd30-a4-template.html`.
- **Script hỗ trợ đa nền tảng**: `scripts/run_nd30.sh` (POSIX Bash) và `scripts/Invoke-Nd30Engine.ps1` (Windows PowerShell).

## Hướng dẫn nhanh

### 1. Kiểm tra file JSON đặc tả văn bản

```bash
node scripts/nd30_spec_check.ts -i templates/sample-quyet-dinh.json
```

### 2. Tạo file `.docx` chuẩn Nghị định 30/2020/NĐ-CP

```bash
python scripts/build_nd30_docx.py -i templates/sample-quyet-dinh.json -o output.docx
```

### 3. Kiểm định tuân thủ thể thức `.docx`

```bash
python scripts/audit_nd30_docx.py output.docx
```

### 4. Xuất HTML xem trước để in khổ A4

```bash
node scripts/nd30_html_export.js -i templates/sample-quyet-dinh.json -o preview.html
```

## Thông số bố cục mặc định (Nghị định 30/2020/NĐ-CP)

- **Khổ giấy**: A4 (`210mm x 297mm`, `11906 x 16838` twips)
- **Canh lề**: Trên `22mm` (`1247` twips), Dưới `22mm` (`1247` twips), Trái `32mm` (`1814` twips), Phải `18mm` (`1021` twips)
- **Phông chữ**: `Times New Roman`, cỡ `13pt` hoặc `14pt` (`w:sz` = `26` hoặc `28`), màu `#000000`
- **Số trang**: Căn giữa ở lề trên (bật `differentFirstPage` để ẩn số trang ở trang 1)

## Giấy phép

Giấy phép MIT (c) 2026 Cộng đồng Doanh nghiệp Việt Nam (VBC).

## Hệ sinh thái AI Skill VBC
- Khám phá và cài đặt nhanh toàn bộ **1.166+ AI Skill** của VBC tại: [vbc-skill-cli](https://github.com/vbc-official/vbc-skill-cli)
