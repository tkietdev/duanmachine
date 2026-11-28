"""Tham số hệ thống. Sửa tại đây, không rải số trong mã."""
from dataclasses import dataclass

# --- Địa điểm thời tiết: Bangkok (cùng nơi với tòa nhà CU-BEMS) ---
LAT, LON = 13.74, 100.53
TZ = "Asia/Bangkok"
WEATHER_START, WEATHER_END = "2017-01-01", "2019-12-31"   # >= 2 năm, bao trọn thời gian có tải

# --- Quy mô PV (kWp). Chọn theo mức tổng hợp tải bạn dùng (1 tầng ~100 kW, cả tòa ~700 kW đỉnh) ---
PV_KWP = 100.0

# --- Biểu giá: bảng giá bán lẻ KINH DOANH theo QĐ 4495/QĐ-BCT (hiệu lực 01/12/2017).
# !!! ĐIỀN LẠI từ Phụ lục của quyết định theo cấp điện áp của bạn. Mới xác nhận: cao điểm 22kV+ = 3923.
# Hai số còn lại dưới đây là GIÁ TRỊ TẠM để chạy thử, KHÔNG phải số liệu đã kiểm chứng.
TARIFF = dict(peak=3923.0, normal=2400.0, offpeak=1400.0)   # đồng/kWh
TARIFF_VERIFIED = False
SELL_PRICE = 0.0        # đồng/kWh bán dư lên lưới (0 = không được bán)


@dataclass
class Battery:
    E: float = 300.0          # kWh danh định
    P: float = 100.0          # kW công suất sạc/xả tối đa (phía AC)
    eta_c: float = 0.95
    eta_d: float = 0.95
    smin_frac: float = 0.10
    smax_frac: float = 0.90
    kappa: float = 500.0      # đồng/kWh thông lượng = giá_pin / (2*E*số_chu_kỳ*DoD) (ví dụ minh họa)
    dt: float = 1.0           # giờ

    @property
    def smin(self): return self.smin_frac * self.E

    @property
    def smax(self): return self.smax_frac * self.E

    @property
    def s0(self): return 0.5 * self.E
