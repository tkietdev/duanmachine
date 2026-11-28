$ErrorActionPreference = "Stop"

Write-Host "=== 1. Kiểm thử logic hệ thống (dữ liệu giả lập) ==="
python tests/test_pipeline.py

Write-Host "=== 2. Làm sạch phụ tải CU-BEMS (Tầng 1, 2018-2019) ==="
python scripts/clean_cubems.py --floor data/raw/2018Floor1.csv,data/raw/2019Floor1.csv --out data/processed/load_hourly.csv

Write-Host "=== 3. Tải dữ liệu thời tiết Open-Meteo (2017-2019) ==="
if (-not (Test-Path "data/processed/weather.csv")) {
    python scripts/fetch_weather.py
} else {
    Write-Host "Đã có data/processed/weather.csv, bỏ qua bước tải lại."
}

Write-Host "=== 4. Ghép bảng dữ liệu theo giờ & hồi quy PV ==="
python scripts/build_dataset.py --sigma 0.15 --out data/processed/hourly.csv

Write-Host "=== 5. Sinh Datasheet ==="
python scripts/make_datasheet.py

Write-Host "=== 6. Chạy các chuẩn so sánh (No-Battery, Rule, MPC, LP Oracle) ==="
python scripts/run_baselines.py --data data/processed/hourly.csv | Tee-Object -FilePath results/result_baselines.txt

Write-Host "=== 7. Huấn luyện PPO và SAC (5 hạt giống ngẫu nhiên) ==="
python scripts/train_sb3.py --algo ppo --steps 300000 --seeds 5 --data data/processed/hourly.csv | Tee-Object -FilePath results/result_ppo.txt
python scripts/train_sb3.py --algo sac --steps 150000 --seeds 5 --data data/processed/hourly.csv | Tee-Object -FilePath results/result_sac.txt

Write-Host "=== Hoàn tất pipeline chính ==="
