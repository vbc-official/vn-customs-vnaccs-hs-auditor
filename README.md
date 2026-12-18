# Kiểm Toán Chứng Từ Hải Quan VNACCS/VCIS & Thuế Xuất Nhập Khẩu

Kho mã nguồn độc lập hỗ trợ doanh nghiệp xuất nhập khẩu và đại lý làm thủ tục hải quan tại Việt Nam đối soát chéo bộ chứng từ trước khi truyền tờ khai trên hệ thống **VNACCS/VCIS**, quy đổi trị giá tính thuế **CIF Incoterms 2020**, kiểm tra hợp lệ **C/O ưu đãi** và dự toán đầy đủ các sắc thuế nhập khẩu.

## Tính Năng Chính

1. **Đối soát chéo 4 chứng từ cốt lõi (`scripts/customs_doc_reconciler.py`)**:
   - Kiểm tra khớp nối **Commercial Invoice**, **Packing List**, **Bill of Lading (B/L)** và **Certificate of Origin (C/O)**.
   - Phát hiện lệch số kiện, lệch đơn vị kiện, sai logic `Gross Weight >= Net Weight`, lệch trọng lượng giữa Packing List và B/L, mâu thuẫn điều kiện Incoterms với cước phí trên vận đơn (`Freight Prepaid` / `Freight Collect`), và sai lệch 6 số đầu mã HS giữa tờ khai với C/O.
   - Tự động quy đổi trị giá tính thuế CIF (VNĐ) và tính Thuế Nhập Khẩu (so sánh MFN với C/O ưu đãi), Thuế Tiêu Thụ Đặc Biệt (TTĐB) và Thuế Giá Trị Gia Tăng (VAT).

2. **Quy đổi CIF Incoterms 2020 & So sánh tiết kiệm thuế (`scripts/incoterms_cif_calculator.ts`)**:
   - Hỗ trợ đầy đủ EXW, FCA, FOB, CFR, CPT, CIF, CIP theo chuẩn Node 26 ESM type-stripping.
   - So sánh trực tiếp số thuế phải nộp khi có C/O ưu đãi và khi áp dụng thuế suất MFN thông thường.

3. **Kiểm tra hợp lệ hình thức & tiêu chí xuất xứ C/O (`scripts/co_validity_checker.js`)**:
   - Kiểm tra tiêu chí xuất xứ: `WO`, `PE`, `RVC >= 40%`, `CTC` (`CC`, `CTH`, `CTSH`).
   - Kiểm tra cờ **Third-Party Invoicing** khi đơn vị phát hành hóa đơn thương mại khác nhà xuất khẩu.
   - Kiểm tra cờ **Issued Retroactively** khi ngày cấp C/O sau ngày giao hàng trên vận đơn quá 3 ngày.

4. **Tài liệu nghiệp vụ & Biểu mẫu chuẩn**:
   - `references/doi-soat-chung-tu-vnaccs.md`: Quy trình 5 bước kiểm tra hồ sơ trước truyền IDA/IDC và các lỗi thường gặp gây phân luồng đỏ.
   - `references/bieu-thue-co-uu-dai-incoterms2020.md`: Công thức quy đổi trị giá hải quan và trình tự tính thuế chồng thuế theo quy định Việt Nam.
   - `templates/sample-import-shipment.json`: Bộ dữ liệu mẫu tổng hợp hợp chuẩn cho lô hàng nhập khẩu của `CONG TY TNHH XNK MAU VBC` (MST `0100000000`).
   - `templates/phieu-kiem-tra-ho-so-xnk-nd30.html`: Mẫu phiếu kiểm tra đối soát hồ sơ hải quan định dạng HTML chuẩn in A4.

## Cấu Trúc Thư Mục

```text
vn-customs-vnaccs-hs-auditor/
├── assets/
│   └── icon.svg
├── references/
│   ├── bieu-thue-co-uu-dai-incoterms2020.md
│   └── doi-soat-chung-tu-vnaccs.md
├── scripts/
│   ├── Invoke-CustomsAuditor.ps1
│   ├── co_validity_checker.js
│   ├── customs_doc_reconciler.py
│   ├── incoterms_cif_calculator.ts
│   └── run_customs_audit.sh
├── skills/
│   └── vn-customs-vnaccs-hs-auditor/
│       └── SKILL.md
├── templates/
│   ├── phieu-kiem-tra-ho-so-xnk-nd30.html
│   └── sample-import-shipment.json
├── LICENSE
├── README.md
├── SKILL.md
└── plugin.json
```

## Hướng Dẫn Sử Dụng Nhanh

### 1. Đối soát hồ sơ lô hàng bằng Python 3.12

```bash
python scripts/customs_doc_reconciler.py --input templates/sample-import-shipment.json
```

### 2. Quy đổi trị giá CIF Incoterms 2020 bằng Node 26 (TypeScript)

```bash
node scripts/incoterms_cif_calculator.ts --incoterm FOB --amount 25000 --freight 1200 --insurance 150 --fx 25400 --mfn 15 --co 0 --vat 10
```

### 3. Kiểm tra hợp lệ C/O bằng Node.js

```bash
node scripts/co_validity_checker.js templates/sample-import-shipment.json
```

### 4. Chạy gộp toàn bộ quy trình kiểm tra

Trên Windows PowerShell:

```powershell
.\scripts\Invoke-CustomsAuditor.ps1
```

Trên Bash (Linux / macOS / Git Bash):

```bash
./scripts/run_customs_audit.sh
```

## Giấy Phép

Phát hành theo giấy phép [MIT](LICENSE) - Bản quyền thuộc về VBC (2026).
