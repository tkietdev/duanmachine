"""Tải bức xạ/nhiệt độ theo giờ từ Open-Meteo Historical Weather API (tái phân tích, không phải đo tại chỗ).
Ghi vào datasheet: URL, tham số, NGÀY TRUY CẬP, giấy phép/ghi nguồn của Open-Meteo.
Tải theo từng năm để không gửi yêu cầu quá lớn; chờ giữa các yêu cầu.
"""
import time
import datetime as dt
import pandas as pd
import requests
import config

URL = "https://archive-api.open-meteo.com/v1/archive"
VARS = "temperature_2m,shortwave_radiation,direct_normal_irradiance,diffuse_radiation,cloud_cover"


def fetch(start, end, lat=config.LAT, lon=config.LON, tz=config.TZ):
    p = dict(latitude=lat, longitude=lon, start_date=start, end_date=end, hourly=VARS, timezone=tz)
    r = requests.get(URL, params=p, timeout=120)
    r.raise_for_status()
    h = pd.DataFrame(r.json()["hourly"])
    h["time"] = pd.to_datetime(h["time"])
    return h.set_index("time")


if __name__ == "__main__":
    y0, y1 = int(config.WEATHER_START[:4]), int(config.WEATHER_END[:4])
    parts = []
    for y in range(y0, y1 + 1):
        parts.append(fetch(f"{y}-01-01", f"{y}-12-31"))
        time.sleep(2)
    wx = pd.concat(parts).rename(columns={
        "temperature_2m": "temp", "shortwave_radiation": "ghi",
        "direct_normal_irradiance": "dni", "diffuse_radiation": "dif", "cloud_cover": "cloud"})
    wx.to_csv("data/weather.csv")
    print(wx.describe().T)
    print("ngày truy cập:", dt.date.today())
