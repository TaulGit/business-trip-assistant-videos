import math, os, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 60
DURATION = 6.0
N_FRAMES = int(FPS * DURATION)

ASSETS = (Path(__file__).resolve().parent / 'assets')
LAYERS = (Path(__file__).resolve().parent / 'layers')
PREVIEW = (Path(__file__).resolve().parent / 'preview')
PREVIEW.mkdir(parents=True, exist_ok=True)
OUT_MP4 = (Path(__file__).resolve().parents[1] / '出差助手_开场动效.mp4')
WAV_PATH = (Path(__file__).resolve().parent / 'audio.wav')

# ---------------- Easing Helpers ----------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else (b if x > b else x)

def norm(t, t0, t1):
    if t1 <= t0: return 1.0 if t >= t1 else 0.0
    return clamp((t - t0) / (t1 - t0))

def lerp(a, b, u):
    return a + (b - a) * u

def ease_out_expo(u):
    return 1.0 if u >= 1.0 else 1.0 - (2.0 ** (-10.0 * u))

def ease_in_out_cubic(u):
    return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0

def ease_out_cubic(u):
    return 1.0 - (1.0 - u) ** 3

def ease_out_back(u, s=1.70158):
    u1 = u - 1.0
    return 1.0 + (s + 1.0) * (u1 ** 3) + s * (u1 ** 2)

def ease_in_out_quint(u):
    return 16 * (u ** 5) if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 5) / 2.0

def tap_bounce(t, tap_t, dur=0.26, depth=0.11):
    """Tactile press down then spring back."""
    if t < tap_t or t > tap_t + dur:
        return 1.0
    u = (t - tap_t) / dur
    if u < 0.35:
        p = ease_out_cubic(u / 0.35)
        return 1.0 - depth * p
    else:
        p = ease_out_back((u - 0.35) / 0.65, s=2.2)
        return (1.0 - depth) + depth * p

# ---------------- Audio Sound Design ----------------
def build_audio():
    sr = 44100
    n = int(sr * DURATION)
    audio = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(42)

    def add_slice(t_start, sig_l, sig_r=None):
        if sig_r is None:
            sig_r = sig_l
        i0 = int(t_start * sr)
        i1 = min(n, i0 + len(sig_l))
        if i1 > i0 and i0 >= 0:
            audio[i0:i1, 0] += sig_l[:i1 - i0]
            audio[i0:i1, 1] += sig_r[:i1 - i0]

    def whoosh(dur, f_low=180, f_high=900, amp=0.14):
        m = int(sr * dur)
        tt = np.linspace(0, 1, m)
        env = np.sin(np.pi * tt) ** 1.6
        # Band-swept noise + soft sine sub
        noise = rng.normal(0, 1, m)
        # simple running smoothing filter for warm air feel
        k = 24
        kernel = np.ones(k) / k
        smooth = np.convolve(noise, kernel, mode='same')
        freq = f_low + (f_high - f_low) * (tt ** 1.4)
        phase = 2 * np.pi * np.cumsum(freq) / sr
        tone = np.sin(phase) * 0.25
        sig = (smooth * 0.8 + tone) * env * amp
        return sig.astype(np.float32)

    def ui_tap(amp=0.28, pitch=980.0):
        dur = 0.14
        m = int(sr * dur)
        tt = np.arange(m) / sr
        # crisp glass click + warm pop
        click = np.sin(2 * np.pi * pitch * tt * np.exp(-tt * 14)) * np.exp(-tt * 55)
        sub = np.sin(2 * np.pi * 240 * tt * np.exp(-tt * 8)) * np.exp(-tt * 38)
        return ((click * 0.65 + sub * 0.55) * amp).astype(np.float32)

    def chime_note(freq, dur=0.55, amp=0.12):
        m = int(sr * dur)
        tt = np.arange(m) / sr
        env = np.minimum(1.0, tt / 0.012) * np.exp(-tt * 5.2)
        sig = (np.sin(2 * np.pi * freq * tt) * 0.78 +
               np.sin(2 * np.pi * freq * 2.0 * tt) * 0.18 +
               np.sin(2 * np.pi * freq * 3.0 * tt) * 0.04) * env * amp
        return sig.astype(np.float32)

    def bubble_pop(freq=580.0, amp=0.16):
        dur = 0.12
        m = int(sr * dur)
        tt = np.arange(m) / sr
        f_sweep = freq * (1.0 + 0.55 * (1.0 - np.exp(-tt * 40)))
        phase = 2 * np.pi * np.cumsum(f_sweep) / sr
        env = np.minimum(1.0, tt / 0.005) * np.exp(-tt * 32)
        return (np.sin(phase) * env * amp).astype(np.float32)

    # Timeline cues
    add_slice(0.08, whoosh(0.55, 160, 620, 0.13))            # Phone enter
    add_slice(1.12, ui_tap(0.30, 1050.0))                    # Tap HIKLINK
    add_slice(1.26, whoosh(0.45, 240, 1100, 0.12))           # App launch morph
    add_slice(2.08, whoosh(0.50, 200, 780, 0.11))            # Hero row lift
    add_slice(3.22, ui_tap(0.32, 1180.0))                    # Tap 出差助手
    add_slice(3.25, chime_note(880.0, 0.45, 0.09))           # Sparkle confirmation
    add_slice(3.45, whoosh(0.42, 260, 960, 0.10))            # Morph into chat
    add_slice(3.92, bubble_pop(540.0, 0.16))                 # AI bubble 1 pop
    # Gentle warm closing harmonic pad (C5, E5, G5, B5)
    add_slice(4.65, chime_note(523.25, 1.25, 0.065), chime_note(523.25 * 1.002, 1.25, 0.065))
    add_slice(4.72, chime_note(659.25, 1.20, 0.055), chime_note(659.25 * 0.998, 1.20, 0.055))
    add_slice(4.79, chime_note(783.99, 1.15, 0.055), chime_note(783.99 * 1.002, 1.15, 0.055))
    add_slice(4.86, chime_note(987.77, 1.10, 0.045), chime_note(987.77 * 0.999, 1.10, 0.045))

    # Soft limiter & fade out
    fade = np.ones(n, dtype=np.float32)
    fade[-int(sr * 0.15):] = np.linspace(1.0, 0.0, int(sr * 0.15))
    audio *= fade[:, None]
    peak = np.max(np.abs(audio))
    if peak > 0.7:
        audio *= (0.7 / peak)
    sf.write(str(WAV_PATH), audio, sr)
    print("Synthesized audio:", WAV_PATH)

# ---------------- Preload & Precompute Sprites ----------------
def load_img(path):
    return Image.open(path).convert('RGBA')

phone_shell = load_img(LAYERS / 'phone_shell.png')      # 820x1620
screen_home = load_img(LAYERS / 'screen_home.png')      # 740x1540
screen_list = load_img(LAYERS / 'screen_hiklink_list.png')
screen_chat = load_img(LAYERS / 'screen_chat_base.png')
card_hero   = load_img(LAYERS / 'card_assistant_hero.png') # 960x210
bubble_1    = load_img(LAYERS / 'chat_bubble_1.png')    # 680x440
bubble_2    = load_img(LAYERS / 'chat_bubble_2.png')    # 660x240
title_1     = load_img(LAYERS / 'title_step1.png')      # 980x190
title_2     = load_img(LAYERS / 'title_step2.png')
title_3     = load_img(LAYERS / 'title_step3.png')
cursor_img  = load_img(LAYERS / 'touch_cursor.png')     # 160x160
hik_icon    = load_img(ASSETS / 'hiklink_icon.png')     # 512x512
row_raw     = load_img(ASSETS / 'assistant_row.png')    # 1024x173

# Load bold font for "HIKLINK" icon label on home screen
FONT_PATH = r'C:\Windows\Fonts\msyhbd.ttc'
if not os.path.exists(FONT_PATH):
    FONT_PATH = r'C:\Windows\Fonts\msyh.ttc'
label_font = ImageFont.truetype(FONT_PATH, 23)

# Pre-build crisp rounded screen mask (740x1540, radius 82px)
def make_round_mask(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=r * 2, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)

SCREEN_MASK = make_round_mask(740, 1540, 82)

# Pre-build soft radial glow orbs for background & icon aura
def make_glow(size, rgb, power=2.2, max_alpha=255):
    yy, xx = np.mgrid[0:size, 0:size]
    cx = (size - 1) / 2.0
    dist = np.sqrt((xx - cx) ** 2 + (yy - cx) ** 2) / (size / 2.0)
    val = np.clip(1.0 - dist, 0.0, 1.0) ** power
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:, :, 0] = rgb[0]
    arr[:, :, 1] = rgb[1]
    arr[:, :, 2] = rgb[2]
    arr[:, :, 3] = (val * max_alpha).astype(np.uint8)
    return Image.fromarray(arr, mode='RGBA')

GLOW_RED  = make_glow(900, (239, 68, 68), power=2.3, max_alpha=68)
GLOW_BLUE = make_glow(960, (59, 130, 246), power=2.3, max_alpha=64)
GLOW_GOLD = make_glow(760, (245, 158, 11), power=2.4, max_alpha=48)
ICON_AURA = make_glow(360, (225, 29, 46), power=2.0, max_alpha=110)

# Pre-build phone shadow (880x1680)
def make_rect_shadow(w, h, r, blur, alpha_val):
    pad = blur * 2
    img = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([pad, pad, pad + w, pad + h], radius=r, fill=(15, 23, 42, alpha_val))
    return img.filter(ImageFilter.GaussianBlur(blur))

PHONE_SHADOW = make_rect_shadow(764, 1564, 104, 40, 72)
CARD_SHADOW  = make_rect_shadow(960, 210, 34, 34, 95)

# Pre-build studio backdrop (1080x1920 RGB -> RGBA) with soft vertical gradient & subtle dot grid
def make_studio_bg():
    yy = np.linspace(0, 1, H)[:, None]
    # Cool pearl studio gradient: #F8FAFC -> #EBF1FA -> #E3ECF8
    r = (248 * (1 - yy) + 227 * yy)
    g = (250 * (1 - yy) + 236 * yy)
    b = (252 * (1 - yy) + 248 * yy)
    rgb = np.zeros((H, W, 3), dtype=np.uint8)
    rgb[:, :, 0] = np.broadcast_to(r, (H, W)).astype(np.uint8)
    rgb[:, :, 1] = np.broadcast_to(g, (H, W)).astype(np.uint8)
    rgb[:, :, 2] = np.broadcast_to(b, (H, W)).astype(np.uint8)
    bg = Image.fromarray(rgb, mode='RGB').convert('RGBA')
    # Subtle dot matrix grid
    dots = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    step = 54
    for y in range(60, H, step):
        for x in range(54, W, step):
            # fade near edges
            dx = abs(x - W / 2) / (W / 2)
            dy = abs(y - H / 2) / (H / 2)
            a = int(34 * max(0.0, 1.0 - 0.65 * (dx * dx + dy * dy) / 2.0))
            if a > 2:
                dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(148, 163, 184, a))
    return Image.alpha_composite(bg, dots)

STUDIO_BG = make_studio_bg()

# Pre-build diagonal specular sheen strip (for icon & hero card glint)
def make_sheen_strip(w, h, angle_deg=-28):
    diag = int(math.hypot(w, h)) * 2
    s = Image.new('RGBA', (diag, diag), (0, 0, 0, 0))
    arr = np.zeros((diag, diag, 4), dtype=np.uint8)
    xx = np.arange(diag)[None, :]
    cx = diag / 2.0
    band_w = diag * 0.14
    prof = np.exp(-((xx - cx) / band_w) ** 2)
    arr[:, :, 0] = 255
    arr[:, :, 1] = 255
    arr[:, :, 2] = 255
    arr[:, :, 3] = np.broadcast_to((prof * 145).astype(np.uint8), (diag, diag))
    strip = Image.fromarray(arr, mode='RGBA').rotate(angle_deg, resample=Image.Resampling.BICUBIC)
    return strip

SHEEN_BIG = make_sheen_strip(960, 260, -24)

# ---------------- Helper Compositing Functions ----------------
def paste_centered(dst, src, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.005 or scale <= 0.01:
        return
    if abs(scale - 1.0) > 1e-3:
        nw = max(1, int(round(src.width * scale)))
        nh = max(1, int(round(src.height * scale)))
        im = src.resize((nw, nh), Image.Resampling.BICUBIC)
    else:
        im = src
    if alpha < 0.995:
        im = im.copy()
        a = im.getchannel('A').point(lambda v: int(v * alpha))
        im.putalpha(a)
    x0 = int(round(cx - im.width / 2.0))
    y0 = int(round(cy - im.height / 2.0))
    dst.alpha_composite(im, (x0, y0))

def apply_sheen(card_img, progress):
    """Overlay a diagonal glossy light sweep across card_img based on progress in [0, 1]."""
    if progress <= 0.0 or progress >= 1.0:
        return card_img
    w, h = card_img.size
    out = card_img.copy()
    sx = int(lerp(-w * 0.65, w * 1.55, progress))
    sy = h // 2
    # Create sheen cropped to card bounds and masked by card alpha
    layer = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    layer.alpha_composite(SHEEN_BIG, (sx - SHEEN_BIG.width // 2, sy - SHEEN_BIG.height // 2))
    card_alpha = card_img.getchannel('A')
    la = layer.getchannel('A')
    # multiply alpha so sheen never spills outside rounded corners
    merged_a = Image.fromarray(((np.array(la, dtype=np.float32) * np.array(card_alpha, dtype=np.float32)) / 255.0).astype(np.uint8))
    layer.putalpha(merged_a)
    return Image.alpha_composite(out, layer)

def draw_ripples(canvas, cx, cy, t, tap_t, color1=(225, 29, 46), color2=(255, 255, 255), max_r=210):
    if t < tap_t or t > tap_t + 0.65:
        return
    u = (t - tap_t) / 0.65
    ov = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for idx, (delay, col, lw) in enumerate([(0.0, color1, 7), (0.14, color2, 5)]):
        uu = norm(u, delay, 1.0)
        if uu <= 0.0 or uu >= 1.0:
            continue
        p = ease_out_expo(uu)
        r = 24 + max_r * p
        a = int(215 * ((1.0 - uu) ** 1.6))
        if a > 2:
            d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(col[0], col[1], col[2], a), width=max(1, int(lw * (1 - 0.5 * uu))))
    # 8 subtle micro-sparks
    p_sp = ease_out_expo(u)
    a_sp = int(220 * ((1.0 - u) ** 1.8))
    if a_sp > 3:
        for k in range(8):
            ang = k * (math.pi / 4.0) + 0.25
            dist = 42 + max_r * 0.85 * p_sp
            px = cx + math.cos(ang) * dist
            py = cy + math.sin(ang) * dist
            sr_ = max(2.0, 7.0 * (1.0 - u))
            d.ellipse([px - sr_, py - sr_, px + sr_, py + sr_], fill=(color1[0], color1[1], color1[2], a_sp))
    canvas.alpha_composite(ov)

def perspective_coeffs(src_pts, dst_pts):
    """Solve 8-param PIL perspective transform mapping dst->src."""
    matrix = []
    for p1, p2 in zip(dst_pts, src_pts):
        matrix.append([p1[0], p1[1], 1, 0, 0, 0, -p2[0]*p1[0], -p2[0]*p1[1]])
        matrix.append([0, 0, 0, p1[0], p1[1], 1, -p2[1]*p1[0], -p2[1]*p1[1]])
    A = np.matrix(matrix, dtype=float)
    B = np.array(src_pts).reshape(8)
    res = np.dot(np.linalg.inv(A.T * A) * A.T, B)
    return np.array(res).reshape(8)

def tilt_phone(img, tilt_x=0.0):
    """Apply subtle 3D keystone tilt when tilt_x != 0 (e.g. phone leaning back slightly on entrance)."""
    if abs(tilt_x) < 1e-3:
        return img
    w, h = img.size
    dx = w * 0.055 * tilt_x
    dy = h * 0.018 * abs(tilt_x)
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    dst = [(dx, dy), (w - dx, dy), (w, h), (0, h)]
    coeffs = perspective_coeffs(src, dst)
    return img.transform((w, h), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)

# ---------------- Per-Frame Render ----------------
def render_frame(frame_idx):
    t = frame_idx / FPS
    frame = STUDIO_BG.copy()

    # 1. Ambient drifting aurora orbs
    red_amt = 1.0 - norm(t, 1.85, 2.75)
    blue_amt = norm(t, 1.75, 2.75)
    drift_x = math.sin(t * 1.1) * 45
    drift_y = math.cos(t * 0.9) * 35
    if red_amt > 0.01:
        paste_centered(frame, GLOW_RED, 760 + drift_x, 560 + drift_y, scale=1.05, alpha=0.85 * red_amt)
        paste_centered(frame, GLOW_RED, 280 - drift_x, 1420 - drift_y, scale=0.85, alpha=0.55 * red_amt)
    if blue_amt > 0.01:
        paste_centered(frame, GLOW_BLUE, 310 + drift_x, 620 - drift_y, scale=1.1, alpha=0.90 * blue_amt)
        paste_centered(frame, GLOW_GOLD, 820 - drift_x, 1340 + drift_y, scale=0.95, alpha=0.80 * blue_amt)

    # 2. Top Kinetic Single-Line Title (around y = 128)
    if t < 1.80:
        u_in = ease_out_expo(norm(t, 0.12, 0.62))
        u_out = ease_in_out_cubic(norm(t, 1.48, 1.80))
        a = u_in * (1.0 - u_out)
        dy = lerp(24, 0, u_in) + lerp(0, -20, u_out)
        paste_centered(frame, title_1, 540, 128 + dy, scale=lerp(0.94, 1.0, u_in), alpha=a)
    if 1.65 <= t < 3.70:
        u_in = ease_out_expo(norm(t, 1.72, 2.22))
        u_out = ease_in_out_cubic(norm(t, 3.35, 3.70))
        a = u_in * (1.0 - u_out)
        dy = lerp(24, 0, u_in) + lerp(0, -20, u_out)
        paste_centered(frame, title_2, 540, 128 + dy, scale=lerp(0.94, 1.0, u_in), alpha=a)
    if t >= 3.55:
        u_in = ease_out_expo(norm(t, 3.62, 4.15))
        dy = lerp(24, 0, u_in)
        paste_centered(frame, title_3, 540, 128 + dy, scale=lerp(0.94, 1.0, u_in), alpha=u_in)

    # 3. Phone Transform Parameters (enlarged to fill more vertical & horizontal frame)
    u_enter = ease_out_expo(norm(t, 0.00, 0.72))
    # Gentle floating breath
    breath_y = math.sin(t * 2.1) * 4.5 * u_enter
    # Larger camera scale (~0.99 -> 1.015)
    cam_scale = lerp(0.84, 0.99, u_enter)
    if 1.15 <= t < 2.15:
        u_z = ease_in_out_cubic(norm(t, 1.22, 1.85))
        cam_scale += 0.022 * math.sin(math.pi * u_z)
    elif 3.35 <= t <= 6.00:
        u_z = ease_out_expo(norm(t, 3.42, 4.30))
        cam_scale = lerp(0.99, 1.015, u_z)

    phone_cx = 540.0
    phone_cy = 1045.0 + lerp(150.0, 0.0, u_enter) + breath_y
    phone_alpha = norm(t, 0.00, 0.30)
    tilt_amt = (1.0 - u_enter) * 1.35

    # 4. Assemble Inside-Phone Screen Viewport (740 x 1540)
    screen_canvas = Image.new('RGBA', (740, 1540), (255, 255, 255, 255))

    # --- Scene A: Home screen (0.00 -> 1.78s) ---
    if t < 1.82:
        screen_canvas.alpha_composite(screen_home, (0, 0))
        # Hero icon (图2 hiklink_icon.png) at center slot (370, 804)
        u_icon_pop = ease_out_back(norm(t, 0.22, 0.72), s=1.8)
        icon_bounce = tap_bounce(t, 1.12, dur=0.22, depth=0.12)
        # Base icon size in grid is 148px; hero pop brings it up cleanly to ~174px (1.17x)
        icon_base_scale = (148.0 / 512.0) * lerp(0.25, 1.17, u_icon_pop) * icon_bounce

        # Crimson aura behind icon
        aura_a = u_icon_pop * (1.0 - norm(t, 1.35, 1.75))
        paste_centered(screen_canvas, ICON_AURA, 370, 804, scale=1.05 * u_icon_pop, alpha=0.65 * aura_a)

        # Label "HIKLINK"
        lbl_a = int(255 * u_icon_pop * (1.0 - norm(t, 1.24, 1.45)))
        if lbl_a > 2:
            d_lbl = ImageDraw.Draw(screen_canvas)
            bbox = d_lbl.textbbox((0, 0), 'HIKLINK', font=label_font)
            tw = bbox[2] - bbox[0]
            d_lbl.text((370 - tw / 2, 898), 'HIKLINK', font=label_font, fill=(15, 23, 42, lbl_a))

        # Morph expansion (1.25s -> 1.75s): icon scales up & crimson brand wash fills screen
        if t < 1.26:
            ic = hik_icon
            # Specular sheen sweep across icon at 0.58 -> 1.02s
            sh_p = norm(t, 0.58, 1.02)
            if 0.0 < sh_p < 1.0:
                ic = apply_sheen(ic, sh_p)
            paste_centered(screen_canvas, ic, 370, 804, scale=icon_base_scale, alpha=u_icon_pop)
        else:
            u_morph = ease_in_out_quint(norm(t, 1.25, 1.72))
            morph_scale = lerp(icon_base_scale, 3.8, u_morph)
            paste_centered(screen_canvas, hik_icon, 370, lerp(804, 770, u_morph), scale=morph_scale, alpha=1.0 - norm(t, 1.52, 1.74))
            # Crimson launch fill
            crimson_a = int(255 * norm(t, 1.34, 1.62) * (1.0 - norm(t, 1.68, 1.82)))
            if crimson_a > 2:
                cr_ov = Image.new('RGBA', (740, 1540), (223, 31, 38, crimson_a))
                screen_canvas.alpha_composite(cr_ov)

    # --- Scene B: HIKLINK Message List (1.60 -> 3.85s) ---
    if 1.58 <= t < 3.90:
        u_list_in = ease_out_expo(norm(t, 1.58, 1.98))
        # Slide list slightly in from subtle zoom
        list_layer = screen_list.copy()
        # Place 图3 (assistant_row.png) inside the hero row placeholder (y=781) while resting in list
        if t < 2.25:
            # Fit 1024x173 row nicely into 700px wide inside list
            row_scale = 700.0 / row_raw.width
            paste_centered(list_layer, row_raw, 370, 781, scale=row_scale, alpha=1.0)
        if u_list_in < 0.995:
            paste_centered(screen_canvas, list_layer, 370, 770, scale=lerp(0.92, 1.0, u_list_in), alpha=u_list_in)
        else:
            screen_canvas.alpha_composite(list_layer, (0, 0))

        # Spotlight dim on phone list when 图3 lifts off (2.05 -> 3.60s)
        dim_in = ease_out_cubic(norm(t, 2.05, 2.55))
        dim_out = norm(t, 3.45, 3.80)
        dim_a = int(125 * dim_in * (1.0 - dim_out))
        if dim_a > 2:
            screen_canvas.alpha_composite(Image.new('RGBA', (740, 1540), (15, 23, 42, dim_a)))

    # --- Scene C: 出差助手 Chat Interface (3.42 -> 6.00s) ---
    if t >= 3.42:
        u_chat_in = ease_out_expo(norm(t, 3.42, 3.92))
        chat_layer = screen_chat.copy()
        # Bubble 1 (AI Welcome card matching 图1 upper half) pops in at 3.88 -> 4.38s
        if t >= 3.88:
            u_b1 = ease_out_back(norm(t, 3.88, 4.38), s=1.35)
            b1_a = norm(t, 3.88, 4.18)
            b1_dy = lerp(55, 0, u_b1)
            b_img = bubble_1
            sh_b = norm(t, 4.55, 5.25)
            if 0.0 < sh_b < 1.0:
                b_img = apply_sheen(b_img, sh_b)
            paste_centered(chat_layer, b_img, 365, 575 + b1_dy, scale=lerp(0.90, 1.0, u_b1), alpha=b1_a)

        if u_chat_in < 0.995:
            # Wipe/zoom from center
            paste_centered(screen_canvas, chat_layer, 370, 770, scale=lerp(0.92, 1.0, u_chat_in), alpha=u_chat_in)
        else:
            screen_canvas.alpha_composite(chat_layer, (0, 0))

    # Clip screen_canvas cleanly to 82px inner screen radius
    screen_canvas.putalpha(SCREEN_MASK)

    # Assemble Full Phone Unit (784x1584)
    phone_unit = Image.new('RGBA', (784, 1584), (0, 0, 0, 0))
    phone_unit.alpha_composite(screen_canvas, (22, 22))
    phone_unit.alpha_composite(phone_shell, (0, 0))

    if abs(tilt_amt) > 0.01:
        phone_unit = tilt_phone(phone_unit, tilt_amt)

    # Composite Phone Shadow & Phone Unit onto main 1080x1920 frame
    paste_centered(frame, PHONE_SHADOW, phone_cx, phone_cy + 28, scale=cam_scale * 0.99, alpha=phone_alpha * 0.85)
    paste_centered(frame, phone_unit, phone_cx, phone_cy, scale=cam_scale, alpha=phone_alpha)

    # Map screen coordinates (sx, sy) -> main frame coordinates (fx, fy)
    def screen_to_frame(sx, sy):
        fx = phone_cx + (sx - 370.0) * cam_scale
        fy = phone_cy + (sy - 770.0) * cam_scale
        return fx, fy

    # 5. Hero Card Lift-Off Overlay for 图3 (2.05 -> 3.68s) — floats ABOVE the phone frame!
    if 2.05 <= t < 3.68:
        # Starting position inside phone list: (sx=370, sy=781), width ~700px -> scale ~ 700/960 = 0.729 * cam_scale
        start_fx, start_fy = screen_to_frame(370, 781)
        start_scale = (700.0 / 960.0) * cam_scale

        # Target hero spotlight position: centered at (540, 1030), width ~960 * 1.01 = 970px!
        target_fx, target_fy = 540.0, 1030.0
        target_scale = 1.01

        u_lift = ease_out_back(norm(t, 2.05, 2.68), s=1.25)
        u_exit = ease_in_out_cubic(norm(t, 3.40, 3.68))

        cur_fx = lerp(start_fx, target_fx, u_lift)
        cur_fy = lerp(start_fy, target_fy, u_lift)
        c_scale = lerp(start_scale, target_scale, u_lift) * tap_bounce(t, 3.22, dur=0.22, depth=0.065)

        if u_exit > 0.0:
            # Morph/zoom into chat screen
            c_scale *= lerp(1.0, 1.12, u_exit)
        card_a = norm(t, 2.05, 2.20) * (1.0 - u_exit)

        if card_a > 0.01:
            # Deep 3D shadow under lifted 图3 card
            paste_centered(frame, CARD_SHADOW, cur_fx, cur_fy + 26 * u_lift, scale=c_scale * 1.03, alpha=card_a * u_lift * 0.9)
            c_img = card_hero
            sh_p2 = norm(t, 2.55, 3.12)
            if 0.0 < sh_p2 < 1.0:
                c_img = apply_sheen(c_img, sh_p2)
            paste_centered(frame, c_img, cur_fx, cur_fy, scale=c_scale, alpha=card_a)

    # 6. Touch Cursor & Tap Ripples (Beat 1: tap 图2; Beat 3: tap 图3)
    # Tap 1 at HIKLINK icon
    h_fx, h_fy = screen_to_frame(370, 804)
    if 0.68 <= t < 1.48:
        u_mv = ease_out_expo(norm(t, 0.68, 1.08))
        cx = lerp(h_fx + 220, h_fx + 10, u_mv)
        cy = lerp(h_fy + 260, h_fy + 12, u_mv)
        ca = norm(t, 0.68, 0.84) * (1.0 - norm(t, 1.24, 1.46))
        cs = 0.88 * tap_bounce(t, 1.12, dur=0.24, depth=0.22)
        paste_centered(frame, cursor_img, cx, cy, scale=cs, alpha=ca)
    draw_ripples(frame, h_fx, h_fy, t, 1.12, color1=(225, 29, 46), color2=(255, 255, 255), max_r=195)

    # Tap 2 at floating 出差助手 card (center slightly toward left-middle over text/icon: x=480, y=1030)
    if 2.72 <= t < 3.55:
        u_mv2 = ease_out_expo(norm(t, 2.72, 3.16))
        cx2 = lerp(740, 480, u_mv2)
        cy2 = lerp(1310, 1036, u_mv2)
        ca2 = norm(t, 2.72, 2.90) * (1.0 - norm(t, 3.34, 3.54))
        cs2 = 0.94 * tap_bounce(t, 3.22, dur=0.24, depth=0.22)
        paste_centered(frame, cursor_img, cx2, cy2, scale=cs2, alpha=ca2)
    draw_ripples(frame, 480, 1032, t, 3.22, color1=(37, 99, 235), color2=(245, 158, 11), max_r=230)

    # 7. Subtle bottom progress bar accent (y=1892)
    bar_w = int(320 * (t / DURATION))
    if bar_w > 2:
        bd = ImageDraw.Draw(frame)
        x0 = (W - 320) // 2
        bd.rounded_rectangle([x0, 1892, x0 + 320, 1899], radius=4, fill=(203, 213, 225, 130))
        bar_col = (225, 29, 46, 210) if t < 1.85 else ((37, 99, 235, 220) if t < 3.65 else (16, 185, 129, 225))
        bd.rounded_rectangle([x0, 1892, x0 + max(8, bar_w), 1899], radius=4, fill=bar_col)

    return frame.convert('RGB')

def main():
    build_audio()
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, '-y',
        '-f', 'rawvideo', '-vcodec', 'rawvideo',
        '-s', f'{W}x{H}', '-pix_fmt', 'rgb24', '-r', str(FPS),
        '-i', '-',
        '-i', str(WAV_PATH),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
        '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level:v', '4.2',
        '-c:a', 'aac', '-b:a', '192k',
        '-movflags', '+faststart',
        '-shortest',
        str(OUT_MP4)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    preview_frames = {int(sec * FPS): sec for sec in [0.65, 1.16, 1.50, 2.00, 2.85, 3.30, 4.35, 5.40]}
    for i in range(N_FRAMES):
        rgb = render_frame(i)
        if i in preview_frames:
            rgb.save(PREVIEW / f'key_{preview_frames[i]:.2f}s.jpg', quality=92)
        proc.stdin.write(rgb.tobytes())
        if (i + 1) % 60 == 0:
            print(f'Rendered {i + 1}/{N_FRAMES} frames...')
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(f'ffmpeg exited with {rc}')
    print('Done! Saved:', OUT_MP4, 'size:', OUT_MP4.stat().st_size, 'bytes')

if __name__ == '__main__':
    main()
