"""Kiểm thử nhanh: python test_pipeline.py"""
import warnings
import numpy as np
import synthetic
import build_dataset as bd
import baselines, battery as bat, lp
from config import Battery
from env import BatteryPVEnv, rollout

warnings.filterwarnings("ignore", message="TARIFF")


def main():
    b = Battery()
    wx = synthetic.make_weather(days=120)
    df, _ = bd.build(synthetic.make_load(wx.index), wx)
    te = df.iloc[-720:]
    v = baselines.v_term_of(te)

    # 1) ràng buộc vật lý luôn thỏa trên mọi chính sách
    env = BatteryPVEnv(te, b, ep_len=168)
    rng = np.random.default_rng(0)
    obs, _ = env.reset(seed=0)
    for _ in range(500):
        obs, r, term, trunc, info = env.step(rng.uniform(-1, 1, size=1))
        assert b.smin - 1e-9 <= info["s"] <= b.smax + 1e-9
        assert abs(info["p"]) <= b.P + 1e-9
        assert obs.shape == env.observation_space.shape and np.isfinite(obs).all()
        if trunc:
            obs, _ = env.reset()
    print("OK 1: ràng buộc SoC/công suất")

    # 2) LP là cận dưới của mọi chính sách (adj_cost)
    out, runs = baselines.evaluate_all(te, b)
    lp_cost = out.loc["lp_oracle", "adj_cost"]
    assert (out["adj_cost"] >= lp_cost - 1e-3).all(), out["adj_cost"]
    print("OK 2: LP <= mọi phương pháp")

    # 3) Env tái hiện đúng chi phí của LP (nhất quán env <-> baseline)
    p_lp, _ = runs["lp_oracle"]
    it = iter(p_lp)
    env2 = BatteryPVEnv(te, b, ep_len=len(te), v_term=v)
    ps, sf = rollout(env2, lambda o: np.array([next(it) / b.P]))
    m = baselines.metrics(te, ps, sf, b, v)
    assert abs(m["adj_cost"] - lp_cost) / lp_cost < 1e-6, (m["adj_cost"], lp_cost)
    print("OK 3: env == LP về chi phí")

    # 4) tổng thưởng của env = -chi phí hiệu chỉnh / hệ số
    env3 = BatteryPVEnv(te, b, ep_len=len(te), v_term=v)
    it = iter(p_lp)
    obs, _ = env3.reset(options={"start": 0, "length": len(te)})
    tot, done = 0.0, False
    while not done:
        obs, r, _, done, _ = env3.step(np.array([next(it) / b.P])); tot += r
    assert abs(-tot * env3.rscale - lp_cost) / lp_cost < 1e-6
    print("OK 4: tổng thưởng = -chi phí hiệu chỉnh")

    try:
        from gymnasium.utils.env_checker import check_env
        check_env(env, skip_render_check=True)
        print("OK 5: gymnasium check_env")
    except Exception as e:
        print("check_env:", e)


if __name__ == "__main__":
    main()
