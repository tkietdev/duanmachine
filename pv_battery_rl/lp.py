"""LP điều độ pin.  Dùng cho (a) cận dưới biết trước tương lai (B.6), (b) lõi của MPC.

min  sum_t [ price_t g_t - sell_t e_t + kappa (c_t + d_t) ] dt  - v_term * s_T
s.t. s_{t+1} = s_t + eta_c c_t dt - d_t dt / eta_d
     g_t - e_t = load_t - pv_t + c_t - d_t           (cân bằng công suất)
     0<=c,d<=P ; g,e>=0 ; smin<=s<=smax ; s_0 cho trước
Khi eta<1 và kappa>0, sạc và xả đồng thời không bao giờ có lợi -> LP lồi vẫn đúng với mô hình đơn giản.
"""
import numpy as np
from scipy.optimize import linprog
from scipy import sparse
from config import Battery


def solve_lp(load, pv, price, sell, b: Battery, s0, v_term=0.0):
    load, pv, price = map(np.asarray, (load, pv, price))
    sell = np.broadcast_to(np.asarray(sell, dtype=float), load.shape)
    T = len(load)
    n = 5 * T + 1
    ic, idd, ig, ie, isoc = 0, T, 2 * T, 3 * T, 4 * T
    cost = np.zeros(n)
    cost[ic:ic + T] = b.kappa * b.dt
    cost[idd:idd + T] = b.kappa * b.dt
    cost[ig:ig + T] = price * b.dt
    cost[ie:ie + T] = -sell * b.dt
    cost[isoc + T] = -v_term

    r = np.arange(T)
    rows, cols, vals = [], [], []
    # dynamics: s[t+1] - s[t] - eta_c dt c[t] + dt/eta_d d[t] = 0
    for rr, cc, vv in ((r, isoc + r + 1, 1.0), (r, isoc + r, -1.0),
                       (r, ic + r, -b.eta_c * b.dt), (r, idd + r, b.dt / b.eta_d)):
        rows.append(rr); cols.append(cc); vals.append(np.full(T, vv))
    # balance: g - e - c + d = load - pv
    for rr, cc, vv in ((T + r, ig + r, 1.0), (T + r, ie + r, -1.0), (T + r, ic + r, -1.0), (T + r, idd + r, 1.0)):
        rows.append(rr); cols.append(cc); vals.append(np.full(T, vv))
    A = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(2 * T, n))
    beq = np.concatenate([np.zeros(T), load - pv])
    bounds = ([(0, b.P)] * T + [(0, b.P)] * T + [(0, None)] * T + [(0, None)] * T
              + [(s0, s0)] + [(b.smin, b.smax)] * T)
    res = linprog(cost, A_eq=A, b_eq=beq, bounds=bounds, method="highs")
    if res.status != 0:
        raise RuntimeError(f"LP thất bại: {res.message}")
    x = res.x
    c, d, s = x[ic:ic + T], x[idd:idd + T], x[isoc:isoc + T + 1]
    return dict(obj=res.fun, c=c, d=d, p=c - d, s=s, g=x[ig:ig + T], e=x[ie:ie + T])
