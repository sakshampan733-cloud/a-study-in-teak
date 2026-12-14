# The study window's curtains, as real cloth (owner, 15 Dec: "the curtains look atrocious"; "in front of the frame… if I'm sitting in
# there and I close the curtains, you won't be able to see me"; his two window photographs: white sheers full across the glass, red
# drapes hanging straight at the sides). Each panel is a flat piece of cloth that does not stretch, remembers being flat, has weight and
# cannot pass through itself. It is hooked up pleated across the opening, drawn aside, and left to fall still; nobody places a fold.
#   tools/.venv/bin/python tools/walk/hyper/curtain_sim.py [panel …]   → tex/hyper/cloth_<panel>.npz   (position-based dynamics, small steps)
import numpy as np, os, sys, time
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tex/hyper"); F = np.float32
def panel(name, flat, top, hem, y0, closed, opened, waves, step, cb, cbv, thick, seed, gust=1.0, box=None, lean=0.0):
    r = np.random.default_rng(seed); nu = int(round(flat / step)) + 1; drop = top - hem; nv = int(round(drop / step)) + 1; du, dv = flat / (nu - 1), drop / (nv - 1); sg = np.sign(closed[1] - closed[0])
    hook = np.r_[0, np.cumsum(r.uniform(.6, 1.45, waves))]; hook /= hook[-1]; gath = np.r_[0, np.cumsum(r.uniform(.7, 1.35, waves))]; gath /= gath[-1]; am = r.uniform(.72, 1.15, waves + 1); U = np.linspace(0, 1, nu * 6); ph = np.interp(U, gath, np.arange(waves + 1))
    def head(x01):
        def at(a): w = abs(x01[1] - x01[0]) / waves; return x01[0] + (x01[1] - x01[0]) * np.interp(ph, np.arange(waves + 1), hook) + sg * .20 * w * np.sin(4 * np.pi * ph), y0 + a * np.interp(ph, np.arange(waves + 1), am) * np.sin(2 * np.pi * ph)
        lo, hi = 0.0, .3
        for _ in range(40): m = (lo + hi) / 2; x, y = at(m); lo, hi = (m, hi) if np.hypot(np.diff(x), np.diff(y)).sum() < flat else (lo, m)
        x, y = at(lo); L = np.r_[0, np.cumsum(np.hypot(np.diff(x), np.diff(y)))]; q = np.linspace(0, L[-1], nu); return np.stack([np.interp(q, L, x), np.interp(q, L, y)], -1).astype(F)
    H0, H1 = head(closed), head(opened); P = np.empty((nv, nu, 3), F); P[..., :2] = H0[None]; P[..., 2] = (top - np.arange(nv) * dv)[:, None]; P[..., 1] += (r.standard_normal((1, nu)) * .0008).astype(F) * np.linspace(0, 1, nv, dtype=F)[:, None]
    nh = max(2, int(.05 / dv)); w = np.ones((nv, nu), F); w[:nh] = 0; Q = P.copy(); V = np.zeros_like(P); h = 1 / 60 / 10; T = 5.2; n = int(T / h); t0 = time.time()
    def con(a, b, L, alpha, push=False):                                         # keep two points a set distance apart; a soft one gives way
        d = P[a] - P[b]; l = np.sqrt((d * d).sum(-1)) + 1e-9; C = l - L
        if push: C = np.minimum(C, 0)
        wa, wb = w[a], w[b]; k = (-C / (wa + wb + alpha / h ** 2 + 1e-9) / l)[..., None] * d; P[a] += wa[..., None] * k; P[b] -= wb[..., None] * k
    S = slice
    def pairs(k, ax):                                                            # colours, so that no point is moved twice at once
        for c in range(2 * k):
            N = nu if ax else nv; i = np.arange(N - k); i = i[(i // k) % 2 == c // k]; i = i[(i % k) == c % k]
            if len(i): yield (S(None), i) if ax else (i, S(None)), (S(None), i + k) if ax else (i + k, S(None))
    HO = [(list(pairs(1, 1)), du)]; VE = [(list(pairs(1, 0)), dv)]; BH = [(list(pairs(k, 1)), du * k, cb * m) for k, m in ((2, 1), (4, 1.6), (7, 3.5))]; BV = [(list(pairs(k, 0)), dv * k, cbv * m) for k, m in ((2, 1), (5, 1.5))]
    dg = float(np.hypot(du, dv)); SH = []
    for c in range(2):
        j = np.arange(c, nv - 1, 2)
        SH += [((np.ix_(j, np.arange(nu - 1))), (np.ix_(j + 1, np.arange(1, nu)))), ((np.ix_(j, np.arange(1, nu))), (np.ix_(j + 1, np.arange(nu - 1))))]
    I = np.abs(np.arange(nu)[:, None] - np.arange(nu)[None, :]) > max(3, int(1.6 * thick / du)); gp = r.uniform(0, 6.28, (4, 3))
    for s in range(n):
        t = s * h; a = np.clip((t - .25) / 1.3, 0, 1); a = a * a * (3 - 2 * a); hd = H0 * (1 - a) + H1 * a; calm = np.clip((3.0 - t) / 1.2, 0, 1)
        V[..., 2] -= 9.81 * h
        if calm > 0:
            zz = P[..., 2]; xx = P[..., 0]; g = sum(np.sin(q[0] + t * f + zz * kz + xx * kx) for q, f, kz, kx in zip(gp, (3.1, 5.3, 2.2, 7.1), (3, 7, 1.4, 5), (9, 4, 17, 23))); V[..., 1] += F(gust * calm * .55 * h) * g; V[..., 0] += F(gust * calm * .30 * h) * np.sin(g * 1.7 + 1)
        V *= F(1 - h * (1.2 + 3.2 * (t > 3.2))); Q[:] = P; P += V * F(h) * w[..., None]; P[:nh, :, :2] = hd[None]; P[:nh, :, 2] = (top - np.arange(nh) * dv)[:, None]
        for L_, l0, al in BH:
            for A, B in L_: con(A, B, l0, al, True)
        for L_, l0, al in BV:
            for A, B in L_: con(A, B, l0, al, True)
        for A, B in SH: con(A, B, dg, 4e-6)
        for L_, l0 in HO + VE + VE:
            for A, B in L_: con(A, B, l0, 1e-9)
        d = P[nh:] - P[nh - 1][None]; l = np.sqrt((d * d).sum(-1)) + 1e-9; P[nh:] = P[nh - 1][None] + d * np.minimum(1, (np.arange(1, nv - nh + 1) * dv)[:, None] / l)[..., None]      # no thread is longer than it was woven
        if s % 5 == 0 and thick:                                                 # fold against fold, height by height
            R_ = P[nh:]; x, y = R_[..., 0], R_[..., 1]; dx = x[:, :, None] - x[:, None, :]; dy = y[:, :, None] - y[:, None, :]; d2 = dx * dx + dy * dy; hit = (d2 < thick * thick) & I[None]
            if hit.any():
                l = np.sqrt(d2 + 1e-10); k = np.where(hit, (thick - l) / l * .5, 0); m = np.maximum(hit.sum(2), 1); R_[..., 0] += (k * dx).sum(2) / m; R_[..., 1] += (k * dy).sum(2) / m
        if box: box(P)
        V = (P - Q) / F(h); sp = np.sqrt((V * V).sum(-1)); V *= np.minimum(1, 4 / (sp + 1e-6))[..., None]
        if s % 1000 == 999: print(name, f"{t:.1f}s of cloth, {time.time() - t0:.0f}s", "speed", round(float(sp.mean()), 4), flush=True)
    uv = np.stack(np.meshgrid(np.arange(nu) * du, drop - np.arange(nv) * dv), -1).astype(F); np.savez(os.path.join(out, f"cloth_{name}.npz"), P=P, uv=uv, seed=seed); print("PANEL", name, P.shape, P.reshape(-1, 3).min(0).round(3), P.reshape(-1, 3).max(0).round(3), flush=True)
def room(P):                                                                     # counter, pilaster, trim, the right-hand wall, and clear of the lamp on the pilaster
    y = P[..., 1]; x = P[..., 0]; z = P[..., 2]; m = (z < .692) & (y > -.361); y[m] = -.361; m = (x < 3.286) & (y > -.348); y[m] = -.348; np.minimum(y, -.304, out=y); np.clip(x, 3.293, 4.543, out=x)
def bay(P): y = P[..., 1]; np.clip(y, .004, .074, out=y); np.clip(P[..., 0], 3.332, 4.531, out=P[..., 0])
# one sheer is pushed a hand's width aside: that is where the sun gets in
PAN = {"velvet_l": lambda: panel("velvet_l", 1.18, 2.392, .655, -.418, (3.302, 3.70), (3.304, 3.555), 7, .0085, 1.5e-4, 5e-5, .009, 3, 1.0, room), "velvet_r": lambda: panel("velvet_r", 1.18, 2.392, .655, -.418, (4.536, 4.14), (4.534, 4.283), 7, .0085, 1.5e-4, 5e-5, .009, 12, 1.0, room),
       "sheer_l": lambda: panel("sheer_l", .72, 2.334, .7415, .036, (3.338, 3.70), (3.338, 3.515), 6, .0085, 1.2e-3, 4e-4, .004, 21, .5, bay), "sheer_r": lambda: panel("sheer_r", 1.80, 2.334, .7415, .040, (4.524, 3.70), (4.524, 3.645), 15, .0085, 1.2e-3, 4e-4, .004, 34, .5, bay)}
for n in sys.argv[1:] or PAN: PAN[n]()
