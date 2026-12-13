"""Particle art for the monochrome edition.

banner : a particle sphere (the target network) breaking apart into a stream of dots
         that flows into a terminal window. Drawn once.
field  : a 3D particle mountain built from this year's contributions, with HUD
         readouts. Redrawn daily by the GitHub Action.
Run:  python scripts/particles.py banner|field   (SAMPLE=1 for fake data)
"""
import os, sys, math, datetime
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', 'mono')
os.makedirs(OUT, exist_ok=True)
def font(size, w=400): return ImageFont.truetype(os.path.join(HERE, 'fonts', f'plexmono-{w}.ttf'), size)

def splat(img, xs, ys, vals, r=1):
    """Additively draw points (sub-pixel safe) into a float image."""
    H, W = img.shape
    xi = np.round(xs).astype(int); yi = np.round(ys).astype(int)
    ok = (xi >= 0) & (xi < W) & (yi >= 0) & (yi < H)
    np.add.at(img, (yi[ok], xi[ok]), vals[ok])
    if r > 1:
        for dx, dy, k in ((1, 0, .35), (0, 1, .35), (-1, 0, .35), (0, -1, .35)):
            x2, y2 = xi + dx, yi + dy
            ok2 = (x2 >= 0) & (x2 < W) & (y2 >= 0) & (y2 < H)
            np.add.at(img, (y2[ok2], x2[ok2]), vals[ok2] * k)

def blur(a, r):
    """Approximate gaussian: three passes of a box blur, in numpy."""
    k = np.ones(2 * r + 1, np.float32) / (2 * r + 1)
    for _ in range(3):
        a = np.apply_along_axis(lambda m: np.convolve(m, k, 'same'), 0, a)
        a = np.apply_along_axis(lambda m: np.convolve(m, k, 'same'), 1, a)
    return a

def tone(acc, glow=.55, gamma=.62):
    """Float accumulation -> 8-bit white-on-black with a soft glow."""
    a = np.clip(acc, 0, None)
    a = a / (np.percentile(a[a > 0], 99.6) if (a > 0).any() else 1)
    base = Image.fromarray((np.clip(a, 0, 1) ** gamma * 255).astype('uint8'))
    g = base.filter(ImageFilter.GaussianBlur(3))
    out = np.clip(np.asarray(base, dtype=np.float32) + np.asarray(g, dtype=np.float32) * glow, 0, 255)
    return Image.fromarray(out.astype('uint8'))

def project(P, yaw, pitch, dist, f, cx, cy):
    cyw, syw = math.cos(yaw), math.sin(yaw)
    x = P[:, 0] * cyw + P[:, 2] * syw; z = -P[:, 0] * syw + P[:, 2] * cyw; y = P[:, 1]
    cp, sp = math.cos(pitch), math.sin(pitch)
    y, z = y * cp - z * sp, y * sp + z * cp
    s = f / (z + dist)
    return cx + x * s, cy - y * s, z

def save_webp(frames, path, ms):
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=ms, loop=0, quality=74, method=4)

# ---------------------------------------------------------------- banner
def banner():
    W, H, N = 1000, 380, 40
    rng = np.random.default_rng(3)
    n = 26000
    # Fibonacci sphere with a little noise: the target network
    i = np.arange(n) + .5
    phi = np.arccos(1 - 2 * i / n); th = math.pi * (1 + 5 ** .5) * i
    S = np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)
    S *= (1 + rng.normal(0, .012, n))[:, None]
    # dots that peel off the right side and stream towards the window
    side = S[:, 0] + rng.normal(0, .25, n)
    peel = side > .55
    t0 = rng.random(n)                    # each particle's phase along the stream
    win = np.array([5.55, .55, 0.0])      # window centre in scene units
    frames = []
    fx = font(11); fx6 = font(12, 600)
    for k in range(N):
        a = k / N
        yaw = .35 + .25 * math.sin(2 * math.pi * a)
        P = S.copy()
        t = (t0 + a) % 1.0
        tt = t[peel]
        start = S[peel]
        # gentle arc from the sphere into the window, spreading then converging
        mid = (start + win) / 2 + np.array([0, .9, 0]) + rng.normal(0, .0, (peel.sum(), 3))
        e = tt[:, None]
        Q = (1 - e) ** 2 * start + 2 * (1 - e) * e * mid + e ** 2 * (win + (rng.normal(0, .08, (peel.sum(), 3)) * (1 - e)))
        P[peel] = Q
        xs, ys, z = project(P, yaw if True else 0, .18, 4.2, 300, 300, 196)
        # undo yaw for streamed points so they head to a fixed screen spot
        xs2, ys2, z2 = project(Q, 0, .18, 4.2, 300, 300, 196)
        xs[peel], ys[peel], z[peel] = xs2, ys2, z2
        bright = np.clip(1.1 - (z + 1.2) * .35, .15, 1.0)
        bright[peel] *= .55 + .45 * (1 - tt)
        acc = np.zeros((H, W), np.float32)
        splat(acc, xs, ys, bright, r=1)
        img = tone(acc, glow=.6).convert('RGB')
        d = ImageDraw.Draw(img)
        # terminal window the stream pours into
        x0, y0, x1, y1 = 640, 70, 900, 250
        d.rectangle((x0, y0, x1, y1), fill=(0, 0, 0), outline=(235, 235, 235), width=2)
        d.rectangle((x0, y0, x1, y0 + 20), outline=(235, 235, 235), width=2)
        d.text((x0 + 8, y0 + 4), 'BREACH.EXE', font=fx, fill=(235, 235, 235))
        for j, bx in enumerate((x1 - 52, x1 - 36, x1 - 20)):
            d.rectangle((bx, y0 + 6, bx + 10, y0 + 14), outline=(235, 235, 235))
        lines = ['> scope signed', '> recon ......... ok', '> foothold ...... ok', '> privesc ....... ok', '> domain admin .. ' + ('_' if k % 10 < 5 else ' ')]
        shown = min(len(lines), 1 + k * len(lines) // (N - 6))
        for j, l in enumerate(lines[:shown]):
            d.text((x0 + 12, y0 + 34 + j * 22), l, font=fx6 if j == 4 else fx, fill=(255, 255, 255) if j == 4 else (200, 200, 200))
        d.text((40, H - 28), 'TARGET.NET  26,000 NODES', font=fx, fill=(150, 150, 150))
        d.text((W - 40, H - 28), 'SANJAIY / RED TEAM', font=fx, fill=(150, 150, 150), anchor='ra')
        frames.append(img)
    save_webp(frames, os.path.join(OUT, 'banner.webp'), 90)

# ---------------------------------------------------------------- field
def field():
    sys.path.insert(0, HERE)
    from stats import fetch, streaks
    s = fetch()
    days = [d for w in s['weeks'] for d in w]
    cur, best = streaks(days)
    nw = len(s['weeks'])
    grid = np.zeros((7, nw), np.float32)
    for wi, w in enumerate(s['weeks']):
        for d in w: grid[d['weekday'], wi] = d['contributionCount']
    # heightmap: smoothed contributions plus a low ridge so quiet years still read as terrain
    from PIL import Image as I
    hm = np.asarray(I.fromarray(np.log1p(grid)).resize((240, 64), I.BILINEAR), dtype=np.float32)
    hm = blur(hm, 9)
    hm = np.clip(hm, 0, None); hm = hm / (hm.max() or 1)
    rng = np.random.default_rng(5)
    yy, xx = np.mgrid[0:64, 0:240].astype(np.float32)
    ridge = .42 * np.exp(-((xx - 140) / 62) ** 2 - ((yy - 30) / 18) ** 2) + .18 * np.exp(-((xx - 60) / 40) ** 2 - ((yy - 34) / 14) ** 2)
    noise = np.asarray(I.fromarray((rng.random((16, 60)) * 255).astype('uint8')).resize((240, 64), I.BICUBIC), dtype=np.float32) / 255
    terrain = np.maximum(hm, ridge) + .1 * noise * (.3 + np.maximum(hm, ridge))
    # sample particles, denser where the terrain is high
    n = 70000
    px = rng.random(n) * 239; pz = rng.random(n) * 63
    h = terrain[pz.astype(int), px.astype(int)]
    keep = rng.random(n) < (.18 + .82 * h)
    px, pz, h = px[keep], pz[keep], h[keep]
    P = np.stack([(px / 239 - .5) * 3.5, h * 1.45 + rng.normal(0, .012, len(h)), (pz / 63 - .5) * 1.3], 1)
    # floor scatter
    m = 9000
    F = np.stack([rng.uniform(-1.95, 1.95, m), rng.normal(-.02, .015, m), rng.uniform(-.8, .8, m)], 1)
    P = np.vstack([P, F]); hv = np.concatenate([h, np.zeros(m)])
    W, H, N = 1000, 560, 48
    fx = font(11); fxb = font(12, 600); big = font(28, 600)
    last = [d['contributionCount'] for d in days[-60:]]
    langs = s['langs'][:6]; ltot = sum(l[1] for l in langs) or 1
    frames = []
    for k in range(N):
        a = k / N
        yaw = .32 * math.sin(2 * math.pi * a)
        xs, ys, z = project(P, yaw, .32, 4.0, 540, 470, 330)
        bright = (.22 + .78 * hv) * np.clip(1.25 - (z + 1) * .3, .2, 1.2)
        acc = np.zeros((H, W), np.float32)
        splat(acc, xs, ys, bright, r=1)
        img = tone(acc, glow=.5).convert('RGB')
        d = ImageDraw.Draw(img)
        g = (150, 150, 150); wht = (240, 240, 240)
        d.line((30, 40, W - 30, 40), fill=(90, 90, 90))
        d.text((30, 18), 'SANJAIY // FIELD ACTIVITY', font=fxb, fill=wht)
        d.text((W / 2, 18), 'PARTICLE RELIEF OF ' + str(datetime.date.today().year) + ' CONTRIBUTIONS', font=fx, fill=g, anchor='ma')
        d.text((W - 30, 18), datetime.date.today().strftime('%Y.%m.%d'), font=fx, fill=g, anchor='ra')
        # left readouts
        rows = [('CONTRIBUTIONS', s['total']), ('LIFETIME', s.get('lifetime', '-')), ('COMMITS', s['commits']), ('PUBLIC REPOS', s['repos']),
                ('CURRENT STREAK', f'{cur} d'), ('BEST STREAK', f'{best} d')]
        for i, (kk, v) in enumerate(rows):
            d.text((30, 62 + i * 34), kk, font=fx, fill=g); d.text((30, 75 + i * 34), str(v), font=fxb, fill=wht)
        # right table: languages
        d.text((W - 230, 62), 'LANGUAGE', font=fx, fill=g); d.text((W - 30, 62), 'SHARE', font=fx, fill=g, anchor='ra')
        d.line((W - 230, 78, W - 30, 78), fill=(90, 90, 90))
        for i, (n_, sz, _) in enumerate(langs):
            d.text((W - 230, 86 + i * 18), n_, font=fx, fill=wht); d.text((W - 30, 86 + i * 18), f'{100 * sz / ltot:5.1f}%', font=fx, fill=wht, anchor='ra')
        d.text((W - 30, 220), f'{s["total"]:,}'.replace(',', ' '), font=big, fill=wht, anchor='ra')
        d.text((W - 30, 252), 'CONTRIBUTIONS / YR', font=fx, fill=g, anchor='ra')
        # bottom: 60-day histogram made of dots
        bx0, by0, bw, bh = 30, H - 22, W - 60, 70
        d.line((bx0, by0 - bh - 8, bx0 + bw, by0 - bh - 8), fill=(70, 70, 70))
        d.text((bx0, by0 - bh - 24), 'LAST 60 DAYS', font=fx, fill=g)
        mx = max(1, max(last))
        cw = bw / len(last)
        for i, v in enumerate(last):
            hgt = int(bh * v / mx)
            for yy_ in range(0, hgt, 4):
                d.rectangle((bx0 + i * cw + cw * .3, by0 - yy_ - 2, bx0 + i * cw + cw * .3 + 2, by0 - yy_), fill=wht)
            if v == 0: d.point((bx0 + i * cw + cw * .3, by0), fill=(90, 90, 90))
        # scan line sweeping the relief
        sx = int(170 + (W - 440) * a)
        d.line((sx, 50, sx, H - 120), fill=(110, 110, 110), width=1)
        frames.append(img)
    save_webp(frames, os.path.join(OUT, 'field.webp'), 110)

if __name__ == '__main__':
    {'banner': banner, 'field': field}[sys.argv[1]]()
