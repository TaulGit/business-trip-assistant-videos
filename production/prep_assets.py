from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import numpy as np, os, subprocess, tempfile

assets_dir = str(Path(__file__).resolve().parent / 'assets')
os.makedirs(assets_dir, exist_ok=True)

# 1. Inspect right edge of im2 and extract crisp squircle icon
im2 = Image.open(Path(__file__).resolve().parent / 'inputs' / 'media_1795613463355_96cbe904.jpg').convert('RGBA')
arr2 = np.array(im2)
h2, w2 = arr2.shape[:2]
mid_y = h2 // 2
right_x = w2 - 1
for x in range(w2 - 1, w2 - 35, -1):
    r, g, b = arr2[mid_y, x, :3]
    if r > 220 and g > 220 and b > 220:
        right_x = x
        break
print('im2 right white edge:', right_x)
# From earlier: left=16..18, top=9..10, bottom=230..231
# Crop conservatively inside by 2px so zero grey halo remains, then apply smooth supersampled iOS squircle mask
crop2 = im2.crop((17, 10, right_x - 1, 230))
cw, ch = crop2.size
print('crop2 size:', cw, ch)
# Resize to 512x512 cleanly
icon_512 = crop2.resize((512, 512), Image.Resampling.LANCZOS)
# Gentle sharpen for crispness after upscale
icon_512 = icon_512.filter(ImageFilter.UnsharpMask(radius=1.2, percent=90, threshold=3))

# Create 4x supersampled iOS squircle mask (512*4 = 2048)
S = 2048
yy, xx = np.mgrid[0:S, 0:S]
nx = np.abs((xx - (S - 1) / 2.0) / (S / 2.0))
ny = np.abs((yy - (S - 1) / 2.0) / (S / 2.0))
# iOS superellipse exponent ~ 4.6 gives authentic Apple app icon curve
dist = (nx ** 4.6 + ny ** 4.6) ** (1.0 / 4.6)
alpha_hi = np.clip((1.0 - dist) * 320.0 + 0.5, 0.0, 1.0)
mask = Image.fromarray((alpha_hi * 255).astype(np.uint8), mode='L').resize((512, 512), Image.Resampling.LANCZOS)
icon_512.putalpha(mask)
icon_512.save(os.path.join(assets_dir, 'hiklink_icon.png'))

# 2. Prepare 图3 (assistant_row.png) and extract smiling briefcase avatar
im3 = Image.open(Path(__file__).resolve().parent / 'inputs' / 'media_1795613466150_961f3526.jpg').convert('RGBA')
arr3 = np.array(im3)
print('im3 size:', im3.size, 'top row min/max:', arr3[0,:,:3].min(), arr3[0,:,:3].max())
# Check if top/bottom rows have subtle grey divider line and trim cleanly
for y in range(6):
    print(f'im3 y={y} mean:', arr3[y,:,:3].mean())
for y in range(im3.height-6, im3.height):
    print(f'im3 y={y} mean:', arr3[y,:,:3].mean())

# Trim top/bottom 4px divider if present, keep pure crisp white card
im3_clean = im3.crop((0, 4, im3.width, im3.height - 4))
im3_clean.save(os.path.join(assets_dir, 'assistant_row.png'))

# Extract briefcase avatar from left side of im3 (roughly x=35..175, y=25..165)
# Find non-white bounding box in left 200px
left_strip = np.array(im3_clean)[:, :210, :3]
nonwhite = np.any(left_strip < 245, axis=2)
ys, xs = np.where(nonwhite)
ax0, ax1 = max(0, xs.min() - 8), min(210, xs.max() + 8)
ay0, ay1 = max(0, ys.min() - 8), min(im3_clean.height, ys.max() + 8)
print('avatar bbox:', ax0, ay0, ax1, ay1)
avatar = im3_clean.crop((ax0, ay0, ax1, ay1))
avatar.save(os.path.join(assets_dir, 'assistant_avatar.png'))

# 3. Test Chrome transparent PNG screenshot
chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
with tempfile.TemporaryDirectory() as td:
    html = os.path.join(td, 't.html')
    with open(html, 'w', encoding='utf-8') as f:
        f.write('<html><body style="margin:0;background:transparent"><div style="width:200px;height:200px;border-radius:40px;background:red"></div></body></html>')
    out = os.path.join(td, 't.png')
    subprocess.run([
        chrome, '--headless=new', '--no-sandbox', '--disable-gpu',
        '--default-background-color=00000000',
        '--window-size=400,400', f'--screenshot={out}',
        'file:///' + html.replace('\\', '/')
    ], check=True, capture_output=True)
    tp = Image.open(out).convert('RGBA')
    print('Chrome transparent corner alpha:', tp.getpixel((350, 350)), 'red box:', tp.getpixel((100, 100)))
