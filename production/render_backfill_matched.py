from pathlib import Path
from render_video3 import *
import render_trip_backfill as content

DURATION=13
layers=Path(__file__).parent/'layers_backfill'
titles=[load_img(layers/f'title_{i}.png') for i in (1,2,3)]
user=load_img(layers/'user_bubble.png')
rows=content.rows
total=sum(len(row[0]) for row in rows)
avatar=avatar_img.resize((64,64),Image.Resampling.LANCZOS)
def render_frame(frame_idx):
    t = frame_idx / FPS
    frame = STUDIO_BG.copy()

    # 1. Ambient drifting orbs
    dx, dy = math.sin(t * 1.1) * 40, math.cos(t * 0.9) * 30
    paste_centered(frame, GLOW_BLUE, 300 + dx, 600 - dy, scale=1.05, alpha=0.80 * (1.0 - norm(t, 5.0, 6.0)))
    paste_centered(frame, GLOW_PURP, 780 - dx, 1280 + dy, scale=0.95, alpha=0.75 * norm(t, 2.0, 3.0) * (1.0 - norm(t, 5.0, 6.0)))
    paste_centered(frame, GLOW_GREEN, 540 + dx, 1040 + dy, scale=1.05, alpha=0.85 * norm(t, 5.0, 5.8))

    # 2. Top Single-Line Titles (y = 128)
    title_windows = [(0,.08,2.84),(1,2.75,3.95),(2,3.86,13.2)]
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


    enter=ease_out_back(norm(t,.28,.62),s=1.35)
    paste_centered(scr,user,375,465+lerp(32,0,enter),scale=lerp(.92,1,enter),alpha=norm(t,.28,.5))
    draw_thinking_bubble(scr,t-2.80+4.22,625)
    if t>=3.85:
        count=int(norm(t,3.85,9.6)*total)
        y=615
        fragments=[]
        for s,n,bold,c,gap in rows:
            if count<=0: break
            fragments.append((s[:count],n,bold,c,y))
            y+=n+gap+5
            count-=len(s)
        d=ImageDraw.Draw(scr)
        d.rounded_rectangle((37,586,115,664),16,fill='white')
        scr.alpha_composite(avatar,(44,593))
        d.rounded_rectangle((131,586,690,y+18),18,fill='white')
        for s,n,bold,c,py in fragments:
            color='#1d4ed8' if c==content.ACCENT else '#64748b' if c==content.MUTE else '#111827'
            d.text((155,py),s,font=content.font(n,bold),anchor='lt',fill=color)
    scr.putalpha(SCREEN_MASK)
    phone_unit = Image.new('RGBA', (784, 1584), (0, 0, 0, 0))
    phone_unit.alpha_composite(scr, (22, 22))
    phone_unit.alpha_composite(phone_shell, (0, 0))

    paste_centered(frame, PHONE_SHADOW, phone_cx, phone_cy + 26, scale=cam_scale * 0.99, alpha=phone_alpha * 0.85)
    paste_centered(frame, phone_unit, phone_cx, phone_cy, scale=cam_scale, alpha=phone_alpha)

    # Bottom progress bar
    bar_w = int(320 * (t / DURATION))
    if bar_w > 2:
        bd = ImageDraw.Draw(frame)
        x0 = (W - 320) // 2
        bd.rounded_rectangle([x0, 1892, x0 + 320, 1899], radius=4, fill=(203, 213, 225, 130))
        col = (37, 99, 235, 215) if t < 2.2 else ((124, 58, 237, 220) if t < 4.1 else ((14, 165, 233, 220) if t < 5.2 else (16, 185, 129, 225)))
        bd.rounded_rectangle([x0, 1892, x0 + max(8, bar_w), 1899], radius=4, fill=col)

    return frame.convert('RGB')


if __name__=='__main__':
    out=content.OUT
    temp=out.with_suffix('.rendering.mp4')
    cmd=[imageio_ffmpeg.get_ffmpeg_exe(),'-v','error','-y','-f','rawvideo','-s','1080x1920','-pix_fmt','rgb24','-r','60','-i','-','-i',str(out),'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p','-c:a','copy','-movflags','+faststart',str(temp)]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for i in range(DURATION*FPS):
            proc.stdin.write(render_frame(i).tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError('Encoding failed')
    temp.replace(out)
