"""Texture de coups de pinceau (gouache) raccordable : R=larges touches, G=poils fins, B=taches d'eau."""
from lib import *
from PIL import Image
N = 512; r = np.random.RandomState(4)

def dabs(count, L, W, jitter, seed, lo=0.0, hi=1.0, ang0=0.0):
    r = np.random.RandomState(seed); img = np.full((N, N), 0.5)
    for k in range(count):
        l = L * r.uniform(0.6, 1.3); w = W * r.uniform(0.6, 1.3); cx, cy = r.uniform(0, N, 2); a = ang0 + r.normal() * jitter
        s = int(l + w) + 2; y, x = np.mgrid[-s:s, -s:s]; u = x * math.cos(a) + y * math.sin(a); v = -x * math.sin(a) + y * math.cos(a) + 0.12 * w * np.sin(u / l * 2 + k)
        br = np.interp(v / w * 8 + 20, np.arange(40), r.uniform(0.35, 1, 40))
        d = np.sqrt((np.abs(u) / l) ** 2.6 + (np.abs(v) / w) ** 2.6)
        m = np.clip((1 - d) * 5, 0, 1) * br * np.clip(1.15 - 0.6 * (u / l + 1) / 2, 0, 1)
        col = r.uniform(lo, hi); iy = (np.arange(-s, s) + int(cy)) % N; ix = (np.arange(-s, s) + int(cx)) % N
        g = np.ix_(iy, ix); img[g] = img[g] * (1 - m * 0.8) + col * m * 0.8
    return img

def tile_noise(freq, oct, seed):
    out = np.zeros((N, N)); amp = 1; tot = 0
    for o in range(oct):
        f = freq * 2 ** o; g = np.random.RandomState(seed + o).uniform(0, 1, (f, f))
        c = np.arange(N) / N * f; i = c.astype(int); t = c - i; t = t * t * (3 - 2 * t); j = (i + 1) % f
        a = g[np.ix_(i, i)]; b = g[np.ix_(i, j)]; d = g[np.ix_(j, i)]; e = g[np.ix_(j, j)]
        out += amp * ((a * (1 - t) + b * t) * (1 - t[:, None]) + (d * (1 - t) + e * t) * t[:, None]); tot += amp; amp *= 0.55
    return out / tot

R = dabs(900, 46, 13, 0.55, 1); G = dabs(5200, 17, 3.2, 0.35, 2); B = tile_noise(4, 6, 3)
norm = lambda a: np.clip((a - a.mean()) / (a.std() * 4.6) + 0.5, 0, 1)
Image.fromarray((np.stack([norm(R), norm(G), norm(B)], -1) * 255).astype(np.uint8)).save(OUT + '/brush.webp', quality=88, method=6)
print('brush ok', os.path.getsize(OUT + '/brush.webp') // 1024)
