# The bed wall's veneer, OCBE-790 (owner, 15 Dec: "not a lot of grains showing… big patterns that kind of continue"; same red, same satin).
# It is not drawn. The sheet in the owner's photograph is six mirrored leaves of one log, so each leaf is a picture of the same wood: laid over
# one another and the middle value kept, the drips, the writing and the shadow fall away and one clean leaf is left. That leaf is opened like a
# book across the wall, and over the top, as the real sheets will be.
#   tools/.venv/bin/python tools/walk/hyper/wood_bed.py   → tex/hyper/bedv_{col,band,rel}.jpg (1.696 × 3.10 m); needs assets/refs/veneer-bedwall-OCBE-790-owner.jpg
import numpy as np, os, warnings
from PIL import Image; from itertools import product
warnings.filterwarnings("ignore"); root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); out_ = os.path.join(root, "tools/walk/tex/hyper/")
i = Image.open(os.path.join(root, "assets/refs/veneer-bedwall-OCBE-790-owner.jpg")).convert("RGB"); src = [(62, 0), (1312, 0), (1245, 1985), (152, 1985)]; WR, HR = 2440, 4134; M = []; m_ = []
for (X, Y), (x, y) in zip([(0, 0), (WR, 0), (WR, HR), (0, HR)], src): M += [[X, Y, 1, 0, 0, 0, -x * X, -x * Y], [0, 0, 0, X, Y, 1, -y * X, -y * Y]]; m_ += [x, y]
A = np.asarray(i.transform((WR, HR), Image.PERSPECTIVE, np.linalg.solve(np.array(M, float), np.array(m_, float)), Image.BICUBIC), np.float32)[::2, ::2]; H, W = A.shape[:2]; L = np.log(A @ np.array([.35, .5, .15], np.float32) + 6)      # the sheet straightened, 1 px = 1 mm
def blur(a,s):
    r=int(s*3)|1; k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); p=np.pad(a,r,mode="reflect"); n=p.shape
    f=lambda x,ax: np.apply_along_axis(lambda v:np.convolve(v,k,"valid"),ax,x); return f(f(p,0),1)
zones={"top":(8,505),"mid":(665,1420),"low":(1655,2035)}
def samp(a,y,x):
    y=np.clip(y,0,a.shape[0]-1.001); x=np.clip(x,0,a.shape[1]-1.001); i=y.astype(int); j=x.astype(int); u=y-i; v=x-j; return (a[i,j]*(1-v)+a[i,j+1]*v)*(1-u)+(a[i+1,j]*(1-v)+a[i+1,j+1]*v)*u
KEEP = out_ + "bedv_leaf.npz"
if os.path.exists(KEEP): out = dict(np.load(KEEP))
else:
    zones={"top":(8,505),"mid":(665,1420),"low":(1655,2035)}; hp=L-blur(L,14)

    from itertools import product
    ax={"top":[177.5,384,590.5,812.5,1031],"mid":[176,389.5,597.5,811,1029.5],"low":[182,399.5,595,811,1026]}; LW=212; out={}
    def up(g,sh): return np.asarray(Image.fromarray(g.astype(np.float32)).resize((sh[1],sh[0]),Image.BICUBIC),np.float32)
    for z,(a,b) in zones.items():
        f=ax[z]; f=[f[0]-(f[1]-f[0])]+f+[f[-1]+(f[-1]-f[-2])]; q=hp.copy(); q=np.clip(q/q[a:b].std(),-3,3); Y,X=np.meshgrid(np.arange(a,b,.5,dtype=np.float32),(np.arange(LW*2,dtype=np.float32)+.5)/(LW*2),indexing="ij"); sh=Y.shape
        xs=[(f[k]+(f[k+1]-f[k])*X) if k%2==0 else (f[k+1]-(f[k+1]-f[k])*X) for k in range(6)]; D=[np.zeros((2,)+sh,np.float32) for _ in range(6)]
        ok=[((x>6)&(x<W-6)) for x in xs]; get=lambda k:np.where(ok[k],samp(q,Y+D[k][0],xs[k]+D[k][1]*(1 if k%2==0 else -1)),np.nan)
        order=[3,2,4,1,5,0]; ref=get(3); st=32; gy,gx=sh[0]//st,sh[1]//st
        for it in range(4):
            rb=blur(np.nan_to_num(ref),2.0); cc=[]
            for k in range(6):
                if it==0 and k==3: continue
                best=np.full((gy,gx),-9.,np.float32); dy=np.zeros((gy,gx),np.float32); dx=dy.copy(); R=8 if it<2 else 3
                for oy,ox in product(range(-R,R+1),range(-R,R+1)):
                    m=samp(q,Y+D[k][0]+oy*.5*(2 if it<2 else 1),xs[k]+(D[k][1]+ox*.5*(2 if it<2 else 1))*(1 if k%2==0 else -1))
                    e=(m*rb)[:gy*st,:gx*st].reshape(gy,st,gx,st).mean((1,3)); e=np.asarray(Image.fromarray(e).resize((max(1,gx//2),max(1,gy//2)),Image.BOX).resize((gx,gy),Image.BICUBIC)); h=e>best; best=np.where(h,e,best); dy=np.where(h,oy,dy); dx=np.where(h,ox,dx)
                s_=.5*(2 if it<2 else 1); sm=lambda g: np.asarray(Image.fromarray(np.median(np.stack([np.roll(np.roll(g,i,0),j,1) for i in(-1,0,1) for j in(-1,0,1)]),0).astype(np.float32)))
                D[k][0]+=up(sm(dy)*s_,sh); D[k][1]+=up(sm(dx)*s_,sh); g=get(k); m=~np.isnan(g); cc.append(round(float(np.corrcoef(blur(np.nan_to_num(g),1.5)[m],rb[m])[0,1]),2))
            ref=np.nanmedian(np.stack([get(k) for k in range(6)]),0)
        print(z,sh,"each strip against the clean one",cc); out[z]=ref.astype(np.float32)
        lum=[np.where(ok[k],samp(L-blur(L,90),Y+D[k][0],xs[k]+D[k][1]*(1 if k%2==0 else -1)),np.nan) for k in range(6)]; out[z+"_w"]=np.nanmedian(np.stack(lum),0).astype(np.float32)
    np.savez_compressed(KEEP, **out)
# the three clean stretches joined into one leaf, 2 px a millimetre, in the photograph's own tones (log light, nothing evened out or sharpened).
# Two stretches are bare wood and one is polished: polish deepens the figure, 1.7 times as measured, so the bare ones are brought up to it.
# The last of the drips are lines that run straight down, so they give themselves away.
def soft(a, t): return np.tanh(a / t) * t
Z = {}
for z in zones:
    w = np.nan_to_num(out[z + "_w"]); w = w - blur(w, 70); w = blur(w, 1.0) * (1.0 if z == "mid" else 1.7)
    if z == "low":
        g = blur(np.nan_to_num(out[z]), 1.0); g /= g.std(); col_ = np.stack([np.convolve(g[:, j], np.ones(90) / 90, "same") for j in range(g.shape[1])], 1); drip = blur((col_ < -.55).astype(np.float32), 2.0) > .08; keep = ~drip
        w = np.stack([np.interp(np.arange(w.shape[1]), np.where(keep[r])[0], w[r][keep[r]]) if keep[r].sum() > 9 else w[r] for r in range(w.shape[0])])
    w = w - np.median(w, 0)[None] * .8; s_ = np.median(np.abs(w)) * 1.48; print(z, "strength", round(float(s_), 4)); Z[z] = soft(w, 3.2 * s_) * (.030 / s_) ** .6
def join(a, b, n=160): t = np.linspace(0, 1, n)[:, None]; t = t * t * (3 - 2 * t); return np.vstack([a[:-n], (a[-n:] * (1 - t) + b[:n] * t) / np.sqrt(t * t + (1 - t) ** 2), b[n:]])
leaf = join(join(Z["top"], Z["mid"]), Z["low"]); hL, wL = leaf.shape; ripple = blur(leaf, 2.5) - blur(leaf, 16); ripple /= ripple.std(); fine = leaf - blur(leaf, 4); fine /= fine.std()
# the wall: eight leaves opened like a book, and the same again upside down above; each slice lies a hair off the one before it
TW, TH = 4096, 8192; LEAF, LEN = .212, hL / 2000; x = (np.arange(TW) + .5) / TW * 8; z = (np.arange(TH) + .5) / TH * 2; k = x.astype(int); u = np.where(k % 2 == 0, x - k, 1 - (x - k)); rg = np.random.default_rng(790)
wob = rg.normal(0, .0016, 8); v = np.where(z < 1, z, 2 - z); Y = np.clip((v[:, None] + wob[k][None] * np.sin(np.pi * v)[:, None]) * (hL - 1), 0, hL - 1.01).astype(np.float32); X = np.clip(u * (wL - 1), 0, wL - 1.01).astype(np.float32)[None].repeat(TH, 0)
F, B, R = [samp(a, Y, X).astype(np.float32) for a in (fine, leaf, ripple)]
def field(sx, sy, w=TW // 8, h=TH // 8): f = np.fft.rfft2(rg.standard_normal((h, w))); q = (np.fft.rfftfreq(w)[None] * w / 1.696 * sx) ** 2 + (np.fft.fftfreq(h)[:, None] * h / (2 * LEN) * sy) ** 2; g = np.fft.irfft2(f * np.exp(-1.2 * q), s=(h, w)); g /= g.std(); return np.asarray(Image.fromarray(g.astype(np.float32)).resize((TW, TH), Image.BICUBIC))
S_ = np.asarray(Image.open(os.path.join(root, "tools/walk/tex/ph/sapele_veneer_02_diff_2k.jpg")).convert("L").rotate(90), np.float32); S_ = S_ - blur(S_, 10); S_ /= S_.std(); gi = samp(S_, ((z * LEN * 2048) % 2046)[:, None].repeat(TW, 1), ((x * LEAF * 2048) % 2046)[None].repeat(TH, 0)).astype(np.float32)      # below what the photograph can see: the scan's own pores, faint
# the big soft movement: each leaf a little lighter down one side, as the polished patch shows, and slow drifts up the wall that cross the joints
sweep = np.cos(np.pi * u)[None].repeat(TH, 0)
big = samp(blur(leaf, 9), Y, X); lum = 1.35 * B + 1.9 * big + .013 * R + .014 * gi + .038 * sweep.astype(np.float32) + .034 * field(.22, .50) + .055 * field(.50, .8)      # the broad shapes lead, the ripple follows, the grain is barely there
base = np.array([66.3, 15.3, 17.7], np.float32); col = base[None, None] * np.exp(lum[..., None] * np.array([1.0, 1.15, .75], np.float32)[None, None]); col *= (1 - .06 * np.exp(-(np.minimum(x - k, 1 - (x - k)) * LEAF / .00030) ** 2))[None, :, None]      # the room's own red; light wood turns warmer, dark wood cooler
Image.fromarray(np.clip(col, 0, 255).astype(np.uint8)).save(out_ + "bedv_col.jpg", quality=96, subsampling=0); print("mean", col.astype(np.float64).reshape(-1, 3).mean(0).round(1), "std", col.astype(np.float64).reshape(-1, 3).std(0).round(1), "leaf", round(LEN, 3), "m")
Image.fromarray(np.clip(127 + 26 * soft(R, 1.8) + 20 * soft(B / B.std(), 2), 0, 255).astype(np.uint8)).resize((TW // 2, TH // 2), Image.LANCZOS).save(out_ + "bedv_band.jpg", quality=94); Image.fromarray(np.clip(133 + 12 * soft(F, 2) + 12 * soft(R, 2) + 8 * gi, 0, 255).astype(np.uint8)).save(out_ + "bedv_rel.jpg", quality=95)
