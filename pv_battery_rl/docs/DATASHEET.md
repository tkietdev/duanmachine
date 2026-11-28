# Datasheet – Đề tài 15, Phần D

Sinh tự động ngày 2026-11-28

## 1. Thời tiết (bức xạ, nhiệt độ)
- Nguồn: Open-Meteo Historical Weather API (https://archive-api.open-meteo.com/v1/archive); dữ liệu tái phân tích, không phải đo tại chỗ.
- Vị trí: 13.74N, 100.53E (Bangkok); múi giờ Asia/Bangkok
- Biến: temperature_2m, shortwave_radiation, direct_normal_irradiance, diffuse_radiation, cloud_cover
- Ngày truy xuất: [ĐIỀN: ngày chạy fetch_weather.py]  (file tạo lúc 2026-11-28)
- Giấy phép/ghi nguồn: [ĐIỀN TAY theo điều khoản hiện hành của Open-Meteo]
- ghi: 2017-01-01 00:00:00 → 2019-12-31 23:00:00, 26280 giờ, thiếu 0.00%, TB 204.2, max 1028.0
- temp: 2017-01-01 00:00:00 → 2019-12-31 23:00:00, 26280 giờ, thiếu 0.00%, TB 28.0, max 38.8
- Độ dài: 3.00 năm (yêu cầu ≥ 2 năm)

## 2. Phụ tải
- Nguồn: CU-BEMS, Pipattanasomporn, Chitalia, Songsiri (2020), Scientific Data 7:241, doi:10.1038/s41597-020-00582-3; Chulalongkorn University, Bangkok. CC BY 4.0.
- Gốc: công suất (kW) từng nhóm tải theo phút; xử lý: loại giá trị âm/vượt ngưỡng, nội suy khe ≤ 5 phút, trung bình theo giờ, cộng các nhóm tải (xem clean_cubems.py).
- Sau xử lý: 2018-07-01 00:00:00 → 2019-12-31 23:00:00, 12669 giờ hợp lệ / 13176 (3.85% thiếu), ≈ 75.4 tuần hợp lệ (yêu cầu ≥ 8 tuần)
- Tải TB 106.9 kW, cực đại 287.3 kW
- Dữ liệu người: tòa nhà công cộng, không có thông tin cá nhân; nguồn công bố mở. [ĐIỀN TAY nếu có thêm văn bản cho phép]
- Hạn chế: tòa nhà ở Thái Lan (khí hậu nhiệt đới tương tự miền Nam VN) dùng làm đại diện cho tòa văn phòng; chuyển bối cảnh sang biểu giá Việt Nam.

## 3. Biểu giá
- Văn bản: Quyết định 4495/QĐ-BCT ngày 30/11/2017 (hiệu lực 01/12/2017), giá bán lẻ điện cho kinh doanh. [ĐIỀN TAY: cấp điện áp, giá 3 khung, số trang Phụ lục]
- Khung giờ: Thông tư 16/2014/TT-BCT. [ĐIỀN TAY: ngày truy cập văn bản]
- Giá dùng trong mô hình: {'peak': 3923.0, 'normal': 2400.0, 'offpeak': 1400.0}  (đã xác nhận: False)

## 4. PV
- Không có số liệu biến tần. Sản lượng 'thật' = mô hình vật lý, kWp = 100.0 (hoặc chuỗi PVGIS nếu dùng). Hồi quy học từ bức xạ → công suất.

## 5. Bảng ghép theo giờ
- 12669 giờ, 2018-07-01 00:00:00 → 2019-12-31 23:00:00; cột: load, pv, pv_hat, load_hat, price, sell
