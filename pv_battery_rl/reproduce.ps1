# Tập lệnh tái lập kết quả Đề tài 15 – Phần D (Windows PowerShell)
# Chạy từ thư mục pv_battery_rl/:  .\reproduce.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== 1. Kiểm thử logic hệ thống (dữ liệu giả lập) ==="
python test_pipeline.py

Write-Host "=== 2. Làm sạch phụ tải CU-BEMS (Tầng 1, 2018-2019) ==="
python clean_cubems.py --floor data/2018Floor1.csv,data/2019Floor1.csv --out data/load_hourly.csv

Write-Host "=== 3. Tải dữ liệu thời tiết Open-Meteo (2017-2019) ==="
if (-not (Test-Path "data/weather.csv")) {
    python fetch_weather.py
} else {
    Write-Host "Đã có data/weather.csv, bỏ qua bước tải lại."
}

Write-Host "=== 4. Ghép bảng dữ liệu theo giờ & hồi quy PV ==="
python build_dataset.py --sigma 0.15 --out data/hourly.csv

Write-Host "=== 5. Sinh Datasheet ==="
python make_datasheet.py

Write-Host "=== 6. Chạy các chuẩn so sánh (No-Battery, Rule, MPC, LP Oracle) ==="
python run_baselines.py --data data/hourly.csv

Write-Host "=== 7. Huấn luyện PPO và SAC (5 hạt giống ngẫu nhiên) ==="
python train_sb3.py --algo ppo --steps 300000 --seeds 5 --data data/hourly.csv
python train_sb3.py --algo sac --steps 150000 --seeds 5 --data data/hourly.csv

Write-Host "=== Hoàn tất pipeline chính ==="
