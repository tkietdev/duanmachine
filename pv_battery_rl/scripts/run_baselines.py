
import argparse
import os
import sys
import warnings
import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts import build_dataset as bd
from src import baselines
from src.config import Battery

warnings.filterwarnings("ignore", message="TARIFF")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default="data/processed/hourly.csv")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--sigma", type=float, default=0.15)
    a = ap.parse_args()
    b = Battery()
    if a.synthetic:
        from src import synthetic
        wx = synthetic.make_weather(days=200)
        load = synthetic.make_load(wx.index)
        df, met = bd.build(load, wx, sigma=a.sigma)
        print("PV regression:", met)
    else:
        df = pd.read_csv(a.data, index_col=0, parse_dates=True)
    tr, va, te = bd.split_time(df)
    print(f"train {len(tr)}h | val {len(va)}h | test {len(te)}h")
    out, _ = baselines.evaluate_all(te, b)
    pd.set_option("display.width", 200)
    print(out.round(3))
