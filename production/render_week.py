import math, os, subprocess
from pathlib import Path
import numpy as np
import soundfile as sf
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H = 1080, 1920
FPS = 60
DURATION = 18.0
N_FRAMES = int(FPS * DURATION)

ASSETS = (Path(__file__).resolve().parent / 'assets')
LAYERS1 = (Path(__file__).resolve().parent / 'layers')
LAYERS2 = (Path(__file__).resolve().parent / 'layers_v2')
PREVIEW = (Path(__file__).resolve().parent / 'preview_v3')
LAYERS3 = LAYERS2.parent / "layers_week"
OUT_MP4 = (Path(__file__).resolve().parents[1] / '出差助手_本周出差总结.mp4')
WAV_PATH = (Path(__file__).resolve().parent / 'audio_week.wav')

# ---------------- Easing ----------------
def clamp(x, a=0.0, b=1.0): return a if x < a else (b if x > b else x)
def norm(t, t0, t1): return (1.0 if t >= t1 else 0.0) if t1 <= t0 else clamp((t - t0) / (t1 - t0))
def lerp(a, b, u): return a + (b - a) * u
def ease_out_expo(u): return 1.0 if u >= 1.0 else 1.0 - (2.0 ** (-10.0 * u))
def ease_out_cubic(u): return 1.0 - (1.0 - u) ** 3
def ease_in_out_cubic(u): return 4.0 * u * u * u if u < 0.5 else 1.0 - ((-2.0 * u + 2.0) ** 3) / 2.0
def ease_out_back(u, s=1.6):
    u1 = u - 1.0
    return 1.0 + (s + 1.0) * (u1 ** 3) + s * (u1 ** 2)

def tap_bounce(t, tap_t, dur=0.24, depth=0.10):
    if t < tap_t or t > tap_t + dur: return 1.0
    u = (t - tap_t) / dur
    if u < 0.35: return 1.0 - depth * ease_out_cubic(u / 0.35)
    return (1.0 - depth) + depth * ease_out_back((u - 0.35) / 0.65, s=2.0)

# ---------------- Audio ----------------
def build_audio():
    sr = 44100
    n = int(sr * DURATION)
    audio = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(108)

    def add_slice(t_start, sig_l, sig_r=None):
        if sig_r is None: sig_r = sig_l
        i0 = int(t_start * sr)
        i1 = min(n, i0 + len(sig_l))
        if i1 > i0 and i0 >= 0:
            audio[i0:i1, 0] += sig_l[:i1 - i0]
            audio[i0:i1, 1] += sig_r[:i1 - i0]

    def whoosh(dur, f_low=180, f_high=850, amp=0.12):
        m = int(sr * dur)
        tt = np.linspace(0, 1, m)
        env = np.sin(np.pi * tt) ** 1.6
        smooth = np.convolve(rng.normal(0, 1, m), np.ones(24) / 24, mode='same')
        freq = f_low + (f_high - f_low) * (tt ** 1.3)
        tone = np.sin(2 * np.pi * np.cumsum(freq) / sr) * 0.25
        return ((smooth * 0.8 + tone) * env * amp).astype(np.float32)

    def ui_tap(amp=0.28, pitch=1080.0):
        m = int(sr * 0.14)
        tt = np.arange(m) / sr
        click = np.sin(2 * np.pi * pitch * tt * np.exp(-tt * 14)) * np.exp(-tt * 55)
        sub = np.sin(2 * np.pi * 240 * tt * np.exp(-tt * 8)) * np.exp(-tt * 38)
        return ((click * 0.65 + sub * 0.55) * amp).astype(np.float32)

    def bubble_pop(freq=560.0, amp=0.16):
        m = int(sr * 0.12)
        tt = np.arange(m) / sr
        f_sweep = freq * (1.0 + 0.55 * (1.0 - np.exp(-tt * 40)))
        env = np.minimum(1.0, tt / 0.005) * np.exp(-tt * 32)
        return (np.sin(2 * np.pi * np.cumsum(f_sweep) / sr) * env * amp).astype(np.float32)

    def chime(freq, dur=0.6, amp=0.09):
        m = int(sr * dur)
        tt = np.arange(m) / sr
        env = np.minimum(1.0, tt / 0.012) * np.exp(-tt * 4.8)
        return ((np.sin(2 * np.pi * freq * tt) * 0.8 + np.sin(2 * np.pi * freq * 2 * tt) * 0.2) * env * amp).astype(np.float32)

    add_slice(0.05, whoosh(0.50, 160, 620, 0.12))
    add_slice(0.32, bubble_pop(620.0, 0.16))    # Reminder pop
    add_slice(2.22, whoosh(0.38, 220, 740, 0.10)) # Voice panel up
    add_slice(3.85, ui_tap(0.30, 1140.0))       # Tap Send
    add_slice(4.06, bubble_pop(680.0, 0.16))    # User msg sent
    add_slice(4.28, bubble_pop(520.0, 0.13))    # Thinking bubble
    add_slice(5.22, whoosh(0.42, 260, 980, 0.10)) # Streaming plan expand
    add_slice(5.30, chime(523.25, 1.3, 0.065), chime(524.2, 1.3, 0.065))
    add_slice(5.42, chime(659.25, 1.2, 0.055), chime(658.0, 1.2, 0.055))
    add_slice(5.54, chime(783.99, 1.1, 0.055), chime(785.5, 1.1, 0.055))
    add_slice(6.40, chime(1046.5, 0.85, 0.06))  # Plan synced sparkle

    fade = np.ones(n, dtype=np.float32)
    fade[-int(sr * 0.15):] = np.linspace(1.0, 0.0, int(sr * 0.15))
    audio *= fade[:, None]
    peak = np.max(np.abs(audio))
    if peak > 0.7: audio *= (0.7 / peak)
    sf.write(str(WAV_PATH), audio, sr)

# ---------------- Load Assets ----------------
def load_img(p): return Image.open(p).convert('RGBA')

phone_shell   = load_img(LAYERS1 / 'phone_shell.png')
cursor_img    = load_img(LAYERS1 / 'touch_cursor.png')
avatar_img    = load_img(ASSETS / 'assistant_avatar.png')
chat_shell    = load_img(LAYERS2 / 'chat_shell.png')
remind_bub    = load_img(LAYERS3 / 'history.png')
history_user  = load_img(LAYERS3 / "history_user.png")
user_bub      = load_img(LAYERS3 / 'user_bubble.png')

titles        = [load_img(LAYERS3 / f'title_{i}.png') for i in (1, 2, 3, 4)]

FONT_REG = r'C:\Windows\Fonts\msyh.ttc'
FONT_BD  = r'C:\Windows\Fonts\msyhbd.ttc'
font_voice = ImageFont.truetype(FONT_REG, 29)
font_send  = ImageFont.truetype(FONT_BD, 25)
font_think = ImageFont.truetype(FONT_REG, 28)

def make_round_mask(w, h, r):
    m = Image.new('L', (w * 2, h * 2), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * 2 - 1, h * 2 - 1], radius=r * 2, fill=255)
    return m.resize((w, h), Image.Resampling.LANCZOS)

SCREEN_MASK = make_round_mask(740, 1540, 82)

def make_glow(size, rgb, power=2.2, max_alpha=255):
    yy, xx = np.mgrid[0:size, 0:size]
    cx = (size - 1) / 2.0
    dist = np.sqrt((xx - cx) ** 2 + (yy - cx) ** 2) / (size / 2.0)
    val = np.clip(1.0 - dist, 0.0, 1.0) ** power
    arr = np.zeros((size, size, 4), dtype=np.uint8)
    arr[:, :, 0], arr[:, :, 1], arr[:, :, 2] = rgb
    arr[:, :, 3] = (val * max_alpha).astype(np.uint8)
    return Image.fromarray(arr, mode='RGBA')

GLOW_BLUE  = make_glow(960, (59, 130, 246), power=2.3, max_alpha=64)
GLOW_PURP  = make_glow(900, (124, 58, 237), power=2.3, max_alpha=56)
GLOW_GREEN = make_glow(860, (16, 185, 129), power=2.3, max_alpha=58)

def make_rect_shadow(w, h, r, blur, alpha_val):
    pad = blur * 2
    img = Image.new('RGBA', (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle([pad, pad, pad + w, pad + h], radius=r, fill=(15, 23, 42, alpha_val))
    return img.filter(ImageFilter.GaussianBlur(blur))

PHONE_SHADOW = make_rect_shadow(764, 1564, 104, 40, 72)

def make_studio_bg():
    yy = np.linspace(0, 1, H)[:, None]
    rgb = np.zeros((H, W, 3), dtype=np.uint8)
    rgb[:, :, 0] = np.broadcast_to(248 * (1 - yy) + 227 * yy, (H, W)).astype(np.uint8)
    rgb[:, :, 1] = np.broadcast_to(250 * (1 - yy) + 236 * yy, (H, W)).astype(np.uint8)
    rgb[:, :, 2] = np.broadcast_to(252 * (1 - yy) + 248 * yy, (H, W)).astype(np.uint8)
    bg = Image.fromarray(rgb, mode='RGB').convert('RGBA')
    dots = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(dots)
    for y in range(60, H, 54):
        for x in range(54, W, 54):
            dx, dy = abs(x - W / 2) / (W / 2), abs(y - H / 2) / (H / 2)
            a = int(34 * max(0.0, 1.0 - 0.65 * (dx * dx + dy * dy) / 2.0))
            if a > 2: dd.ellipse([x - 2, y - 2, x + 2, y + 2], fill=(148, 163, 184, a))
    return Image.alpha_composite(bg, dots)

STUDIO_BG = make_studio_bg()

def paste_centered(dst, src, cx, cy, scale=1.0, alpha=1.0):
    if alpha <= 0.005 or scale <= 0.01: return
    im = src.resize((max(1, int(round(src.width * scale))), max(1, int(round(src.height * scale)))), Image.Resampling.BICUBIC) if abs(scale - 1.0) > 1e-3 else src
    if alpha < 0.995:
        im = im.copy()
        im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    dst.alpha_composite(im, (int(round(cx - im.width / 2.0)), int(round(cy - im.height / 2.0))))

def draw_ripples(canvas, cx, cy, t, tap_t, color1=(225, 29, 46), color2=(255, 255, 255), max_r=170):
    if t < tap_t or t > tap_t + 0.60: return
    u = (t - tap_t) / 0.60
    ov = Image.new('RGBA', canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    for delay, col, lw in [(0.0, color1, 6), (0.14, color2, 4)]:
        uu = norm(u, delay, 1.0)
        if 0.0 < uu < 1.0:
            r = 20 + max_r * ease_out_expo(uu)
            a = int(210 * ((1.0 - uu) ** 1.6))
            if a > 2: d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(*col, a), width=max(1, int(lw * (1 - 0.5 * uu))))
    canvas.alpha_composite(ov)

def draw_text_panel(scr, t):
    """Draw animated voice input bar & waveform panel (图2) inside phone screen."""
    u_in = ease_out_expo(norm(t, 2.20, 2.55))
    u_out = ease_in_out_cubic(norm(t, 3.95, 4.22))
    vis = u_in * (1.0 - u_out)
    if vis <= 0.01: return

    panel_h = 180
    y0 = int(1540 - panel_h * vis)
    ov = Image.new('RGBA', (740, 1540), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)

    # Panel background
    d.rectangle([0, y0, 740, 1540], fill=(247, 248, 250, 255))
    d.line([0, y0, 740, y0], fill=(226, 232, 240, 255), width=2)

    # Voice-to-text box + Send button
    box_y0, box_y1 = y0 + 20, y0 + 114
    d.rounded_rectangle([24, box_y0, 586, box_y1], radius=16, fill=(255, 255, 255, 255), outline=(226, 232, 240, 255), width=2)

    full_txt = "生成本周的出差总结"
    u_type = norm(t, 2.35, 3.60)
    n_chars = int(round(len(full_txt) * u_type))
    cur_txt = full_txt[:n_chars]
    # Wrap cleanly at 18 chars
    line1 = cur_txt[:18]
    line2 = cur_txt[18:]
    d.text((40, box_y0 + 12), line1, font=font_voice, fill=(15, 23, 42, 255))
    if line2:
        d.text((40, box_y0 + 50), line2, font=font_voice, fill=(15, 23, 42, 255))

    # Blinking red cursor
    if t < 3.85 and int(t * 4) % 2 == 0:
        last_line = line2 if line2 else line1
        cy_c = box_y0 + (54 if line2 else 18)
        bbox = d.textbbox((0, 0), last_line, font=font_voice)
        cx_c = 42 + (bbox[2] - bbox[0]) + 4
        d.line([cx_c, cy_c, cx_c, cy_c + 28], fill=(225, 29, 46, 255), width=3)

    # Red Send button
    s_bounce = tap_bounce(t, 3.85, dur=0.20, depth=0.12)
    sb_cx, sb_cy = 656, (box_y0 + box_y1) // 2
    sw, sh = int(112 * s_bounce), int(64 * s_bounce)
    d.rounded_rectangle([sb_cx - sw//2, sb_cy - sh//2, sb_cx + sw//2, sb_cy + sh//2], radius=14, fill=(239, 68, 68, 255))
    d.text((sb_cx - 22, sb_cy - 15), "发送", font=font_send, fill=(255, 255, 255, 255))

    scr.alpha_composite(ov)

def draw_thinking_bubble(scr, t, y_center):
    """Draw 图3 '正在思考中...' bubble with rotating gradient ring."""
    if t < 4.22 or t >= 5.26: return
    u_in = ease_out_back(norm(t, 4.22, 4.50), s=1.3)
    u_out = norm(t, 5.14, 5.26)
    a = norm(t, 4.22, 4.38) * (1.0 - u_out)
    if a <= 0.01: return

    bub = Image.new('RGBA', (680, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(bub)
    # Avatar
    d.rounded_rectangle([12, 14, 90, 92], radius=16, fill=(255, 255, 255, 255))
    av = avatar_img.resize((64, 64), Image.Resampling.LANCZOS)
    bub.alpha_composite(av, (19, 21))
    # Bubble box
    d.rounded_rectangle([106, 14, 410, 92], radius=16, fill=(255, 255, 255, 255))
    # Rotating spinner arc
    sp_cx, sp_cy, sp_r = 144, 53, 15
    ang0 = (t * 360.0) % 360.0
    d.arc([sp_cx - sp_r, sp_cy - sp_r, sp_cx + sp_r, sp_cy + sp_r], start=0, end=360, fill=(226, 232, 240, 255), width=4)
    d.arc([sp_cx - sp_r, sp_cy - sp_r, sp_cx + sp_r, sp_cy + sp_r], start=ang0, end=ang0 + 230, fill=(59, 130, 246, 255), width=4)
    d.text((174, 38), "正在思考中...", font=font_think, fill=(100, 116, 139, 255))

    paste_centered(scr, bub, 365, y_center + lerp(24, 0, u_in), scale=lerp(0.92, 1.0, u_in), alpha=a)


report_avatar = avatar_img.resize((72,72),Image.Resampling.LANCZOS)
sections = [
('title','2026年11月第2周出差报告'),
('meta','统计周期  11月9日—11月15日'),
('head','一、出差概况'),('body','本周围绕园区改造开展现场支持，重点是确认部署方案和验证设备联动。'),
('head','二、出差记录'),('sub','11月10日（周二） · 项目支持'),('body','上午与现场团队确认通行和访客管理流程。下午完成首批设备安装，并对照方案测试通行效果。'),
('head','三、出差计划'),('body','本周无已提交的出差计划。'),
('head','四、汇总'),('sub','风险'),('body','剩余点位施工时间紧，现场人手需要尽快落实。'),('sub','待办事项'),('body','与施工方确认增援人员，逐项排定安装和复测时间。'),('sub','商机'),('body','客户认可试点效果，希望评估将方案推广到其他场地的可行性。'),('meta','以上内容由 AI 生成')]
styles={'title':(38,True),'head':(35,True),'sub':(31,True),'body':(30,False),'meta':(25,False)}
layout=[]
offset=0
for role,paragraph in sections:
    size,bold=styles[role]
    font=ImageFont.truetype(FONT_BD if bold else FONT_REG,size)
    line=''
    offset+=14 if role=='head' else 4
    for ch in paragraph:
        if font.getlength(line+ch)>528:
            layout.append((offset,line,font,role))
            offset+=size+13
            line=''
        line+=ch
    layout.append((offset,line,font,role))
    offset+=size+15
total_chars=sum(len(row[1]) for row in layout)
def visible_rows(count):
    rows=[]
    for y,line,font,role in layout:
        if count<=0: break
        rows.append((y,line[:count],font,'#64748b' if role=='meta' else '#182235'))
        count-=len(line)
    return rows

# ---------------- Per-Frame Render ----------------
def render_frame(frame_idx):
    t = frame_idx / FPS
    frame = STUDIO_BG.copy()

    # 1. Ambient drifting orbs
    dx, dy = math.sin(t * 1.1) * 40, math.cos(t * 0.9) * 30
    paste_centered(frame, GLOW_BLUE, 300 + dx, 600 - dy, scale=1.05, alpha=0.80 * (1.0 - norm(t, 5.0, 6.0)))
    paste_centered(frame, GLOW_PURP, 780 - dx, 1280 + dy, scale=0.95, alpha=0.75 * norm(t, 2.0, 3.0) * (1.0 - norm(t, 5.0, 6.0)))
    paste_centered(frame, GLOW_GREEN, 540 + dx, 1040 + dy, scale=1.05, alpha=0.85 * norm(t, 5.0, 5.8))

    # 2. Top Single-Line Titles (y = 128)
    title_windows = [
        (0, 0.08, 2.25),
        (1, 2.15, 4.10),
        (2, 4.00, 5.25),
        (3, 5.15, DURATION + 0.1),
    ]
    for idx, t0, t1 in title_windows:
        if t0 <= t < t1:
            u_in = ease_out_expo(norm(t, t0, t0 + 0.42))
            u_out = ease_in_out_cubic(norm(t, t1 - 0.25, t1)) if t1 < 7.5 else 0.0
            a = u_in * (1.0 - u_out)
            ty = 128 + lerp(22, 0, u_in) + lerp(0, -18, u_out)
            paste_centered(frame, titles[idx], 540, ty, scale=lerp(0.94, 1.0, u_in), alpha=a)

    # 3. Phone transform
    u_enter = ease_out_expo(norm(t, 0.00, 0.55))
    cam_scale = lerp(0.86, 1.00, u_enter)
    phone_cx, phone_cy = 540.0, 1045.0 + lerp(120.0, 0.0, u_enter) + math.sin(t * 1.9) * 4.0 * u_enter
    phone_alpha = norm(t, 0.00, 0.25)

    # 4. Inside-Phone Screen
    scr = chat_shell.copy()

    # Smooth vertical scroll when structured plan streams in (5.20 -> 6.00s)
    count = int(total_chars * norm(t,5.25,15.8))
    rows = visible_rows(count)
    report_height = rows[-1][0]+78 if rows else 0
    scroll_y = -max(0, 1040 + report_height - 1410)


    # Beat 1: Reminder bubble (图1)
    u_rem = ease_out_back(norm(t, 0.28, 0.72), s=1.3)
    paste_centered(scr, history_user, 375, 355 + scroll_y)
    paste_centered(scr, remind_bub, 365, 645 + scroll_y + lerp(36, 0, u_rem), scale=lerp(0.92, 1.0, u_rem), alpha=norm(t, 0.28, 0.50))

    # Beat 3: User bubble (图3)
    if t >= 4.02:
        u_ub = ease_out_back(norm(t, 4.02, 4.35), s=1.35)
        paste_centered(scr, user_bub, 375, 985 + scroll_y + lerp(32, 0, u_ub), scale=lerp(0.92, 1.0, u_ub), alpha=norm(t, 4.02, 4.18))

    # Beat 3: Thinking bubble
    draw_thinking_bubble(scr, t, 1110 + scroll_y)

    if rows:
        x,y=125,1040+scroll_y
        d=ImageDraw.Draw(scr)
        d.rounded_rectangle((x,y,704,y+report_height),18,fill='white')
        scr.alpha_composite(report_avatar,(35,y+4))
        for offset,txt,font,color in rows:
            d.text((x+23,y+offset+17),txt,font=font,fill=color)
    # Keep top navigation header pinned above scrolled messages
    scr.alpha_composite(chat_shell.crop((0, 0, 740, 198)), (0, 0))

    # Beat 2: Voice Input Panel (图2)
    draw_text_panel(scr, t)

    scr.putalpha(SCREEN_MASK)
    phone_unit = Image.new('RGBA', (784, 1584), (0, 0, 0, 0))
    phone_unit.alpha_composite(scr, (22, 22))
    phone_unit.alpha_composite(phone_shell, (0, 0))

    paste_centered(frame, PHONE_SHADOW, phone_cx, phone_cy + 26, scale=cam_scale * 0.99, alpha=phone_alpha * 0.85)
    paste_centered(frame, phone_unit, phone_cx, phone_cy, scale=cam_scale, alpha=phone_alpha)

    # Touch cursor & ripple on Send button (sx=656, sy=1237)
    s_fx = phone_cx + (656.0 - 370.0) * cam_scale
    s_fy = phone_cy + (1427.0 - 770.0) * cam_scale
    if 3.40 <= t < 4.12:
        u_mv = ease_out_expo(norm(t, 3.40, 3.80))
        paste_centered(frame, cursor_img, lerp(s_fx + 140, s_fx, u_mv), lerp(s_fy + 160, s_fy, u_mv),
                       scale=0.88 * tap_bounce(t, 3.85, dur=0.22, depth=0.20),
                       alpha=norm(t, 3.40, 3.55) * (1.0 - norm(t, 3.94, 4.10)))
    draw_ripples(frame, s_fx, s_fy, t, 3.85, color1=(239, 68, 68), color2=(255, 255, 255), max_r=150)

    # Bottom progress bar
    bar_w = int(320 * (t / DURATION))
    if bar_w > 2:
        bd = ImageDraw.Draw(frame)
        x0 = (W - 320) // 2
        bd.rounded_rectangle([x0, 1892, x0 + 320, 1899], radius=4, fill=(203, 213, 225, 130))
        col = (37, 99, 235, 215) if t < 2.2 else ((124, 58, 237, 220) if t < 4.1 else ((14, 165, 233, 220) if t < 5.2 else (16, 185, 129, 225)))
        bd.rounded_rectangle([x0, 1892, x0 + max(8, bar_w), 1899], radius=4, fill=col)

    return frame.convert('RGB')

def main():
    build_audio()
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ff, '-y', '-f', 'rawvideo', '-vcodec', 'rawvideo',
        '-s', f'{W}x{H}', '-pix_fmt', 'rgb24', '-r', str(FPS), '-i', '-',
        '-i', str(WAV_PATH),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '16',
        '-pix_fmt', 'yuv420p', '-profile:v', 'high', '-level:v', '4.2',
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest',
        str(OUT_MP4)
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for i in range(N_FRAMES):
        rgb = render_frame(i)

        proc.stdin.write(rgb.tobytes())
        if (i + 1) % 90 == 0:
            print(f'Rendered {i + 1}/{N_FRAMES} frames...')
    proc.stdin.close()
    rc = proc.wait()
    if rc != 0:
        raise RuntimeError(proc.stderr.read().decode('utf-8', errors='replace'))
    print('Done! Saved:', OUT_MP4, 'size:', OUT_MP4.stat().st_size, 'bytes')

if __name__ == '__main__':
    main()
