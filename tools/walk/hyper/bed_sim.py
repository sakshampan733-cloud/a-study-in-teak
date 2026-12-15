# The bed, made (owner, 15 Dec: same bed, same arrangement; the bedding looked cut from foam). Every piece is cloth that does not stretch, sewn
# to size, filled, and left to settle on this bed; nobody draws a crease. The order is the order you make a bed in.
#   tools/.venv/bin/python tools/walk/hyper/bed_sim.py duvet | sheet | throw | euro | std | lumbar      → tex/hyper/bed_<piece>.npz (metres, the room's own axes)
import numpy as np, os, sys, time
out = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tex/hyper/"); F = np.float32; CX = 2.3375
MAT = (1.423, 3.252, -5.645, -3.664, .509); BASE = (1.373, 3.302, -5.70, -3.613, .280); HEADB = (1.405, 3.270, -5.645, .984); WALL = -5.744      # mattress, base: x0 x1 y0 y1 top; headboard: x0 x1 front top; the panels behind
def smooth(a, s):
    r = int(s * 3) | 1; k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum(); p = np.pad(a, r, mode="edge"); f = lambda x, ax: np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), ax, x); return f(f(p, 0), 1).astype(F)
def noise2(r, nv, nu, sv, su):                                                  # a smooth random field, its lumps sv × su points across
    f = np.fft.rfft2(r.standard_normal((nv * 2, nu * 2))); q = (np.fft.fftfreq(nv * 2)[:, None] * sv) ** 2 + (np.fft.rfftfreq(nu * 2)[None] * su) ** 2; g = np.fft.irfft2(f * np.exp(-6 * q), s=(nv * 2, nu * 2))[:nv, :nu]; return (g / g.std()).astype(F)
def cols(N, k):                                                                 # pairs k apart, coloured so that no point is moved twice at once
    for c in range(2 * k):
        if c + k < N: n = len(range(c, N - k, 2 * k)); yield slice(c, c + 2 * k * n, 2 * k), slice(c + k, c + k + 2 * k * n, 2 * k)
class Cloth:
    """one rectangle of cloth, nv × nu points; lu, lv the sewn lengths between neighbours (they carry the slack); bend = [(reach, softness)]"""
    def __init__(s, P, lu, lv, bend, shear=4e-6, w=None):
        s.P = P.astype(F); s.V = np.zeros_like(s.P); s.lu, s.lv = lu.astype(F), lv.astype(F); s.nv, s.nu = P.shape[:2]; s.w = np.ones((s.nv, s.nu), F) if w is None else w.astype(F); s.bend = bend; s.shear = shear; A = slice(None); s.C = []
        for a, b in cols(s.nu, 1): s.C.append(((A, a), (A, b), s.lu[:, a], 1e-9, 0))
        for a, b in cols(s.nv, 1): s.C.append(((a, A), (b, A), s.lv[a, :], 1e-9, 0))
        cu, cv = np.cumsum(np.pad(s.lu, ((0, 0), (1, 0))), 1), np.cumsum(np.pad(s.lv, ((1, 0), (0, 0))), 0); s.B = []
        for k, al in bend:
            for a, b in cols(s.nu, k): s.B.append(((A, a), (A, b), cu[:, b] - cu[:, a], al, 1))
            for a, b in cols(s.nv, k): s.B.append(((a, A), (b, A), cv[b, :] - cv[a, :], al, 1))
        s.T = []                                                                 # and no thread is longer than it was woven, however far apart its ends
        for k in (5, 6, 8, 10, 13, 17, 22, 29, 37, 48, 62, 80, 104):
            t_ = []
            if k < s.nu - 1: t_ += [((A, a), (A, b), cu[:, b] - cu[:, a], 4e-7, -1) for a, b in cols(s.nu, k)]
            if k < s.nv - 1: t_ += [((a, A), (b, A), cv[b, :] - cv[a, :], 4e-7, -1) for a, b in cols(s.nv, k)]
            s.T.append([t_[q] for q in np.random.default_rng(k).permutation(len(t_))])
        s.pick = np.random.default_rng(99)
        d = np.hypot(s.lu[:-1], s.lv[:, :-1]); s.S = []
        for c in (0, 1):
            a, b = slice(c, s.nv - 1, 2), slice(c + 1, s.nv, 2); s.S += [((a, slice(0, -1)), (b, slice(1, None)), d[a], shear, 0), ((a, slice(1, None)), (b, slice(0, -1)), d[a], shear, 0)]
    def con(s, L, h):
        P, w = s.P, s.w
        for a, b, l0, al, push in L:
            d = P[a] - P[b]; l = np.sqrt(np.einsum("...i,...i", d, d)) + 1e-9; c = l - l0
            if push > 0: np.minimum(c, 0, out=c)
            elif push < 0: np.maximum(c, 0, out=c)
            wa, wb = w[a], w[b]; k = (-c / ((wa + wb + al / h ** 2 + 1e-9) * l))[..., None] * d; P[a] += wa[..., None] * k; P[b] -= wb[..., None] * k
    def normals(s):
        P = s.P; du = np.empty_like(P); dv = np.empty_like(P); du[:, 1:-1] = P[:, 2:] - P[:, :-2]; du[:, 0] = 2 * (P[:, 1] - P[:, 0]); du[:, -1] = 2 * (P[:, -1] - P[:, -2]); dv[1:-1] = P[2:] - P[:-2]; dv[0] = 2 * (P[1] - P[0]); dv[-1] = 2 * (P[-1] - P[-2]); return np.cross(du, dv) / 4      # length = the area each point stands for
def run(cl, T, hooks, g=9.81, sub=10, air=1.6, name="", late=None, iters=1):
    h = 1 / 60 / sub; n = int(T / h); t0 = time.time()
    for k in range(n):
        t = k * h; Q = []
        for c in cl: c.V[..., 2] -= g * h * (c.w > 0)
        hooks["force"](t, h)
        for c in cl: c.V *= F(1 - h * (air if late is None or t < late[0] else late[1])); sp = np.sqrt(np.einsum("...i,...i", c.V, c.V)); c.V *= np.minimum(1, 3 / (sp + 1e-6))[..., None]; Q.append(c.P.copy()); c.P += c.V * F(h) * c.w[..., None]
        for c in cl: c.con(c.B, h); c.con(c.S, h)
        for _ in range(iters):
            if iters > 1:
                for c in cl: [c.con(c.T[int(c.pick.integers(lo, hi))], h) for lo, hi in ((0, 5), (5, 9), (9, 13))]         # a different reach every time, so the limit itself leaves no pattern
            for c in cl: c.con(c.C, h)
            hooks["weld"]()
        hooks["hit"](t, h, Q)
        for c, q in zip(cl, Q): c.V = (c.P - q) / F(h)
        if k % 400 == 399: print(name, f"{t:.1f}s of cloth, {time.time() - t0:.0f}s, speed", round(float(np.mean([np.sqrt((c.V ** 2).sum(-1)).mean() for c in cl])), 4), flush=True)
nop = lambda *a: None
def stay(P, Q, hit, mu):                                                        # cloth does not slide where it lies
    P[hit] = Q[hit] + (P[hit] - Q[hit]) * np.array([1 - mu, 1 - mu, 1], F)
def boxes(P, off, r=(.055, .012)):
    """the mattress and the base under it, rounded; push points out to `off` from them. → which points touched"""
    hit = np.zeros(P.shape[:-1], bool)
    for (x0, x1, y0, y1, top), q in zip((MAT, BASE), r):
        c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, top - 1], F); e = np.array([(x1 - x0) / 2 - q, (y1 - y0) / 2 - q, 1 - q], F); d = P - c; s = np.sign(d); a = np.abs(d) - e; o = np.maximum(a, 0); l = np.sqrt((o * o).sum(-1)); dist = l - q + np.minimum(a.max(-1), 0); m = dist < off
        if m.any(): nrm = np.where(l[m][:, None] > 1e-6, s[m] * o[m] / (l[m][:, None] + 1e-9), s[m] * (a[m] == a[m].max(-1, keepdims=True))); P[m] += (nrm * (off - dist[m])[:, None]).astype(F); hit |= m
    return hit
def grid_uv(nv, nu, W, H): return np.stack(np.meshgrid(np.linspace(0, W, nu), np.linspace(0, H, nv)), -1).astype(F)

# ═════ the duvet: first how the whole thing lies, then its cover, cut a little bigger than the down inside it ═════
def duvet():
    W, H = 2.229, 1.661; r = np.random.default_rng(5); y1 = MAT[3] + .150; st = .011; nu, nv = int(W / st) + 1, int(H / st) + 1; u, v = np.linspace(-W / 2, W / 2, nu), np.linspace(0, H, nv)
    P = np.zeros((nv, nu, 3), F); P[..., 0] = CX + u; P[..., 1] = (y1 - H) + v[:, None]; P[..., 2] = MAT[4] + .06 + .010 * noise2(r, nv, nu, 60, 60); c = Cloth(P, np.full((nv, nu - 1), W / (nu - 1)), np.full((nv - 1, nu), H / (nv - 1)), [(2, 1e-6), (5, 3e-6), (10, 2e-5)], 2e-6)
    def hit(t, h, Q): m = boxes(c.P, .012); stay(c.P, Q[0], m, .06 if t < 1 else .30)
    run([c], 3.0, dict(force=nop, weld=nop, hit=hit), name="duvet lies", late=(2.0, 6)); M = c.P; N = c.normals(); N /= np.linalg.norm(N, axis=-1, keepdims=True); N = np.stack([smooth(N[..., i], 2.5) for i in range(3)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
    st = .0062; mu_, mv_ = int(W / st) + 1, int(H / st) + 1; iu, iv = np.linspace(0, nu - 1.001, mu_), np.linspace(0, nv - 1.001, mv_); a, b = iv.astype(int), iu.astype(int); fv, fu = (iv - a)[:, None, None], (iu - b)[None, :, None]
    up = lambda X: ((X[a][:, b] * (1 - fu) + X[a][:, b + 1] * fu) * (1 - fv) + (X[a + 1][:, b] * (1 - fu) + X[a + 1][:, b + 1] * fu) * fv).astype(F)
    M, N = up(M), up(N); N /= np.linalg.norm(N, axis=-1, keepdims=True); e = np.minimum(np.minimum(np.arange(mu_), np.arange(mu_)[::-1])[None] * W / (mu_ - 1), np.minimum(np.arange(mv_), np.arange(mv_)[::-1])[:, None] * H / (mv_ - 1)).astype(F)
    rim = np.sqrt(np.clip(1 - (1 - np.clip(e / .055, 0, 1)) ** 2, 0, 1)); loft = (.034 * rim * (1 + .16 * noise2(r, mv_, mu_, 45, 45) + .10 * noise2(r, mv_, mu_, 20, 20))).astype(F)      # the down: thin at the sewn edge, uneven where it has shifted
    S0 = M + N * loft[..., None]; ln = lambda d: np.sqrt((d * d).sum(-1)); sl = lambda sv, su, lo, hi: np.clip(lo + (hi - lo) * (.5 + .42 * noise2(r, mv_, mu_, sv, su)), 0, hi * 1.3)
    c = Cloth(S0 + N * (.0012 * noise2(r, mv_, mu_, 6, 6))[..., None], ln(np.diff(S0, axis=1)) * (1 + sl(70, 26, .000, .030)[:, 1:]), ln(np.diff(S0, axis=0)) * (1 + sl(26, 70, .000, .022)[1:]), [(2, 6e-7), (4, 4e-6)], 5e-6)
    e1 = e < .004
    def force(t, h):
        d = ((c.P - M) * N).sum(-1); c.V += N * (np.clip(loft - d, 0, .02) * 5200 * h)[..., None]                         # the down pushes back where it is pressed
        if t < 1.1: q = F(min(1, t / .3) * (1 if t < .8 else (1.1 - t) / .3)); side = np.clip((np.abs(c.P[..., 0] - CX) - .93) / .1, 0, 1); c.V[..., 0] += q * 9 * h * side * np.sign(c.P[..., 0] - CX); foot = np.clip((c.P[..., 1] - (MAT[3] + .02)) / .08, 0, 1); c.V[..., 1] += q * 10 * h * foot      # pulled straight at the sides and the foot, as you do
    def hit(t, h, Q):
        d = ((c.P - M) * N).sum(-1); lo = loft * .55; m = d < lo; c.P[m] += N[m] * (lo - d)[m][:, None]; far = c.P - S0; l = ln(far); k = np.minimum(1, .030 / (l + 1e-9)); c.P = S0 + far * k[..., None]; c.P[e1] = S0[e1]; stay(c.P, Q[0], d < loft * 1.02, .10)
    run([c], 2.4, dict(force=force, weld=nop, hit=hit), name="its cover", late=(1.5, 9)); np.savez(out + "bed_duvet.npz", P=c.P, under=M - N * .004, uv=grid_uv(mv_, mu_, W, H)); print("DUVET", c.P.shape, c.P.reshape(-1, 3).min(0).round(3), c.P.reshape(-1, 3).max(0).round(3), "cover off the down by", ln(c.P - S0).mean().round(4))

# ═════ what lies on the duvet: it looks for the bit of duvet under it and stays out of it ═════
class Under:
    def __init__(s): s.D = np.load(out + "bed_duvet.npz")["P"].astype(F); t = Cloth(s.D, np.ones((s.D.shape[0], s.D.shape[1] - 1)), np.ones((s.D.shape[0] - 1, s.D.shape[1])), []); N = t.normals(); s.N = (N / np.linalg.norm(N, axis=-1, keepdims=True)).astype(F); s.ij = None
    def find(s, P):
        nv, nu = s.D.shape[:2]
        if s.ij is None:                                                        # first look: the whole duvet, coarsely
            q = s.D[::6, ::6]; qq = q.reshape(-1, 3); best = np.empty(P.shape[:-1], int); f = P.reshape(-1, 3); b = np.empty(len(f), int)
            for k in range(0, len(f), 2000): b[k:k + 2000] = ((f[k:k + 2000, None] - qq[None]) ** 2).sum(-1).argmin(1)
            b = b.reshape(P.shape[:-1]); s.ij = [b // q.shape[1] * 6, b % q.shape[1] * 6]; reach = (6, 3, 2, 1)
        else: reach = (2, 1)
        for R_ in reach:
            I, J = s.ij; bd = None
            for a in (-R_, 0, R_):
                for b in (-R_, 0, R_):
                    i, j = np.clip(I + a, 0, nv - 1), np.clip(J + b, 0, nu - 1); d = P - s.D[i, j]; d = np.einsum("...i,...i", d, d)
                    if bd is None: bd, bi, bj = d, i, j
                    else: m = d < bd; bd = np.where(m, d, bd); bi = np.where(m, i, bi); bj = np.where(m, j, bj)
            s.ij = [bi, bj]
        return s.D[bi, bj], s.N[bi, bj]
    def push(s, P, Q, off, mu, edge=True):
        q, n = s.find(P); nv, nu = s.D.shape[:2]; d = np.einsum("...i,...i", P - q, n); m = (d < off) & (d > -.06)
        if edge: I, J = s.ij; m &= ~(((I == 0) | (I == nv - 1) | (J == 0) | (J == nu - 1)) & (d < -.02))
        P[m] += n[m] * (off - d[m])[:, None]; pq = P[m] - Q[m]; nn = n[m]; t_ = pq - nn * np.einsum("...i,...i", pq, nn)[:, None]; P[m] -= t_ * mu; return m
def throw():
    L, W = 2.250, .620; r = np.random.default_rng(8); st = .0078; nu, nv = int(L / st) + 1, int(W / st) + 1; yc = -4.144; u, v = np.linspace(-L / 2, L / 2, nu), np.linspace(-W / 2, W / 2, nv); U = Under(); top = np.nanmax(U.D[..., 2])
    P = np.zeros((nv, nu, 3), F); P[..., 0] = CX + u; P[..., 1] = yc + v[:, None]; P[..., 2] = top + .035 + .012 * noise2(r, nv, nu, 30, 40) + .05 * np.clip(np.abs(u) - .9, 0, 1); P[..., 1] += .004 * noise2(r, nv, nu, 200, 60)
    lu = np.full((nv, nu - 1), L / (nu - 1)) * (1 + .006 * noise2(r, nv, nu, 30, 14)[:, 1:]); lv = np.full((nv - 1, nu), W / (nv - 1)) * (1 + .006 * noise2(r, nv, nu, 14, 30)[1:]); c = Cloth(P, lu, lv, [(2, 5e-7), (4, 1.5e-6), (8, 1.2e-5)], 3e-6)
    def hit(t, h, Q): U.push(c.P, Q[0], .0030, .10 if t < 1.2 else .5); boxes(c.P, .03)
    run([c], 3.2, dict(force=nop, weld=nop, hit=hit), name="throw", late=(2.0, 7)); np.savez(out + "bed_throw.npz", P=c.P, uv=grid_uv(nv, nu, L, W)); print("THROW", c.P.shape, c.P.reshape(-1, 3).min(0).round(3), c.P.reshape(-1, 3).max(0).round(3))
def sheet():
    """the top sheet, turned back over the head of the duvet: it comes up from under, round the edge, and lies a forearm deep"""
    L, W = 2.19, .480; r = np.random.default_rng(12); st = .0066; nu, nv = int(L / st) + 1, int(W / st) + 1; U = Under(); yh = U.D[..., 1].min(); u = np.linspace(-L / 2, L / 2, nu); s = np.linspace(0, W, nv)      # s runs from under the duvet, over, and down the bed
    P = np.zeros((nv, nu, 3), F); P[..., 0] = CX + u; y = np.where(s < .085, yh - .012 - .020 * np.sin(np.pi * s / .085), yh - .012 + (s - .085)); z = np.where(s < .085, MAT[4] + .004 + .075 * (s / .085), MAT[4] + .079); P[..., 1] = y[:, None]; P[..., 2] = z[:, None] + .006 * noise2(r, nv, nu, 16, 34) * np.clip((s - .05) / .1, 0, 1)[:, None] - np.clip(np.abs(u) - .88, 0, 1)[None] * .10
    lu = np.full((nv, nu - 1), L / (nu - 1)) * (1 + np.clip(.007 + .010 * noise2(r, nv, nu, 60, 10), 0, .03)[:, 1:]); lv = np.full((nv - 1, nu), W / (nv - 1)) * (1 + .006 * noise2(r, nv, nu, 10, 40)[1:]); hem = int((W - .075) / st); lu[hem - 1:hem + 1] *= .985; lu[-2:] *= .985
    w = np.ones((nv, nu), F); w[:3, np.abs(u) < .86] = 0; c = Cloth(P, lu, lv, [(2, 1.2e-6), (4, 1e-5)], 5e-6, w)
    def hit(t, h, Q): U.push(c.P, Q[0], .0022, .06 if t < 1.0 else .35); m = boxes(c.P, .0025, (.055, .012)); stay(c.P, Q[0], m, .3)
    def force(t, h):
        if t < .9: side = np.clip((np.abs(c.P[..., 0] - CX) - .9) / .1, 0, 1); c.V[..., 0] += 6 * h * side * np.sign(c.P[..., 0] - CX); c.V[-12:, :, 1] += 5 * h
    run([c], 2.8, dict(force=force, weld=nop, hit=hit), name="sheet", late=(1.8, 8)); np.savez(out + "bed_sheet.npz", P=c.P, uv=grid_uv(nv, nu, L, W)); print("SHEET", c.P.shape, c.P.reshape(-1, 3).min(0).round(3), c.P.reshape(-1, 3).max(0).round(3))

# ═════ pillows: two faces sewn round the edge, stuffed, stood up and let lean ═════
XG, ZG, YG = np.arange(1.2, 3.5, .008), np.arange(.40, 1.30, .008), np.arange(-5.80, -3.4, .008)
def look(f, A, B, a, b): i = np.clip((a - A[0]) / .008, 0, len(A) - 1.01); j = np.clip((b - B[0]) / .008, 0, len(B) - 1.01); p, q = i.astype(int), j.astype(int); u, v = i - p, j - q; return (f[p, q] * (1 - v) + f[p, q + 1] * v) * (1 - u) + (f[p + 1, q] * (1 - v) + f[p + 1, q + 1] * v) * u
def lay_on(f, A, B, a, b, c):                                                   # drop points into the map, keep the furthest out
    i, j = ((a - A[0]) / .008 + .5).astype(int), ((b - B[0]) / .008 + .5).astype(int); m = (i >= 0) & (i < len(A)) & (j >= 0) & (j < len(B)); g = f.copy(); np.maximum.at(g, (i[m], j[m]), c[m]); q = np.pad(g, 1, mode="edge"); q = np.max([q[1 + x:len(A) + 1 + x, 1 + y:len(B) + 1 + y] for x in (-1, 0, 1) for y in (-1, 0, 1)], 0); q = np.pad(q, 1, mode="edge"); return np.min([q[1 + x:len(A) + 1 + x, 1 + y:len(B) + 1 + y] for x in (-1, 0, 1) for y in (-1, 0, 1)], 0)
def behind(rows):
    X, Z = np.meshgrid(XG, ZG, indexing="ij"); f = np.where((X > HEADB[0]) & (X < HEADB[1]) & (Z < HEADB[3]), HEADB[2], WALL).astype(F)
    for n in rows: d = np.load(out + f"bed_{n}.npz"); p = np.concatenate([d[k].reshape(-1, 3) for k in ("A", "B")]); f = lay_on(f, XG, ZG, p[:, 0], p[:, 2], p[:, 1])
    return f
def below(rows):
    X, Y = np.meshgrid(XG, YG, indexing="ij"); f = np.where((X > MAT[0]) & (X < MAT[1]) & (Y < MAT[3]), MAT[4], .28).astype(F)
    for n in rows:
        if os.path.exists(out + f"bed_{n}.npz"): p = np.load(out + f"bed_{n}.npz")["P"].reshape(-1, 3); f = lay_on(f, XG, YG, p[:, 0], p[:, 1], p[:, 2])
    return f
def pillow(name, w, h, fill, tilt, cx, back, under, y0, flange=0., seed=1, bend=((2, 9e-7), (4, 7e-6), (16, 4e-4)), kg=1.1, stitch=.965, side=None, slack=.007, T=4.0, sink=.010, st=.0044, p0=170., give=.024, drop=.042, soft=95., thick=.10):
    r = np.random.default_rng(seed); bu, bv = int(round(w / st)), int(round(h / st)); fl = int(round(flange / st)); nu, nv = bu + 2 * fl + 1, bv + 2 * fl + 1; du, dv = w / bu, h / bv; q = np.radians(tilt); ax = np.array([0, -np.sin(q), np.cos(q)], F); nm = np.array([0, np.cos(q), np.sin(q)], F)      # up the pillow, and out of its face
    fb, fu = behind(back), below(under); u = (np.arange(nu) - (nu - 1) / 2) * du; v = np.arange(nv) * dv; zb = look(fu, XG, YG, np.array([cx]), np.array([y0]))[0]; A = cx * np.array([1, 0, 0], F) + np.array([0, y0, zb + .004], F) + u[None, :, None] * np.array([1, 0, 0], F) + v[:, None, None] * ax; A = A.astype(F)
    I, J = slice(fl, fl + bv + 1), slice(fl, fl + bu + 1); B = A[I, J].copy(); dome = np.outer(np.sin(np.pi * np.arange(bv + 1) / bv), np.sin(np.pi * np.arange(bu + 1) / bu)) ** .6; A[I, J] += (dome * .022)[..., None] * nm; B -= (dome * .022)[..., None] * nm; A += (.0016 * noise2(r, nv, nu, 9, 9))[..., None] * nm
    G0 = (cx * np.array([1, 0, 0], F) + np.array([0, y0, zb - drop], F) + (u * .945)[None, :, None] * np.array([1, 0, 0], F) + (v + (v.mean() - v) * .05)[:, None, None] * ax).astype(F); Gf = G0.copy(); G0 = G0[I, J]; band = np.ones((nv, nu), bool); band[I, J] = False      # where the seam sits once it is stuffed: the stuffing holds a pillow to its shape, give or take a couple of centimetres
    nz = lambda a, b, su, sv: 1 + slack * noise2(r, a, b, sv, su)
    def mk(P, body):
        n1, n2 = P.shape[:2]; lu, lv = du * nz(n1, n2, 14, 26)[:, 1:], dv * nz(n1, n2, 26, 14)[1:]; f = 0 if body else fl
        for k in (f, n1 - 1 - f): lu[k, f:n2 - 1 - f] = du * (stitch + .012 * noise2(r, 1, n2 - 1 - 2 * f, 1, 11)[0])                                                     # the thread pulls the seam in: that is where the puckers start
        for k in (f, n2 - 1 - f): lv[f:n1 - 1 - f, k] = dv * (stitch + .012 * noise2(r, 1, n1 - 1 - 2 * f, 1, 11)[0])
        if fl and not body: lu[:fl] = np.minimum(lu[:fl], du * (stitch + .004)); lu[-fl:] = np.minimum(lu[-fl:], du * (stitch + .004)); lv[:, :fl] = np.minimum(lv[:, :fl], dv * (stitch + .004)); lv[:, -fl:] = np.minimum(lv[:, -fl:], dv * (stitch + .004))
        return Cloth(P, lu, lv, list(bend), 5e-6)
    a, b = mk(A, False), mk(B, True); m_ = kg / (2 * w * h); ed = np.zeros((bv + 1, bu + 1), bool); ed[[0, -1]] = True; ed[:, [0, -1]] = True; gp = r.uniform(0, 6.28, (5, 2)); st_ = dict(p=0.)
    def weld(): q = a.P[I, J]; m = (q[ed] + b.P[ed]) * .5; q[ed] = m; a.P[I, J] = q; b.P[ed] = m
    def force(t, dt):
        Na, Nb = a.normals()[I, J], b.normals(); sa = np.sign((Na.reshape(-1, 3).mean(0) * nm).sum()); Na = Na * sa; Nb = -Nb * sa; Vn = abs(float((a.P[I, J] * Na).sum() + (b.P * Nb).sum())) / 3; c0 = (a.P[I, J].mean((0, 1)) + b.P.mean((0, 1))) / 2; Vn = abs(float(((a.P[I, J] - c0) * Na).sum() + ((b.P - c0) * Nb).sum())) / 3
        st_["V"] = Vn; tgt = fill * (.35 + .65 * min(1, t / .7)); ease = soft * (1 - .55 * min(1, max(0, (t - 1.7) / .6))); p = np.clip(p0 + 5000 * (tgt / max(Vn, 1e-5) - 1), soft, 900) if t < 1.7 else ease * float(np.clip(1 - 7 * (Vn / fill - 1.04), .25, 1)); st_["p"] = p; zc = c0[2]; rho = 15 * 9.81
        for c, N, sl_ in ((a, Na, (I, J)), (b, Nb, (slice(None), slice(None)))): pr = (p + rho * (zc - c.P[sl_][..., 2])) / (m_ * du * dv); c.V[sl_] += N * (pr * dt)[..., None]
        if t < 1.3:                                                              # two pats to plump it
            s_ = F(26 * dt * np.sin(np.pi * min(1, t / 1.3)) * np.sin(2 * np.pi * t * 2.1)); g_ = sum(np.sin(k_[0] + a.P[..., 0] * 13 * (n + 1) + k_[1] * a.P[..., 2] * 3) for n, k_ in enumerate(gp[:3])); a.V += (s_ * g_)[..., None] * nm
    def hit(t, dt, Q):
        for c, q_ in ((a, Q[0]), (b, Q[1])):
            P = c.P; z = look(fu, XG, YG, P[..., 0], P[..., 1]) - sink + .002; m = P[..., 2] < z; P[..., 2] = np.where(m, z, P[..., 2]); mu = .75; P[..., 0] = np.where(m, q_[..., 0] + (P[..., 0] - q_[..., 0]) * (1 - mu), P[..., 0]); P[..., 1] = np.where(m, q_[..., 1] + (P[..., 1] - q_[..., 1]) * (1 - mu), P[..., 1])
            y = look(fb, XG, ZG, P[..., 0], P[..., 2]) + .002; m = P[..., 1] < y; P[..., 1] = np.where(m, np.minimum(y, P[..., 1] + .004), P[..., 1]); P[..., 2] = np.where(m, q_[..., 2] + (P[..., 2] - q_[..., 2]) * .55, P[..., 2]); P[..., 0] = np.where(m, q_[..., 0] + (P[..., 0] - q_[..., 0]) * .55, P[..., 0])
            g_ = P[I, J] if c is a else P; e_ = g_[ed] - G0[ed]; l = np.sqrt((e_ * e_).sum(-1)) + 1e-9; g_[ed] -= e_ * (np.maximum(0, l - give) / l * .25)[:, None]
            if fl and c is a: e_ = P[band] - Gf[band]; l = np.sqrt((e_ * e_).sum(-1)) + 1e-9; P[band] -= e_ * (np.maximum(0, l - .013) / l * .25)[:, None]      # starched: the border stands flat
            if side is not None: s_, at = side; m = (P[..., 0] - at) * s_ < .0015; P[..., 0] = np.where(m, at + s_ * .0015, P[..., 0])
    hit0 = hit
    def hit(t, dt, Q):                                                           # there is stuffing everywhere between the faces
        hit0(t, dt, Q); qa = a.P[I, J]; d = ((qa - b.P) * nm).sum(-1); k = np.maximum(0, dome * thick * min(1, t / .6) - d)[..., None] * .25 * nm; a.P[I, J] = qa + k.astype(F); b.P -= k.astype(F)
    run([a, b], T, dict(force=force, weld=weld, hit=hit), name=name, air=2.2, late=(T - 1.0, 9), iters=2)
    print(name, "stretched", [round(float(np.linalg.norm(np.diff(c.P, axis=k), axis=-1).sum() / L.sum() - 1) * 100, 2) for c in (a, b) for k, L in ((1, c.lu), (0, c.lv))], "per cent"); pts = np.concatenate([a.P.reshape(-1, 3), b.P.reshape(-1, 3)])
    np.savez(out + f"bed_{name}.npz", A=a.P, B=b.P, fl=fl, uvA=grid_uv(nv, nu, (nu - 1) * du, (nv - 1) * dv), uvB=grid_uv(bv + 1, bu + 1, w, h) + F(flange)); print("PILLOW", name, a.P.shape, pts.min(0).round(3), pts.max(0).round(3), "filled", round(st_["V"] * 1000, 1), "litres at", round(float(st_["p"])), "Pa", flush=True)
def crumple():
    """the light creasing of percale that has been folded, ironed and handled: a metre of it, sparse, every crease its own length, bend and depth"""
    from PIL import Image
    n = 2048; px = 1 / n; r = np.random.default_rng(31); Z = np.zeros((n, n), np.float64); small = lambda a: np.asarray(Image.fromarray(noise2(r, 256, 256, a, a)).resize((n, n), Image.BICUBIC), np.float64)
    lean = small(90) * .9 + .5; where = small(60)
    for k in range(1500):
        big = r.random() < .22; L = r.uniform(.07, .24) if big else r.uniform(.015, .075); w = r.uniform(.0035, .0080) if big else r.uniform(.0014, .0036); x, y = r.random(2); c = where[int(y * n), int(x * n)]
        if c < r.uniform(-1.6, 1.2): continue
        a = lean[int(y * n), int(x * n)] + r.normal(0, .45) + (np.pi / 2 if r.random() < .3 else 0); bend = r.normal(0, 1.1) / L * .35; h = w * r.uniform(.035, .13) * (1 if r.random() < .6 else -.8); R_ = int((L / 2 + 4 * w) / px) + 2; i0, j0 = int(y * n), int(x * n)
        I = np.arange(max(0, i0 - R_), min(n, i0 + R_)); J = np.arange(max(0, j0 - R_), min(n, j0 + R_)); X, Y = np.meshgrid(J * px - x, I * px - y); u = X * np.cos(a) + Y * np.sin(a); v = -X * np.sin(a) + Y * np.cos(a) - bend * u * u / 2 - .0016 * np.sin(u * r.uniform(40, 130) + r.uniform(0, 6))
        e = np.clip(1 - (2 * u / L) ** 2, 0, 1) ** 1.5; q = v / (w * np.where(v > 0, r.uniform(.7, 1.0), r.uniform(1.0, 1.7))); Z[I[0]:I[-1] + 1, J[0]:J[-1] + 1] += h * e * np.exp(-np.abs(q) ** 1.5)
    Z += .00022 * small(14) + .00010 * small(5); Z -= Z.mean(); Z = np.clip(Z, -.003, .003); print("CRUMPLE mm", (Z * 1000).std().round(3), "slope", np.abs(np.gradient(Z, px, axis=0)).mean().round(3)); Image.fromarray(((Z + .003) / .006 * 65535).astype(np.uint16)).save(out + "cotton_crumple.png")
def softened(name, seed):
    """no two creases the same: each is eased by a hand, some nearly away"""
    d = dict(np.load(out + f"bed_{name}.npz")); r = np.random.default_rng(seed)
    for k in ("A", "B"):
        P = d[k]; q = np.pad(P, ((12, 12), (12, 12), (0, 0)), mode="reflect", reflect_type="odd"); b = np.stack([smooth(q[..., i], 4.0)[12:-12, 12:-12] for i in range(3)], -1); m = np.clip(.52 + .42 * noise2(r, *P.shape[:2], 17, 17), .12, .95); f_ = int(d["fl"]) if k == "A" else 0; e = np.ones(P.shape[:2], F); I = np.minimum(np.abs(np.arange(P.shape[0]) - f_), np.abs(np.arange(P.shape[0]) - (P.shape[0] - 1 - f_)))[:, None]; J = np.minimum(np.abs(np.arange(P.shape[1]) - f_), np.abs(np.arange(P.shape[1]) - (P.shape[1] - 1 - f_)))[None]; m = m * np.clip(np.minimum(I, J) / 7, 0, 1); d[k] = (P * (1 - m[..., None]) + b * m[..., None]).astype(F)      # the seam itself keeps every pucker
    np.savez(out + f"bed_{name}.npz", **d)
BED = ("duvet", "sheet")
JOB = dict(crumple=crumple, duvet=duvet, sheet=sheet, throw=throw,
    euro0=lambda: pillow("euro0", .80, .50, .0405, 9, CX - .4285, (), BED, -5.515, .045, 1, side=(-1, CX), kg=.9, stitch=.978), euro1=lambda: pillow("euro1", .80, .50, .0405, 9, CX + .4285, (), BED, -5.515, .045, 4, side=(1, CX), kg=.9, stitch=.978),
    std0=lambda: pillow("std0", .72, .47, .0318, 20, CX - .352, ("euro0", "euro1"), BED, -5.290, 0, 2, side=(-1, CX), kg=.8), std1=lambda: pillow("std1", .72, .47, .0318, 20, CX + .352, ("euro0", "euro1"), BED, -5.290, 0, 7, side=(1, CX), kg=.8),
    lumbar=lambda: pillow("lumbar", .50, .30, .0093, 26, CX, ("euro0", "euro1", "std0", "std1"), BED, -5.075, 0, 3, ((2, 5e-7), (4, 2e-6), (7, 2e-5)), kg=.45, stitch=.985, sink=.006, thick=.07, soft=80.))
if __name__ == "__main__":
    for n in sys.argv[1:]:
        JOB[n]()
        if n in ("euro0", "euro1", "std0", "std1"): softened(n, len(n) * 7 + ord(n[0]) + int(n[-1]))
