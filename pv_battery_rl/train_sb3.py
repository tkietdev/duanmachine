"""Huấn luyện PPO / SAC (Stable-Baselines3) trên BatteryPVEnv, đánh giá trên tập kiểm tra.

  python train_sb3.py --algo ppo --steps 200000 --seeds 5 --data data/hourly.csv
  python train_sb3.py --algo sac --steps 100000 --seeds 5 --synthetic

Quy trình: chọn siêu tham số trên VAL, báo cáo trên TEST (mean ± std qua các seed).
PPO tự cài đặt ở Phần A: bọc thành act_fn(obs)->action rồi truyền vào env.rollout như bên dưới.
"""
import argparse
import sys
import types
import warnings
import numpy as np
import pandas as pd

# Tránh lỗi tương thích của tensorboard cũ (protobuf / np.bool8) khi không dùng tensorboard_log
if "torch.utils.tensorboard" not in sys.modules:
    _tb = types.ModuleType("torch.utils.tensorboard")
    _tb.SummaryWriter = object
    sys.modules["torch.utils.tensorboard"] = _tb

from stable_baselines3 import PPO, SAC
from stable_baselines3.common.monitor import Monitor
import build_dataset as bd
import baselines
from config import Battery
from env import BatteryPVEnv, rollout

warnings.filterwarnings("ignore", message="TARIFF")


def make_env(df, b, ep_len=168, seed=0):
    return Monitor(BatteryPVEnv(df, b, ep_len=ep_len, seed=seed))


def eval_model(model, df, b):
    env = BatteryPVEnv(df, b, ep_len=len(df))
    act = lambda o: model.predict(o, deterministic=True)[0]
    p, sf = rollout(env, act, start=0, length=len(df))
    return baselines.metrics(df, p, sf, b, baselines.v_term_of(df))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--algo", choices=["ppo", "sac"], default="ppo")
    ap.add_argument("--steps", type=int, default=200_000)
    ap.add_argument("--seeds", type=int, default=5)
    ap.add_argument("--data", default="data/hourly.csv")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--sigma", type=float, default=0.15)
    a = ap.parse_args()

    b = Battery()
    if a.synthetic:
        import synthetic
        wx = synthetic.make_weather(days=200)
        df, _ = bd.build(synthetic.make_load(wx.index), wx, sigma=a.sigma)
    else:
        df = pd.read_csv(a.data, index_col=0, parse_dates=True)
    tr, va, te = bd.split_time(df)

    ref, _ = baselines.evaluate_all(te, b)
    base, orc = ref.loc["no_battery", "adj_cost"], ref.loc["lp_oracle", "adj_cost"]

    rows = []
    for seed in range(a.seeds):
        env = make_env(tr, b, seed=seed)
        if a.algo == "ppo":
            model = PPO("MlpPolicy", env, seed=seed, n_steps=2048, batch_size=256, n_epochs=10,
                        gamma=0.99, gae_lambda=0.95, clip_range=0.2, ent_coef=0.0, verbose=0)
        else:
            model = SAC("MlpPolicy", env, seed=seed, learning_rate=3e-4, buffer_size=200_000,
                        batch_size=256, gamma=0.99, verbose=0)
        model.learn(a.steps)
        m_val = eval_model(model, va, b)       # dùng để chọn siêu tham số
        m_te = eval_model(model, te, b)
        m_te["saving_ratio_vs_LP"] = (base - m_te["adj_cost"]) / max(base - orc, 1e-9)
        m_te["val_adj_cost"] = m_val["adj_cost"]
        rows.append(m_te)
        print(f"seed {seed}: test adj_cost={m_te['adj_cost']:.4g}  saving/LP={m_te['saving_ratio_vs_LP']:.3f}")

    res = pd.DataFrame(rows)
    print("\nRL", a.algo.upper(), "(mean ± std):")
    print(pd.DataFrame({"mean": res.mean(), "std": res.std(ddof=1) if len(res) > 1 else 0}).round(4))
    print("\nChuẩn:")
    print(ref.round(3))
