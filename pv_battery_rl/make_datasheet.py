"""Sinh DATASHEET.md từ dữ liệu thật trong data/ (nguồn, khoảng thời gian, thiếu, ngày truy xuất).
  python make_datasheet.py            -> DATASHEET.md
Phần [ĐIỀN TAY] bạn bổ sung: văn bản đồng ý/giấy phép, văn bản biểu giá.
"""
import datetime as dt
import os
import pandas as pd
import config


def describe_series(s: pd.Series, freq="1h"):
    full = pd.date_range(s.index.min(), s.index.max(), freq=freq)
    s = s.reindex(full)
    return dict(start=str(full[0]), end=str(full[-1]), n=len(s), valid=int(s.notna().sum()),
                missing_pct=100 * float(s.isna().mean()), mean=float(s.mean()), max=float(s.max()),
                weeks=len(full) / 168)


def main(out="DATASHEET.md"):
    L = [f"# Datasheet – Đề tài 15, Phần D\n\nSinh tự động ngày {dt.date.today()}\n"]
    if os.path.exists("data/weather.csv"):
        wx = pd.read_csv("data/weather.csv", index_col=0, parse_dates=True)
        L += ["## 1. Thời tiết (bức xạ, nhiệt độ)",
              "- Nguồn: Open-Meteo Historical Weather API (https://archive-api.open-meteo.com/v1/archive); dữ liệu tái phân tích, không phải đo tại chỗ.",
              f"- Vị trí: {config.LAT}N, {config.LON}E (Bangkok); múi giờ {config.TZ}",
              "- Biến: temperature_2m, shortwave_radiation, direct_normal_irradiance, diffuse_radiation, cloud_cover",
              f"- Ngày truy xuất: [ĐIỀN: ngày chạy fetch_weather.py]  (file tạo lúc {dt.datetime.fromtimestamp(os.path.getmtime('data/weather.csv')):%Y-%m-%d})",
              "- Giấy phép/ghi nguồn: [ĐIỀN TAY theo điều khoản hiện hành của Open-Meteo]"]
        for c in ("ghi", "temp"):
            d = describe_series(wx[c])
            L.append(f"- {c}: {d['start']} → {d['end']}, {d['n']} giờ, thiếu {d['missing_pct']:.2f}%, TB {d['mean']:.1f}, max {d['max']:.1f}")
        L.append(f"- Độ dài: {len(wx)/8760:.2f} năm (yêu cầu ≥ 2 năm)\n")
    if os.path.exists("data/load_hourly.csv"):
        ld = pd.read_csv("data/load_hourly.csv", index_col=0, parse_dates=True)["load_kw"]
        d = describe_series(ld)
        L += ["## 2. Phụ tải",
              "- Nguồn: CU-BEMS, Pipattanasomporn, Chitalia, Songsiri (2020), Scientific Data 7:241, doi:10.1038/s41597-020-00582-3; Chulalongkorn University, Bangkok. CC BY 4.0.",
              "- Gốc: công suất (kW) từng nhóm tải theo phút; xử lý: loại giá trị âm/vượt ngưỡng, nội suy khe ≤ 5 phút, trung bình theo giờ, cộng các nhóm tải (xem clean_cubems.py).",
              f"- Sau xử lý: {d['start']} → {d['end']}, {d['valid']} giờ hợp lệ / {d['n']} ({d['missing_pct']:.2f}% thiếu), ≈ {d['valid']/168:.1f} tuần hợp lệ (yêu cầu ≥ 8 tuần)",
              f"- Tải TB {d['mean']:.1f} kW, cực đại {d['max']:.1f} kW",
              "- Dữ liệu người: tòa nhà công cộng, không có thông tin cá nhân; nguồn công bố mở. [ĐIỀN TAY nếu có thêm văn bản cho phép]",
              "- Hạn chế: tòa nhà ở Thái Lan (khí hậu nhiệt đới tương tự miền Nam VN) dùng làm đại diện cho tòa văn phòng; chuyển bối cảnh sang biểu giá Việt Nam.\n"]
    L += ["## 3. Biểu giá",
          "- Văn bản: Quyết định 4495/QĐ-BCT ngày 30/11/2017 (hiệu lực 01/12/2017), giá bán lẻ điện cho kinh doanh. [ĐIỀN TAY: cấp điện áp, giá 3 khung, số trang Phụ lục]",
          "- Khung giờ: Thông tư 16/2014/TT-BCT. [ĐIỀN TAY: ngày truy cập văn bản]",
          f"- Giá dùng trong mô hình: {config.TARIFF}  (đã xác nhận: {config.TARIFF_VERIFIED})\n",
          "## 4. PV",
          f"- Không có số liệu biến tần. Sản lượng 'thật' = mô hình vật lý, kWp = {config.PV_KWP} (hoặc chuỗi PVGIS nếu dùng). Hồi quy học từ bức xạ → công suất.\n"]
    if os.path.exists("data/hourly.csv"):
        h = pd.read_csv("data/hourly.csv", index_col=0, parse_dates=True)
        L += ["## 5. Bảng ghép theo giờ", f"- {len(h)} giờ, {h.index.min()} → {h.index.max()}; cột: {', '.join(h.columns)}\n"]
    open(out, "w", encoding="utf-8").write("\n".join(L))
    print("đã ghi", out)


if __name__ == "__main__":
    main()
