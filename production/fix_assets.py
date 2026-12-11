from pathlib import Path
from PIL import Image, ImageFilter
import numpy as np, os, winreg

assets_dir = str(Path(__file__).resolve().parent / 'assets')

# Fix 1: HikLink icon with tighter squircle crop so zero grey corner fringe remains
im2 = Image.open(Path(__file__).resolve().parent / 'inputs' / 'media_1795613463355_96cbe904.jpg').convert('RGBA')
# Original icon white/red area is approx x=17..239 (w=222), y=10..230 (h=220). Inset 3px on each side -> (20, 13, 236, 227)
crop2 = im2.crop((20, 13, 236, 227))
icon_512 = crop2.resize((512, 512), Image.Resampling.LANCZOS)
icon_512 = icon_512.filter(ImageFilter.UnsharpMask(radius=1.1, percent=85, threshold=3))

S = 2048
yy, xx = np.mgrid[0:S, 0:S]
nx = np.abs((xx - (S - 1) / 2.0) / (S / 2.0))
ny = np.abs((yy - (S - 1) / 2.0) / (S / 2.0))
# exponent 3.9 and radius 0.985 trims the corner bevel cleanly
dist = (nx ** 3.9 + ny ** 3.9) ** (1.0 / 3.9)
alpha_hi = np.clip((0.985 - dist) * 320.0 + 0.5, 0.0, 1.0)
mask = Image.fromarray((alpha_hi * 255).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.LANCZOS)
icon_512.putalpha(mask)
icon_512.save(os.path.join(assets_dir, 'hiklink_icon.png'))

# Fix 2: Clean 图3 row (remove top/bottom 6px hairline) and clean briefcase avatar (crop x=44..176, y=10..162)
im3 = Image.open(Path(__file__).resolve().parent / 'inputs' / 'media_1795613466150_961f3526.jpg').convert('RGBA')
im3_clean = im3.crop((0, 7, im3.width, im3.height - 7))
im3_clean.save(os.path.join(assets_dir, 'assistant_row.png'))

avatar = im3_clean.crop((44, 6, 174, 152))
# Make pure white pixels transparent so avatar sits seamlessly anywhere
av_arr = np.array(avatar)
# Soft white-to-alpha near >=248
rgb = av_arr[:, :, :3].astype(np.float32)
min_c = rgb.min(axis=2)
# Only make near-pure-white outer/background transparent? Actually briefcase interior is light blue-grey (~225-242), background is ~253-255
# Better: keep white interior of card or flood-fill background from corners!
from collections import deque
H, W = av_arr.shape[:2]
bg_mask = np.zeros((H, W), dtype=bool)
q = deque([(0, 0), (0, W-1), (H-1, 0), (H-1, W-1)])
while q:
    y, x = q.popleft()
    if bg_mask[y, x]: continue
    r, g, b = av_arr[y, x, :3]
    if r > 240 and g > 240 and b > 240:
        bg_mask[y, x] = True
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            ny_, nx_ = y+dy, x+dx
            if 0 <= ny_ < H and 0 <= nx_ < W and not bg_mask[ny_, nx_]:
                q.append((ny_, nx_))
av_arr[bg_mask, 3] = 0
Image.fromarray(av_arr).save(os.path.join(assets_dir, 'assistant_avatar.png'))

# Check installed Chinese fonts
key = winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows NT\CurrentVersion\Fonts")
fonts = []
i = 0
while True:
    try:
        name, val, _ = winreg.EnumValue(key, i)
        if any(k in name.lower() for k in ['yahei', 'pingfang', 'noto', 'source', 'simhei', 'segoe', 'sf ', 'inter', 'harmony', 'alibaba', 'oppo', 'miui', 'deng']):
            fonts.append(name)
        i += 1
    except OSError:
        break
print("Relevant fonts:", fonts)
