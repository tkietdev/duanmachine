# Đề tài 15 – Phần D: Pin lưu trữ + Điện mặt trời mái nhà (CU-BEMS + Biểu giá EVN)

## Cấu trúc thư mục
```text
pv_battery_rl/
├── data/
│   ├── raw/            # 14 tệp gốc CU-BEMS (2018Floor1..7.csv, 2019Floor1..7.csv)
│   └── processed/      # load_hourly.csv, weather.csv, hourly.csv
├── src/                # Mã nguồn cốt lõi (config, battery, tariff, pv_model, lp, env, baselines, synthetic)
├── scripts/            # Các script CLI và reproduce.ps1
├── tests/              # Kiểm thử (test_pipeline.py)
├── results/            # Kết quả chạy và mô hình đã lưu
├── docs/               # DATASHEET.md, MODEL_CARD.md
├── report/             # Báo cáo LaTeX (main.tex)
├── requirements.txt
└── README.md
```

## Thứ tự chạy (từ thư mục gốc `pv_battery_rl/`)
```powershell
pip install -r requirements.txt

# 1. Kiểm thử logic (dữ liệu giả lập)
python tests/test_pipeline.py

# 2. Làm sạch phụ tải CU-BEMS (ví dụ Tầng 1)
python scripts/clean_cubems.py --floor data/raw/2018Floor1.csv,data/raw/2019Floor1.csv --out data/processed/load_hourly.csv

# 3. Tải thời tiết Bangkok 2017-2019 (Open-Meteo) -> ghi ngày truy cập vào docs/DATASHEET.md
python scripts/fetch_weather.py

# 4. Ghép bảng theo giờ (PV, dự báo, giá) và sinh datasheet
python scripts/build_dataset.py --sigma 0.15
python scripts/make_datasheet.py

# 5. Chạy chuẩn so sánh: không pin / quy tắc / MPC / LP biết trước (cận B.6)
python scripts/run_baselines.py --data data/processed/hourly.csv

# 6. Huấn luyện RL (5 hạt giống, mean ± std)
python scripts/train_sb3.py --algo ppo --steps 300000 --seeds 5 --data data/processed/hourly.csv
python scripts/train_sb3.py --algo sac --steps 150000 --seeds 5 --data data/processed/hourly.csv
```
Hoặc chạy một lượt bằng `.\scripts\reproduce.ps1`.
`--synthetic` ở `run_baselines.py` / `train_sb3.py` chỉ dùng dữ liệu giả để thử mã, KHÔNG dùng cho báo cáo.

## Phải sửa trước khi dùng cho báo cáo
- `src/config.py`: `TARIFF` – điền giá cao điểm, bình thường, thấp điểm theo cấp điện áp từ QĐ 4495/QĐ-BCT (hoặc biểu giá hiện hành), rồi đặt `TARIFF_VERIFIED = True`.
- `src/tariff.py`: đối chiếu khung giờ cao/thấp điểm với Thông tư 16/2014/TT-BCT.
- `src/config.py`: chỉnh `PV_KWP`, `Battery.E/P/kappa` theo quy mô phụ tải chọn dùng.
- `docs/DATASHEET.md`: điền bổ sung các mục `[ĐIỀN TAY]`.
