# Hướng Dẫn Đối Soát Chứng Từ Xuất Nhập Khẩu Trước Khi Truyền VNACCS/VCIS

Tài liệu này tổng hợp các quy tắc đối soát chéo bộ chứng từ hải quan nhập khẩu trước khi khai báo trên hệ thống VNACCS/VCIS theo Thông tư 38/2015/TT-BTC và Thông tư 39/2018/TT-BTC.

## 1. Bộ Chứng Từ Cốt Lõi Cần Đối Soát

1. **Hợp đồng ngoại thương (Sales Contract / Purchase Order)**
   - Kiểm tra tên pháp nhân, mã số thuế, địa chỉ bên mua và bên bán.
   - Kiểm tra điều kiện giao hàng Incoterms 2020 (ví dụ: EXW, FOB, CFR, CIF) và đồng tiền thanh toán.
2. **Hóa đơn thương mại (Commercial Invoice)**
   - Số hóa đơn, ngày phát hành (phải trước hoặc phù hợp với ngày vận đơn và C/O, trừ trường hợp C/O cấp sau).
   - Tổng trị giá hóa đơn, đơn giá, số lượng, mã HS dự kiến, điều kiện Incoterms 2020.
3. **Phiếu đóng gói (Packing List)**
   - Số lượng kiện (Packages / Cartons / Pallets) và đơn vị tính kiện (CTN, PLT, PKG).
   - Trọng lượng tịnh (Net Weight - NW) và tổng trọng lượng cả bì (Gross Weight - GW).
   - Quy tắc vật lý bắt buộc: `Gross Weight >= Net Weight` trên từng dòng hàng và tổng lô hàng.
4. **Vận đơn (Bill of Lading - B/L hoặc Air Waybill - AWB)**
   - Số vận đơn, ngày phát hành (On Board Date / Shipped Date), cảng xếp hàng (POL), cảng dỡ hàng (POD).
   - Số kiện và Gross Weight trên B/L phải khớp tuyệt đối với Packing List và tờ khai dự kiến.
   - Cước biển/cước bay (Freight Prepaid hoặc Freight Collect) phải nhất quán với điều kiện Incoterms trên Invoice.
5. **Giấy chứng nhận xuất xứ (Certificate of Origin - C/O)**
   - Mẫu C/O phù hợp với hiệp định FTA: Form E (ACFTA), Form D (ATIGA), Form AK (AKFTA), Form AJ (AJCEP), EUR.1 (EVFTA), CPTPP, RCEP, VK/KV...
   - Tên người gửi hàng, người nhận hàng, số hóa đơn, ngày hóa đơn, mã HS (ít nhất 6 số đầu khớp với dòng hàng), số lượng, trọng lượng.
   - Các ô đánh dấu đặc biệt: `Third-Party Invoicing` (hóa đơn bên thứ ba), `Issued Retroactively` (cấp sau quá 3 ngày làm việc kể từ ngày tàu chạy).

## 2. Các Lỗi Sai Lệch Phổ Biến Gây Phân Luồng Đỏ Hoặc Bác C/O

- **Lệch số kiện giữa Packing List và B/L**: ví dụ Packing List ghi 120 CTN nhưng B/L ghi 118 CTN hoặc sai đơn vị kiện.
- **Lệch Gross Weight vượt ngưỡng dung sai**: B/L ghi 15,200 kg nhưng Packing List ghi 15,000 kg (không có giải trình hợp lý).
- **Mâu thuẫn Incoterms và cước phí**: Invoice ghi `CIF Cat Lai` nhưng B/L lại thể hiện `Freight Collect` mà không có phụ lục điều chỉnh.
- **Sai mã HS giữa Invoice và C/O**: 6 số đầu mã HS trên C/O khác với mã HS khai trên tờ khai nhập khẩu nhưng không có văn bản giải trình phân loại hàng hóa.
- **Thiếu tick `Issued Retroactively` trên C/O**: ngày cấp C/O cách ngày giao hàng trên B/L hơn 3 ngày làm việc (tùy hiệp định) nhưng không đánh dấu cấp sau.
- **Thiếu thông tin hóa đơn bên thứ ba**: Invoice phát hành bởi công ty thương mại tại nước thứ ba nhưng C/O không tick `Third-Party Invoicing` và không ghi tên công ty phát hành hóa đơn.

## 3. Quy Trình Kiểm Tra 5 Bước Trước Khi Nhấn Truyền Tờ Khai (IDA/IDC)

1. Chuẩn hóa dữ liệu 4 chứng từ chính (Invoice, Packing List, B/L, C/O) về cùng đơn vị tính và mã HS.
2. Chạy đối soát tự động số kiện, Gross Weight, Net Weight, trị giá và điều kiện Incoterms 2020.
3. Kiểm tra tính hợp lệ hình thức và tiêu chí xuất xứ trên C/O (WO, PE, RVC >= 40%, CTC).
4. Quy đổi trị giá tính thuế CIF về VNĐ theo tỷ giá tính thuế hải quan cập nhật.
5. Tính toán nghĩa vụ thuế (Thuế NK MFN so với C/O ưu đãi, Thuế TTĐB nếu có, Thuế GTGT) để dự phòng ngân sách nộp thuế thông quan.
