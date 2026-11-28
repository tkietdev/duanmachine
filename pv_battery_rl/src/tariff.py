import numpy as np
import pandas as pd
import warnings
from src import config


def _tier(dow: int, minute_of_day: int) -> str:
    h = minute_of_day / 60.0
    if h >= 22 or h < 4:
        return "offpeak"
    if dow < 6 and (9.5 <= h < 11.5 or 17 <= h < 20):
        return "peak"
    return "normal"


def build_price_table(tariff=None) -> np.ndarray:
    tariff = tariff or config.TARIFF
    if not config.TARIFF_VERIFIED:
        warnings.warn("TARIFF chưa được xác nhận từ QĐ 4495/QĐ-BCT - chỉ dùng để chạy thử.")
    tab = np.zeros((7, 24))
    for d in range(7):
        for h in range(24):
            tab[d, h] = np.mean([tariff[_tier(d, h * 60 + m)] for m in range(60)])
    return tab


def hourly_price(index: pd.DatetimeIndex, tariff=None) -> np.ndarray:
    tab = build_price_table(tariff)
    return tab[index.dayofweek.values, index.hour.values]
