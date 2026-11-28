# Đề tài 15 – Phần D: pin + điện mặt trời mái nhà (CU-BEMS Bangkok + biểu giá EVN)

## Thứ tự chạy
```bash
pip install numpy pandas scipy scikit-learn gymnasium stable-baselines3 requests
# 1. Phụ tải: làm sạch CU-BEMS (mỗi --floor là các file của MỘT tầng, cách nhau dấu phẩy)
python clean_cubems.py --floor Floor1_2018.csv,Floor1_2019.csv --out data/load_hourly.csv
# 2. Thời tiết Bangkok 2017-2019 (Open-Meteo) -> ghi ngày truy cập vào datasheet
python fetch_weather.py
# 3. Ghép bảng theo giờ (PV, dự báo, giá)
python build_dataset.py --sigma 0.15
# 4. Các phương pháp chuẩn: không pin / quy tắc / MPC / LP biết trước (cận B.6)
python run_baselines.py --data data/hourly.csv
# 5. RL (5 hạt giống, mean ± std)
python train_sb3.py --algo ppo --steps 300000 --seeds 5
python train_sb3.py --algo sac --steps 150000 --seeds 5
python test_pipeline.py        # kiểm thử mã (dữ liệu giả lập)
```
`--synthetic` ở run_baselines.py / train_sb3.py chạy bằng dữ liệu giả để thử mã, KHÔNG dùng cho báo cáo.

## Phải sửa trước khi dùng cho báo cáo
- `config.py`: TARIFF – chỉ giá cao điểm (3923, kinh doanh, 22 kV trở lên, QĐ 4495/QĐ-BCT) đã xác nhận;
  giá bình thường/thấp điểm là SỐ TẠM. Điền từ Phụ lục QĐ 4495 theo cấp điện áp của bạn, rồi đặt TARIFF_VERIFIED = True.
- `tariff.py`: đối chiếu khung giờ cao/thấp điểm với Thông tư 16/2014/TT-BCT.
- `config.py`: PV_KWP, Battery.E/P/kappa theo quy mô tải (1 tầng ≈ 100 kW trung bình, cả tòa đỉnh ≈ 700 kW).
- PV 'thật' hiện là mô hình vật lý (chưa có số liệu biến tần). Thay bằng chuỗi PVGIS/pvlib nếu muốn nhãn độc lập:
  truyền `pv_label=` vào `build_dataset.build`.
- Nếu được bán điện dư: đặt SELL_PRICE.

## Các thí nghiệm D.5 còn lại (đã có sẵn "núm")
- Sai lệch dự báo: đổi `--sigma` (0, 0.1, 0.2, 0.3) trong build_dataset, chạy lại baselines/RL (RL huấn luyện ở sigma cũ, test ở sigma mới).
- Biểu giá đổi: tạo `TARIFF` khác (ví dụ biểu giá 2019) rồi tính lại cột `price`, giữ nguyên mô hình đã huấn luyện.
- Chính sách PPO tự cài ở Phần A: bọc thành `act_fn(obs)` và gọi `env.rollout(...)` như trong `train_sb3.eval_model`.

## Ghi chú thiết kế
- `battery.py` là nguồn duy nhất của vật lý pin và hạch toán chi phí cho env, quy tắc, MPC và LP.
- Chi phí hiệu chỉnh = chi phí − v_term·(s_T − s_0) áp dụng cho mọi phương pháp; thưởng của env là dạng thế năng nên tổng thưởng khớp đúng số này (test_pipeline kiểm).
