# Biểu Thuế Nhập Khẩu, C/O Ưu Đãi Đặc Biệt Và Quy Đổi Incoterms 2020

Tài liệu tham chiếu công thức xác định trị giá hải quan theo Incoterms 2020 và trình tự tính thuế hàng nhập khẩu tại Việt Nam (Luật Thuế xuất khẩu, thuế nhập khẩu 107/2016/QH13 và Thông tư 39/2015/TT-BTC).

## 1. Công Thức Quy Đổi Trị Giá Tính Thuế CIF (VNĐ)

Theo quy định hải quan Việt Nam, trị giá tính thuế hàng nhập khẩu là giá thực tế phải trả tính đến cửa khẩu nhập đầu tiên (tương đương điều kiện **CIF** hoặc **CIP** tại cảng/sân bay nhập khẩu Việt Nam):

- **EXW (Ex Works)**:
  `CIF = EXW + Inland_Origin + Export_Clearance + International_Freight + Insurance`
  *(Nếu không có bảo hiểm thực tế, một số trường hợp khai báo cộng phí bảo hiểm theo chứng từ hoặc 0 nếu không mua bảo hiểm, tuy nhiên cần khai trung thực theo chứng từ bảo hiểm).*
- **FCA / FOB (Free On Board)**:
  `CIF = FOB + International_Freight + Insurance`
- **CFR / CPT (Cost and Freight)**:
  `CIF = CFR + Insurance`
- **CIF / CIP (Cost, Insurance and Freight)**:
  `CIF = Giá hóa đơn CIF` (trừ trường hợp có các khoản cộng thêm như phí bản quyền, hoa hồng môi giới chưa nằm trong giá hóa đơn).

Quy đổi ra VNĐ:
`Trị giá tính thuế (VNĐ) = Làm tròn(CIF ngoại tệ * Tỷ giá tính thuế hải quan)`

## 2. Trình Tự Tính Các Sắc Thuế Hàng Nhập Khẩu

Giả sử:
- `V` = Trị giá tính thuế nhập khẩu (VNĐ)
- `r_nk` = Thuế suất thuế nhập khẩu (MFN hoặc thuế suất ưu đãi đặc biệt theo C/O)
- `r_ttdb` = Thuế suất thuế tiêu thụ đặc biệt (nếu mặt hàng chịu thuế TTĐB, mặc định 0%)
- `r_vat` = Thuế suất thuế giá trị gia tăng (thường 8% hoặc 10% tùy chính sách từng thời kỳ)

Công thức tính nối tiếp (thuế chồng thuế):
1. **Thuế Nhập Khẩu (NK)**:
   `Thuế NK = V * r_nk`
2. **Thuế Tiêu Thụ Đặc Biệt (TTĐB)**:
   `Thuế TTĐB = (V + Thuế NK) * r_ttdb`
3. **Thuế Giá Trị Gia Tăng (VAT hàng nhập khẩu)**:
   `Thuế VAT = (V + Thuế NK + Thuế TTĐB) * r_vat`
4. **Tổng Thuế Phải Nộp**:
   `Tổng Thuế = Thuế NK + Thuế TTĐB + Thuế VAT`

## 3. Các Mẫu C/O Phổ Biến Và Tiêu Chí Xuất Xứ Thường Gặp

| Mẫu C/O | Hiệp định / Thị trường | Tiêu chí xuất xứ phổ biến | Lưu ý kiểm tra |
| :--- | :--- | :--- | :--- |
| **Form E** | ACFTA (ASEAN - Trung Quốc) | WO, PE, RVC >= 40%, CTH | Kiểm tra kỹ Third-Party Invoicing (ô số 10 và ô số 13) |
| **Form D** | ATIGA (Nội khối ASEAN) | WO, RVC >= 40%, CTH | Hỗ trợ e-C/O qua Cơ chế một cửa ASEAN (ASW) |
| **Form AK** | AKFTA (ASEAN - Hàn Quốc) | WO, RVC >= 40%, CTH/CTSH | Đối chiếu mã HS 6 số và chữ ký điện tử/mộc cơ quan cấp |
| **Form AJ** | AJCEP (ASEAN - Nhật Bản) | WO, RVC >= 40%, CTC | Phân biệt với Form VJ (VJEPA song phương Việt - Nhật) |
| **EUR.1 / REX** | EVFTA (Việt Nam - EU) | WO, MaxNOM, CTH | Tự chứng nhận xuất xứ REX cho lô hàng trên 6,000 EUR |
| **CPTPP** | Hiệp định CPTPP | WO, RVC, CTC | Chấp nhận tự chứng nhận xuất xứ theo bộ tiêu chí tối thiểu |

## 4. Ý Nghĩa Các Tiêu Chí Xuất Xứ Cơ Bản

- **WO (Wholly Owned / Obtained)**: Hàng hóa có xuất xứ thuần túy tại nước xuất khẩu (nông sản, khoáng sản, thủy hải sản khai thác hoàn toàn tại nước đó).
- **PE (Produced Exclusively)**: Hàng hóa được sản xuất hoàn toàn từ nguyên liệu có xuất xứ trong nước/nội khối.
- **RVC (Regional Value Content)**: Hàm lượng giá trị khu vực đạt tỷ lệ tối thiểu (thường từ 40% trở lên).
- **CTC (Change in Tariff Classification)**: Chuyển đổi mã số hàng hóa ở cấp chương (CC - 2 số), cấp nhóm (CTH - 4 số) hoặc cấp phân nhóm (CTSH - 6 số).
