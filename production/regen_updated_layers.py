import subprocess, tempfile, base64
from pathlib import Path

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ASSETS = (Path(__file__).resolve().parent / 'assets')
LAYERS = (Path(__file__).resolve().parent / 'layers')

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

def render_html(out_path, w, h, body_html, extra_css=''):
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{FONT_CSS}
{extra_css}
</style></head><body>{body_html}</body></html>"""
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / 'page.html'
        hp.write_text(html, encoding='utf-8')
        subprocess.run([
            CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
            '--default-background-color=00000000',
            f'--window-size={w},{h}', '--hide-scrollbars',
            f'--screenshot={out_path}',
            'file:///' + str(hp).replace('\\', '/')
        ], check=True, capture_output=True)
        print(f'Rendered {out_path.name} ({w}x{h})')

# 1. Updated 图3 row (1024x173) with exact requested subtitle + single-line ellipsis
render_html(ASSETS / 'assistant_row.png', 1024, 173, f"""
<div class="row">
  <img class="av" src="{AVATAR_URI}" />
  <div class="mid">
    <div class="top-line">
      <span class="name">出差助手</span>
      <span class="badge">机器人</span>
    </div>
    <div class="sub">您好！我是出差小助手，帮助出差人员通过自然语言快速记录当天的工作内容，结构化提取信息。</div>
  </div>
  <div class="tm">10:00</div>
</div>
""", """
.row {
  width: 1024px; height: 173px; background: #FFFFFF;
  padding: 0 40px 0 48px;
  display: flex; align-items: center; gap: 34px;
}
.av { width: 118px; height: 118px; object-fit: contain; flex-shrink: 0; }
.mid { flex: 1; min-width: 0; display: flex; flex-direction: column; gap: 14px; }
.top-line { display: flex; align-items: center; gap: 16px; }
.name { font-size: 42px; font-weight: 500; color: #111827; letter-spacing: 0.3px; }
.badge {
  font-size: 27px; font-weight: 500; color: #C59F4E;
  background: #FDF4D7; padding: 4px 16px; border-radius: 8px;
}
.sub {
  font-size: 32px; color: #9CA3AF; font-weight: 400;
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.tm {
  font-size: 29px; color: #9CA3AF; font-weight: 400;
  align-self: flex-start; margin-top: 28px; flex-shrink: 0;
}
""")

ROW_URI = b64_img(ASSETS / 'assistant_row.png')

# 2. Hero Card wrapping updated assistant_row.png (960x210)
render_html(LAYERS / 'card_assistant_hero.png', 960, 210, f"""
<div class="card-wrap">
  <img src="{ROW_URI}" />
</div>
""", """
.card-wrap {
  width: 960px; height: 210px; border-radius: 34px;
  background: #FFFFFF;
  border: 3px solid rgba(59, 130, 246, 0.25);
  box-shadow: inset 0 0 0 1px rgba(255,255,255,0.9);
  display: flex; align-items: center; justify-content: center;
  overflow: hidden; padding: 10px 18px;
}
.card-wrap img { width: 100%; height: auto; display: block; border-radius: 20px; }
""")

# 3. Updated screen_chat_base.png (740x1540) matching 图1's clean header, timestamp, and bottom bar
render_html(LAYERS / 'screen_chat_base.png', 740, 1540, """
<div class="chat-screen">
  <div style="position:absolute;top:24px;left:36px;right:36px;height:48px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;z-index:20;">
    <div style="font-size:24px;font-weight:700;color:#111827;letter-spacing:0.5px;">10:00</div>
    <div style="display:flex;align-items:center;gap:10px;">
      <svg width="26" height="17" viewBox="0 0 28 18" fill="#111827">
        <rect x="0" y="11" width="4" height="6" rx="1"/>
        <rect x="6" y="8" width="4" height="9" rx="1"/>
        <rect x="12" y="4" width="4" height="13" rx="1"/>
        <rect x="18" y="0" width="4" height="17" rx="1" opacity="0.35"/>
      </svg>
      <svg width="22" height="17" viewBox="0 0 24 18" fill="none" stroke="#111827" stroke-width="2.2" stroke-linecap="round">
        <path d="M2 6C7.5 1.5 16.5 1.5 22 6"/>
        <path d="M5.5 10C9 7 15 7 18.5 10"/>
        <circle cx="12" cy="14.5" r="1.6" fill="#111827" stroke="none"/>
      </svg>
      <div style="width:36px;height:19px;border-radius:6px;background:#111827;color:#FFFFFF;font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;">77</div>
    </div>
  </div>
  <div class="chat-header">
    <div class="back-btn">
      <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
        <path d="M15 18l-6-6 6-6"/>
      </svg>
    </div>
    <div class="cname">出差助手</div>
    <div class="more-dots">···</div>
  </div>
  <div class="chat-ts">2026年11月15日 10:00</div>
  <div class="chat-space"></div>
  <div class="input-bar">
    <!-- Voice icon -->
    <div class="round-ico">
      <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2" stroke-linecap="round">
        <circle cx="12" cy="12" r="10"/>
        <path d="M9.5 9.5a3.5 3.5 0 010 5M12.5 8a5.5 5.5 0 010 8M7 11.5v1"/>
      </svg>
    </div>
    <div class="input-pill"></div>
    <!-- Emoji icon -->
    <div class="round-ico">
      <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="1.9">
        <circle cx="12" cy="12" r="10"/>
        <circle cx="9" cy="10" r="1.1" fill="#1E293B"/>
        <circle cx="15" cy="10" r="1.1" fill="#1E293B"/>
        <path d="M8.5 14.5c1 1.5 2.2 2 3.5 2s2.5-.5 3.5-2" stroke-linecap="round"/>
      </svg>
    </div>
    <!-- Plus icon -->
    <div class="round-ico">
      <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="1.9" stroke-linecap="round">
        <circle cx="12" cy="12" r="10"/>
        <path d="M12 8v8M8 12h8"/>
      </svg>
    </div>
  </div>
</div>
""", """
.chat-screen {
  position: relative; width: 740px; height: 1540px; border-radius: 82px; overflow: hidden;
  background: #EDEDED;
  display: flex; flex-direction: column;
}
.chat-header {
  height: 196px; background: #F5F5F5;
  border-bottom: 1px solid #E5E7EB;
  padding: 112px 40px 18px;
  display: flex; align-items: center; justify-content: space-between;
}
.back-btn { width: 64px; display: flex; align-items: center; }
.cname { font-size: 33px; font-weight: 600; color: #111827; letter-spacing: 0.5px; }
.more-dots { width: 64px; text-align: right; font-size: 28px; font-weight: 700; color: #1E293B; letter-spacing: 2px; }
.chat-ts {
  text-align: center; margin-top: 34px; font-size: 22px; color: #9CA3AF; font-weight: 400;
}
.chat-space { flex: 1; }
.input-bar {
  height: 168px; background: #F7F7F7; border-top: 1px solid #E5E7EB;
  padding: 18px 26px 66px; display: flex; align-items: center; gap: 16px;
}
.round-ico { display: flex; align-items: center; justify-content: center; flex-shrink: 0; }
.input-pill {
  flex: 1; height: 64px; border-radius: 14px; background: #FFFFFF;
}
""")

# 4. Updated chat_bubble_1.png (680x560) matching 图1 upper half verbatim!
render_html(LAYERS / 'chat_bubble_1.png', 680, 560, f"""
<div class="row">
  <div class="av-box"><img src="{AVATAR_URI}" /></div>
  <div class="bubble">
    <p>您好！我是出差小助手，帮助出差人员通过自然语言快速记录当天的工作内容，结构化提取信息。</p>
    <p>请简要描述今日出差情况，包括时间、地点、项目名称、工作内容、项目风险、商机与待办事项等。</p>
    <p>如未提供时间，默认记录为今天。</p>
    <p>(语音请先转换成文字发送)</p>
  </div>
</div>
""", """
.row { width: 680px; height: 560px; padding: 14px 12px; display: flex; align-items: flex-start; gap: 18px; }
.av-box {
  width: 82px; height: 82px; border-radius: 16px; background: #FFFFFF;
  box-shadow: 0 6px 16px rgba(15,23,42,0.06);
  display: flex; align-items: center; justify-content: center; padding: 8px; flex-shrink: 0;
}
.av-box img { width: 68px; height: 68px; object-fit: contain; }
.bubble {
  flex: 1; background: #FFFFFF; border-radius: 16px;
  padding: 26px 28px;
  box-shadow: 0 14px 32px rgba(15,23,42,0.06);
  font-size: 26px; line-height: 1.56; color: #111827; font-weight: 400;
}
.bubble p { margin: 0; }
""")

print("Regenerated updated layers!")
