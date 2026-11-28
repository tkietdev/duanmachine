"""Vật lý pin + hạch toán chi phí, DÙNG CHUNG cho env, rule, MPC để mọi phương pháp so sánh công bằng.

Quy ước: p > 0 là sạc (công suất phía lưới/AC), p < 0 là xả.
  sạc : s += eta_c * p * dt
  xả  : s += p * dt / eta_d      (p âm)
net = load - pv + p  (kW lấy từ lưới; âm = dư, xuất lưới)
chi phí bước = price*max(net,0) - sell*max(-net,0) + kappa*|p|   (nhân dt)
Giá trị cuối kỳ: mọi phương pháp được tính 'chi phí hiệu chỉnh' = chi phí - v_term*(s_T - s_0).
"""
import numpy as np
from config import Battery


def step(s, p_cmd, b: Battery):
    p = float(np.clip(p_cmd, -b.P, b.P))
    if p > 0:
        p = min(p, (b.smax - s) / (b.eta_c * b.dt))
        s2 = s + b.eta_c * p * b.dt
    else:
        p = max(p, -(s - b.smin) * b.eta_d / b.dt)
        s2 = s + p * b.dt / b.eta_d
    return p, s2


def step_cost(p, load, pv, price, sell, b: Battery):
    net = load - pv + p
    imp, exp = max(net, 0.0), max(-net, 0.0)
    return (price * imp - sell * exp + b.kappa * abs(p)) * b.dt, imp, exp
