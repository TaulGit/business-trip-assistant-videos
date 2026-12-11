import subprocess, tempfile, base64
from pathlib import Path

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ASSETS = (Path(__file__).resolve().parent / 'assets')
LAYERS = (Path(__file__).resolve().parent / 'layers_v2')
LAYERS.mkdir(parents=True, exist_ok=True)

def b64_img(path):
    return 'data:image/png;base64,' + base64.b64encode(Path(path).read_bytes()).decode('ascii')

AVATAR_URI = b64_img(ASSETS / 'assistant_avatar.png')

FONT_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: transparent;
    font-family: "Noto Sans SC", "Microsoft YaHei UI", "Segoe UI Variable", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }
"""

def render_html(name, w, h, body_html, extra_css=''):
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{FONT_CSS}
{extra_css}
</style></head><body>{body_html}</body></html>"""
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / f'{name}.html'
        hp.write_text(html, encoding='utf-8')
        out = LAYERS / f'{name}.png'
        subprocess.run([
            CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
            '--default-background-color=00000000',
            f'--window-size={w},{h}', '--hide-scrollbars',
            f'--screenshot={out}',
            'file:///' + str(hp).replace('\\', '/')
        ], check=True, capture_output=True)
        print(f'Rendered {name}.png ({w}x{h})')

# 1. Single-line titles (1000x116)
def render_title(name, text, dot_color):
    render_html(name, 1000, 116, f"""
    <div class="wrap"><div class="pill"><span class="dot" style="background:{dot_color}"></span><span class="txt">{text}</span></div></div>
    """, """
    .wrap { width: 1000px; height: 116px; display: flex; align-items: center; justify-content: center; }
    .pill {
      display: inline-flex; align-items: center; gap: 16px;
      padding: 16px 36px; border-radius: 999px;
      background: rgba(255,255,255,0.92);
      border: 1.5px solid rgba(255,255,255,0.95);
      box-shadow: 0 10px 28px rgba(15,23,42,0.08);
    }
    .dot { width: 14px; height: 14px; border-radius: 50%; flex-shrink: 0; }
    .txt { font-size: 48px; font-weight: 800; color: #0F172A; letter-spacing: 0.5px; white-space: nowrap; }
    """)

render_title('title_1', '出差前提计划 · 助手主动提醒', '#2563EB')
render_title('title_2', '语音输入 · 一句话描述行程', '#7C3AED')
render_title('title_3', 'AI 理解中 · 自动拆解行程', '#0EA5E9')
render_title('title_4', '自动结构化 · 一键生成计划表', '#10B981')

# 2. Chat shell (740x1540)
render_html('chat_shell', 740, 1540, """
<div class="chat-screen">
  <div style="position:absolute;top:24px;left:36px;right:36px;height:48px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;z-index:20;">
    <div style="font-size:24px;font-weight:700;color:#111827;">10:24</div>
    <div style="display:flex;align-items:center;gap:10px;">
      <svg width="26" height="17" viewBox="0 0 28 18" fill="#111827">
        <rect x="0" y="11" width="4" height="6" rx="1"/><rect x="6" y="8" width="4" height="9" rx="1"/>
        <rect x="12" y="4" width="4" height="13" rx="1"/><rect x="18" y="0" width="4" height="17" rx="1" opacity="0.35"/>
      </svg>
      <svg width="22" height="17" viewBox="0 0 24 18" fill="none" stroke="#111827" stroke-width="2.2" stroke-linecap="round">
        <path d="M2 6C7.5 1.5 16.5 1.5 22 6"/><path d="M5.5 10C9 7 15 7 18.5 10"/>
        <circle cx="12" cy="14.5" r="1.6" fill="#111827" stroke="none"/>
      </svg>
      <div style="width:36px;height:19px;border-radius:6px;background:#111827;color:#FFFFFF;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;">72</div>
    </div>
  </div>
  <div class="chat-header">
    <div class="back-btn"><svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M15 18l-6-6 6-6"/></svg></div>
    <div class="cname">出差助手</div>
    <div class="more-dots">···</div>
  </div>
  <div class="chat-ts">10:24</div>
</div>
""", """
.chat-screen { position: relative; width: 740px; height: 1540px; border-radius: 82px; overflow: hidden; background: #EDEDED; display: flex; flex-direction: column; }
.chat-header { height: 196px; background: #F5F5F5; border-bottom: 1px solid #E5E7EB; padding: 112px 40px 18px; display: flex; align-items: center; justify-content: space-between; }
.back-btn { width: 64px; display: flex; align-items: center; }
.cname { font-size: 33px; font-weight: 600; color: #111827; }
.more-dots { width: 64px; text-align: right; font-size: 28px; font-weight: 700; color: #1E293B; letter-spacing: 2px; }
.chat-ts { text-align: center; margin-top: 26px; font-size: 22px; color: #9CA3AF; }
""")

# 3. Reminder bubble (图1, 680x540)
render_html('remind_bubble', 680, 540, f"""
<div class="row">
  <div class="av-box"><img src="{AVATAR_URI}" /></div>
  <div class="bubble">
    <p>【🕒 出差计划填写提醒】你好 👋，我是你的出差助手途途，请问你下周的出差行程定了吗？定好请直接发消息告诉我哦～ 没有出差计划也请回我一句「无出差计划」🙋，这样我就不再二次打扰你啦～</p>
    <p class="ps">PS：行程直接告诉我，我会顺便帮你填写进出差计划表，就不需要你亲自填写啦！</p>
  </div>
</div>
""", """
.row { width: 680px; height: 540px; padding: 12px; display: flex; align-items: flex-start; gap: 16px; }
.av-box { width: 78px; height: 78px; border-radius: 16px; background: #FFFFFF; box-shadow: 0 6px 16px rgba(15,23,42,0.06); display: flex; align-items: center; justify-content: center; padding: 8px; flex-shrink: 0; }
.av-box img { width: 64px; height: 64px; object-fit: contain; }
.bubble { flex: 1; background: #FFFFFF; border-radius: 18px; padding: 24px 26px; box-shadow: 0 14px 30px rgba(15,23,42,0.06); font-size: 26.5px; line-height: 1.5; color: #111827; }
.ps { margin-top: 8px; color: #334155; }
""")

# 4. User message bubble (图3, 660x196)
render_html('user_bubble', 660, 196, """
<div class="u-row">
  <div class="u-bub">下周二到周四出差xx市，主要沟通目前xx项目xx平台xxx相关事宜</div>
  <div class="u-av">我</div>
</div>
""", """
.u-row { width: 660px; height: 196px; padding: 10px 12px; display: flex; align-items: flex-start; justify-content: flex-end; gap: 14px; }
.u-bub { max-width: 536px; background: #A9D0F5; color: #0F172A; font-size: 31px; line-height: 1.42; padding: 18px 22px; border-radius: 16px; box-shadow: 0 8px 20px rgba(15,23,42,0.06); }
.u-av { width: 74px; height: 74px; border-radius: 16px; background: linear-gradient(135deg,#334155,#1E293B); color:#fff; font-size:30px; font-weight:700; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
""")

# 5. Structured Plan Card (图4, 680x1120)
render_html('struct_card', 680, 1120, f"""
<div class="row">
  <div class="av-box"><img src="{AVATAR_URI}" /></div>
  <div class="card">
    <div class="hdr">根据您提供的信息，我已保存出差计划：</div>
    <div class="day">
      <div class="d-title">2026-11-17（周二）xx市</div>
      <div class="d-line">· 记录ID：<span>plan_20261117143324_90694b</span></div>
      <div class="d-line">· 出差城市：xx市</div>
      <div class="d-line">· 工作内容：出差xx市，主要沟通目前xx项目xx平台xxx相关事宜</div>
    </div>
    <div class="day">
      <div class="d-title">2026-11-18（周三）xx市</div>
      <div class="d-line">· 记录ID：<span>plan_20261118143324_4801b4</span></div>
      <div class="d-line">· 出差城市：xx市</div>
      <div class="d-line">· 工作内容：出差xx市，主要沟通目前xx项目xx平台xxx相关事宜</div>
    </div>
    <div class="day">
      <div class="d-title">2026-11-19（周四）xx市</div>
      <div class="d-line">· 记录ID：<span>plan_20261119143324_fb6c98</span></div>
      <div class="d-line">· 出差城市：xx市</div>
      <div class="d-line">· 工作内容：出差xx市，主要沟通目前xx项目xx平台xxx相关事宜</div>
    </div>
    <div class="foot"><span>✓ 已自动同步至出差计划表</span><span class="ai-tag">以上内容由AI生成</span></div>
  </div>
</div>
""", """
.row { width: 680px; height: 1120px; padding: 12px; display: flex; align-items: flex-start; gap: 16px; }
.av-box { width: 78px; height: 78px; border-radius: 16px; background: #FFFFFF; box-shadow: 0 6px 16px rgba(15,23,42,0.06); display: flex; align-items: center; justify-content: center; padding: 8px; flex-shrink: 0; }
.av-box img { width: 64px; height: 64px; object-fit: contain; }
.card { flex: 1; background: #FFFFFF; border-radius: 18px; padding: 22px 24px; box-shadow: 0 14px 32px rgba(15,23,42,0.07); display: flex; flex-direction: column; gap: 14px; }
.hdr { font-size: 28px; font-weight: 700; color: #0F172A; }
.day { background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 12px; padding: 13px 16px; display: flex; flex-direction: column; gap: 6px; }
.d-title { font-size: 27.5px; font-weight: 700; color: #1D4ED8; margin-bottom: 2px; }
.d-line { font-size: 25px; line-height: 1.4; color: #334155; }
.d-line span { font-family: Consolas, monospace; font-size: 21.5px; color: #64748B; }
.foot { display: flex; align-items: center; justify-content: space-between; padding-top: 4px; font-size: 22px; color: #059669; font-weight: 600; }
.ai-tag { color: #94A3B8; font-weight: 400; font-size: 19px; }
""")

print("Video 2 layers generated!")
