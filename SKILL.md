---
name: vn-customs-vnaccs-hs-auditor
description: Đối soát chéo chứng từ xuất nhập khẩu (Invoice, Packing List, B/L, C/O) trước khi truyền tờ khai VNACCS/VCIS, quy đổi trị giá CIF Incoterms 2020 sang VNĐ, kiểm tra hợp lệ C/O ưu đãi và tính thuế nhập khẩu, TTĐB, VAT.
---

# Kiểm Toán Chứng Từ Hải Quan VNACCS/VCIS & Thuế Xuất Nhập Khẩu

Kỹ năng này hỗ trợ nhân viên chứng từ XNK, đại lý hải quan và bộ phận kế toán thuế kiểm tra toàn diện bộ hồ sơ nhập khẩu trước khi truyền chính thức lên hệ thống VNACCS/VCIS, giảm thiểu rủi ro phân luồng đỏ, bác C/O hoặc bị ấn định thuế sau thông quan.

## Khi Nào Sử Dụng

- Cần đối soát chéo **Commercial Invoice**, **Packing List**, **Bill of Lading (B/L)** và **Certificate of Origin (C/O)** về số kiện, Gross Weight, Net Weight, mã HS và điều kiện giao hàng.
- Cần quy đổi trị giá hóa đơn theo **Incoterms 2020** (EXW, FCA, FOB, CFR, CPT, CIF, CIP) sang trị giá tính thuế **CIF (VNĐ)** theo tỷ giá tính thuế hải quan.
- Cần so sánh số thuế phải nộp (Thuế Nhập Khẩu, Thuế Tiêu Thụ Đặc Biệt, Thuế GTGT) giữa mức thuế suất **MFN** và mức thuế suất **ưu đãi đặc biệt theo C/O** (Form E, Form D, Form AK, Form AJ, EUR.1, CPTPP).
- Cần kiểm tra tính hợp lệ hình thức của C/O: tiêu chí xuất xứ (`WO`, `PE`, `RVC >= 40%`, `CTC`), hóa đơn bên thứ ba (`Third-Party Invoicing`) và trường hợp cấp sau (`Issued Retroactively`).
- Cần xuất phiếu kiểm tra hồ sơ XNK nội bộ theo mẫu HTML chuẩn trình duyệt trước khi truyền tờ khai.

## Quy Trình Thực Hiện

1. **Chuẩn bị dữ liệu đầu vào**:
   - Đọc mẫu dữ liệu chuẩn tại `templates/sample-import-shipment.json` hoặc lập file JSON tương ứng cho lô hàng cần kiểm tra.
   - Tham khảo quy tắc đối soát và công thức tính thuế tại `references/doi-soat-chung-tu-vnaccs.md` và `references/bieu-thue-co-uu-dai-incoterms2020.md`.

2. **Đối soát chéo 4 chứng từ và tính nghĩa vụ thuế (Python 3.12)**:
   ```bash
   python scripts/customs_doc_reconciler.py --input templates/sample-import-shipment.json
   ```
   Thêm cờ `--json` để xuất dữ liệu JSON phục vụ tự động hóa hoặc điền vào mẫu phiếu kiểm tra.

3. **Quy đổi trị giá CIF Incoterms 2020 và so sánh tiết kiệm thuế C/O (TypeScript / Node 26)**:
   ```bash
   node scripts/incoterms_cif_calculator.ts --incoterm FOB --amount 25000 --freight 1200 --insurance 150 --fx 25400 --mfn 15 --co 0 --vat 10
   ```

4. **Kiểm tra hợp lệ C/O (Node.js)**:
   ```bash
   node scripts/co_validity_checker.js templates/sample-import-shipment.json
   ```

5. **Chạy trọn bộ kiểm tra nhanh**:
   - Trên Windows PowerShell: `.\scripts\Invoke-CustomsAuditor.ps1`
   - Trên Linux/macOS/Git Bash: `./scripts/run_customs_audit.sh`

6. **Lập phiếu kiểm tra hồ sơ nội bộ**:
   - Điền kết quả đối soát và số thuế dự kiến vào mẫu `templates/phieu-kiem-tra-ho-so-xnk-nd30.html` để lưu hồ sơ và trình trưởng bộ phận XNK duyệt truyền VNACCS.

## Lưu Ý Pháp Lý & Nghiệp Vụ

- Kết quả tính toán mang tính chất hỗ trợ đối soát và dự toán trước khi khai báo trên hệ thống hải quan điện tử VNACCS/VCIS.
- Doanh nghiệp cần đối chiếu thêm biểu thuế xuất nhập khẩu hiện hành tại thời điểm mở tờ khai và kiểm tra danh mục hàng hóa phải kiểm tra chuyên ngành (nếu có).
