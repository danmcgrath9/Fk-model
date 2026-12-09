import re, numpy as np
def groups(D):
    ri = D["race_idx"]; nR = int(np.asarray(D["race_idx"]).max()) + 1; N = len(ri); col = lambda n: D["X"][:, list(D["cols"]).index(n)].astype(float)
    Pp = D["P"].astype(float); pf = list(D["past_fields"]); g = lambda n: Pp[:, :, pf.index(n)]
    israce = (g("trial") != 1) & np.isfinite(g("days_before")); rows = np.arange(N); has1 = israce.any(1); j0 = israce.argmax(1)
    lf = np.where(has1, g("finish")[rows, j0], np.nan)
    nj = lambda s: re.sub(r"\(.*?\)", "", str(s)).strip().lower()
    jk = np.array([nj(x) for x in D["jockey"]]); pj = D["past_jockeys"]; ljk = np.array([nj(pj[i, j0[i]]) if has1[i] else "" for i in range(N)])
    jsame = has1 & (ljk != "") & (ljk == jk)
    tloc = np.array([re.sub(r"[^a-z]", "", str(t).lower()) for t in D["training_location"]])
    strip = lambda t: re.sub(r"[^a-z]", "", str(t).lower().replace(" park", "").replace(" synthetic", "").replace(" hillside", "").replace(" lakeside", "").replace(" heath", ""))
    trk = np.array([strip(t) for t in D["track"]])[ri]; going = np.asarray(D["going"], float)[ri]
    wetw = np.nan_to_num(col("f_goingForm_slow_w")) + np.nan_to_num(col("f_goingForm_heavy_w"))
    habit = col("raw_settle_share"); lead = np.nan_to_num((habit <= 0.15).astype(float)); nlead = np.bincount(ri, weights=lead, minlength=nR)[ri]
    dsw = col("daysSinceLastWin")
    G = np.column_stack([(lf == 1) & jsame, (tloc == trk) & (tloc != ""), np.isin(going, [2, 3]) & (wetw >= 1), (dsw > 0) & (dsw <= 30),
                         (lead == 1) & (nlead >= 3)]).astype(float)
    return G
NAMES = ["last-start winner, same jockey", "trained at today's course", "wet track, wet winner before", "won within 30 days", "habitual leader, 3+ leaders"]
def fit(p, G, ri, won, l2=20.0, iters=400, lr=0.5):
    """conditional logit offsets: maximise sum over races of log p'(winner), L2 penalty l2 * |b|^2"""
    bta = np.zeros(G.shape[1]); nR = ri.max() + 1; lp = np.log(np.maximum(p, 1e-12))
    for _ in range(iters):
        u = lp + G @ bta; u -= u.max(); e = np.exp(u); s = np.bincount(ri, e, nR)[ri]; pp = e / s
        grad = (G * (won - pp)[:, None]).sum(0) - 2 * l2 * bta
        hess = (G * G * (pp * (1 - pp))[:, None]).sum(0) + 2 * l2
        bta += lr * grad / hess
    return bta
def apply(p, G, ri, bta):
    u = np.log(np.maximum(p, 1e-12)) + G @ bta; e = np.exp(u - u.max()); return e / np.bincount(ri, e, ri.max() + 1)[ri]
