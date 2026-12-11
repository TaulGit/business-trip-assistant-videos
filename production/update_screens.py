import os, subprocess, tempfile, base64
from pathlib import Path

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ASSETS = (Path(__file__).resolve().parent / 'assets')
LAYERS = (Path(__file__).resolve().parent / 'layers')
LAYERS.mkdir(parents=True, exist_ok=True)

def b64_img(path):
    data = Path(path).read_bytes()
    return 'data:image/png;base64,' + base64.b64encode(data).decode('ascii')

AVATAR_URI = b64_img(ASSETS / 'assistant_avatar.png')
ROW_URI = b64_img(ASSETS / 'assistant_row.png')

FONT_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: transparent;
    font-family: "Noto Sans SC", "Microsoft YaHei UI", "Segoe UI Variable", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }
"""

def status_bar_html(color='#111827', bat_bg='#111827', bat_fg='#FFFFFF'):
    return f"""
    <div style="position:absolute;top:24px;left:36px;right:36px;height:48px;display:flex;align-items:center;justify-content:space-between;padding:0 14px;z-index:20;">
      <div style="font-size:24px;font-weight:700;color:{color};letter-spacing:0.5px;">10:00</div>
      <div style="display:flex;align-items:center;gap:10px;">
        <svg width="26" height="17" viewBox="0 0 28 18" fill="{color}">
          <rect x="0" y="11" width="4" height="6" rx="1"/>
          <rect x="6" y="8" width="4" height="9" rx="1"/>
          <rect x="12" y="4" width="4" height="13" rx="1"/>
          <rect x="18" y="0" width="4" height="17" rx="1" opacity="0.35"/>
        </svg>
        <svg width="22" height="17" viewBox="0 0 24 18" fill="none" stroke="{color}" stroke-width="2.2" stroke-linecap="round">
          <path d="M2 6C7.5 1.5 16.5 1.5 22 6"/>
          <path d="M5.5 10C9 7 15 7 18.5 10"/>
          <circle cx="12" cy="14.5" r="1.6" fill="{color}" stroke="none"/>
        </svg>
        <div style="width:36px;height:19px;border-radius:6px;background:{bat_bg};color:{bat_fg};font-size:13px;font-weight:700;display:flex;align-items:center;justify-content:center;">80</div>
      </div>
    </div>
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

# 1. Phone Bezel Frame (820x1620) - clean bezel + Dynamic Island + home indicator
render_html('phone_shell', 820, 1620, """
<div class="phone-wrap">
  <div class="outer-frame"></div>
  <div class="inner-rim"></div>
  <div class="island"><div class="lens"></div></div>
  <div class="home-indicator"></div>
  <div class="glass-sheen"></div>
</div>
""", """
.phone-wrap { position: relative; width: 820px; height: 1620px; }
.outer-frame {
  position: absolute; inset: 0; border-radius: 118px;
  border: 14px solid #1E2430;
  box-shadow: inset 0 0 0 3px rgba(255,255,255,0.22), inset 0 0 0 6px rgba(15,23,42,0.5);
}
.inner-rim {
  position: absolute; inset: 14px; border-radius: 104px;
  border: 26px solid #0B0F17;
  box-shadow: inset 0 0 0 2px rgba(255,255,255,0.08);
}
.island {
  position: absolute; top: 60px; left: 50%; transform: translateX(-50%);
  width: 196px; height: 48px; border-radius: 26px; background: #090C12;
  display: flex; align-items: center; justify-content: flex-end; padding-right: 16px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.25);
}
.lens {
  width: 18px; height: 18px; border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #3B82F6 0%, #1E293B 45%, #020617 100%);
  border: 2px solid #1E293B;
}
.home-indicator {
  position: absolute; bottom: 54px; left: 50%; transform: translateX(-50%);
  width: 240px; height: 9px; border-radius: 6px; background: rgba(15, 23, 42, 0.25);
}
.glass-sheen {
  position: absolute; inset: 40px; border-radius: 82px;
  border: 1.5px solid rgba(255,255,255,0.45);
}
""")

# 2. Screen Home (740x1540)
widget_html = f'<div class="screen">{status_bar_html("#111827", "#111827", "#FFFFFF")}' + """
  <div class="bg-orb orb1"></div>
  <div class="bg-orb orb2"></div>
  <div class="widgets">
    <div class="widget w-left">
      <div class="w-tag">TODAY</div>
      <div class="w-big">11月15日</div>
      <div class="w-sub">出差行程 · 待记录</div>
    </div>
    <div class="widget w-right">
      <div class="w-tag">WORKFLOW</div>
      <div class="w-line"><span class="dot red"></span>方案沟通</div>
      <div class="w-line"><span class="dot blue"></span>出差日报</div>
      <div class="w-line"><span class="dot amber"></span>商机跟进</div>
    </div>
  </div>
  <div class="app-grid">
"""
app_items = [
    ('#FFE4E6', '#FB7185', '日程'),
    ('#E0E7FF', '#6366F1', '邮件'),
    ('#DBEAFE', '#3B82F6', '云文档'),
    ('#DCFCE7', '#10B981', '打卡'),
    None,
    ('#FEF3C7', '#F59E0B', '差旅'),
    ('#F3E8FF', '#A855F7', '审批'),
    ('#E0F2FE', '#0EA5E9', '会议'),
    ('#FCE7F3', '#EC4899', '报销'),
]
for it in app_items:
    if it is None:
        widget_html += '<div class="app-slot hero-slot"><div class="app-tile ghost"></div><div class="app-lbl hero-lbl">HIKLINK</div></div>'
    else:
        c1, c2, lbl = it
        widget_html += f'<div class="app-slot muted"><div class="app-tile" style="background:linear-gradient(145deg,{c1},{c2})"><div class="mini-shape"></div></div><div class="app-lbl">{lbl}</div></div>'

widget_html += """
  </div>
  <div class="dock">
    <div class="dock-tile" style="background:linear-gradient(145deg,#DBEAFE,#3B82F6)"></div>
    <div class="dock-tile" style="background:linear-gradient(145deg,#DCFCE7,#22C55E)"></div>
    <div class="dock-tile" style="background:linear-gradient(145deg,#E0E7FF,#6366F1)"></div>
    <div class="dock-tile" style="background:linear-gradient(145deg,#F1F5F9,#94A3B8)"></div>
  </div>
</div>
"""

render_html('screen_home', 740, 1540, widget_html, """
.screen {
  position: relative; width: 740px; height: 1540px; border-radius: 82px; overflow: hidden;
  background: linear-gradient(165deg, #F3F5FA 0%, #E7ECF6 48%, #DCE5F4 100%);
  padding: 135px 46px 70px; display: flex; flex-direction: column; justify-content: space-between;
}
.bg-orb { position: absolute; border-radius: 50%; filter: blur(60px); opacity: 0.55; }
.orb1 { width: 420px; height: 420px; background: #FECDD3; top: -80px; right: -100px; }
.orb2 { width: 460px; height: 460px; background: #BFDBFE; bottom: 120px; left: -120px; }
.widgets { position: relative; z-index: 2; display: flex; gap: 24px; }
.widget {
  flex: 1; height: 220px; border-radius: 42px;
  background: rgba(255,255,255,0.68);
  border: 1.5px solid rgba(255,255,255,0.85);
  box-shadow: 0 18px 40px rgba(15,23,42,0.06);
  padding: 28px; display: flex; flex-direction: column; justify-content: center; gap: 10px;
}
.w-tag { font-size: 16px; font-weight: 700; letter-spacing: 1.5px; color: #64748B; }
.w-big { font-size: 38px; font-weight: 800; color: #0F172A; }
.w-sub { font-size: 20px; color: #475569; font-weight: 500; }
.w-line { font-size: 21px; font-weight: 600; color: #334155; display: flex; align-items: center; gap: 10px; }
.dot { width: 10px; height: 10px; border-radius: 50%; }
.dot.red { background: #EF4444; } .dot.blue { background: #3B82F6; } .dot.amber { background: #F59E0B; }

.app-grid {
  position: relative; z-index: 2;
  display: grid; grid-template-columns: repeat(3, 1fr); gap: 46px 36px;
  padding: 20px 10px;
}
.app-slot { display: flex; flex-direction: column; align-items: center; gap: 14px; }
.app-slot.muted { opacity: 0.42; filter: blur(0.6px); }
.app-tile {
  width: 148px; height: 148px; border-radius: 34px;
  box-shadow: 0 14px 30px rgba(15,23,42,0.09);
  display: flex; align-items: center; justify-content: center;
}
.app-tile.ghost { background: transparent; box-shadow: none; }
.mini-shape { width: 64px; height: 64px; border-radius: 18px; background: rgba(255,255,255,0.45); }
.app-lbl { font-size: 22px; font-weight: 600; color: #334155; }
.hero-lbl { opacity: 0; }
.dock {
  position: relative; z-index: 2; height: 168px; border-radius: 48px;
  background: rgba(255,255,255,0.58); border: 1.5px solid rgba(255,255,255,0.8);
  display: flex; align-items: center; justify-content: space-around; padding: 0 26px;
  opacity: 0.6;
}
.dock-tile { width: 112px; height: 112px; border-radius: 28px; opacity: 0.72; }
""")

# 3. Screen HIKLINK Message List (740x1540) - white status bar on crimson header!
def skel_row(color, w1, w2, time_str):
    return f"""
    <div class="msg-row muted-row">
      <div class="av" style="background:{color}"></div>
      <div class="meta">
        <div class="bar b1" style="width:{w1}px"></div>
        <div class="bar b2" style="width:{w2}px"></div>
      </div>
      <div class="tm">{time_str}</div>
    </div>
    """

rows_top = (
    skel_row('linear-gradient(135deg,#E2E8F0,#CBD5E1)', 210, 320, '21:25') +
    skel_row('linear-gradient(135deg,#DBEAFE,#93C5FD)', 160, 260, '17:41') +
    skel_row('linear-gradient(135deg,#FEE2E2,#FCA5A5)', 230, 200, '17:37')
)
rows_bot = (
    skel_row('linear-gradient(135deg,#FEF3C7,#FCD34D)', 240, 290, '16:05') +
    skel_row('linear-gradient(135deg,#DCFCE7,#86EFAC)', 190, 310, '15:10') +
    skel_row('linear-gradient(135deg,#E0E7FF,#A5B4FC)', 220, 250, '09:58')
)

render_html('screen_hiklink_list', 740, 1540, f"""
<div class="msg-screen">
  {status_bar_html('#FFFFFF', '#FFFFFF', '#D91B2B')}
  <div class="red-header">
    <div class="hdr-row">
      <div class="hdr-spacer"></div>
      <div class="hdr-title">消息</div>
      <div class="hdr-actions">
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2">
          <circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4" stroke-linecap="round"/>
        </svg>
        <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.2">
          <path d="M12 5v14M5 12h14" stroke-linecap="round"/>
        </svg>
      </div>
    </div>
  </div>
  <div class="pc-banner">
    <svg width="26" height="22" viewBox="0 0 26 22" fill="none" stroke="#64748B" stroke-width="1.8">
      <rect x="2" y="2" width="22" height="14" rx="2"/><path d="M8 20h10M13 16v4"/>
    </svg>
    <span>电脑 HikLink 已登录，手机通知已开启</span>
  </div>
  <div class="list-body">
    {rows_top}
    <div class="hero-row-placeholder"></div>
    {rows_bot}
  </div>
  <div class="tab-bar">
    <div class="tab"><div class="ti"></div><span>工作台</span></div>
    <div class="tab active"><div class="ti red"></div><span>消息</span></div>
    <div class="tab"><div class="ti"></div><span>通讯录</span></div>
    <div class="tab"><div class="ti"></div><span>待办</span></div>
    <div class="tab"><div class="ti"></div><span>邮件</span></div>
  </div>
</div>
""", """
.msg-screen {
  position: relative; width: 740px; height: 1540px; border-radius: 82px; overflow: hidden;
  background: #FFFFFF; display: flex; flex-direction: column;
}
.red-header {
  height: 196px; background: linear-gradient(180deg, #E11D2E 0%, #D91B2B 100%);
  padding: 112px 34px 20px; display: flex; align-items: center;
}
.hdr-row { width: 100%; display: flex; align-items: center; justify-content: space-between; }
.hdr-spacer { width: 84px; }
.hdr-title { font-size: 36px; font-weight: 700; color: #FFFFFF; letter-spacing: 1px; }
.hdr-actions { width: 84px; display: flex; align-items: center; justify-content: flex-end; gap: 22px; }
.pc-banner {
  height: 76px; background: #F8FAFC; border-bottom: 1px solid #E2E8F0;
  padding: 0 36px; display: flex; align-items: center; gap: 18px;
  font-size: 23px; color: #64748B; font-weight: 500;
}
.list-body { flex: 1; padding: 8px 0; display: flex; flex-direction: column; }
.msg-row {
  height: 142px; padding: 0 32px; display: flex; align-items: center; gap: 24px;
  border-bottom: 1px solid #F1F5F9;
}
.muted-row { opacity: 0.45; }
.av { width: 92px; height: 92px; border-radius: 18px; flex-shrink: 0; }
.meta { flex: 1; display: flex; flex-direction: column; gap: 18px; }
.bar { height: 22px; border-radius: 11px; background: #E2E8F0; }
.bar.b2 { height: 17px; background: #F1F5F9; }
.tm { font-size: 20px; color: #94A3B8; align-self: flex-start; margin-top: 28px; }
.hero-row-placeholder { height: 146px; background: #F8FAFC; }
.tab-bar {
  height: 144px; background: #F8FAFC; border-top: 1px solid #E2E8F0;
  display: flex; align-items: flex-start; justify-content: space-around; padding: 18px 16px 0;
}
.tab { display: flex; flex-direction: column; align-items: center; gap: 8px; color: #64748B; font-size: 20px; }
.tab.active { color: #DC2626; font-weight: 600; }
.ti { width: 38px; height: 38px; border-radius: 10px; border: 2.5px solid #94A3B8; opacity: 0.65; }
.ti.red { background: #DC2626; border-color: #DC2626; opacity: 1; }
""")

# 4. Screen Chat Base (740x1540) - dark status bar + padded header
render_html('screen_chat_base', 740, 1540, f"""
<div class="chat-screen">
  {status_bar_html('#111827', '#111827', '#FFFFFF')}
  <div class="chat-header">
    <div class="back-btn">
      <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#1E293B" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round">
        <path d="M15 18l-6-6 6-6"/>
      </svg>
    </div>
    <div class="chat-title-group">
      <img class="mini-av" src="{AVATAR_URI}" />
      <span class="cname">出差助手</span>
      <span class="cbadge">机器人</span>
    </div>
    <div class="more-dots">···</div>
  </div>
  <div class="chat-ts">今天 10:00</div>
  <div class="chat-space"></div>
  <div class="input-bar">
    <div class="mic-btn">
      <svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#2563EB" stroke-width="2.2" stroke-linecap="round">
        <rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0014 0M12 18v3"/>
      </svg>
    </div>
    <div class="input-pill">用自然语言描述今日出差情况...</div>
    <div class="send-spark">✨</div>
  </div>
</div>
""", """
.chat-screen {
  position: relative; width: 740px; height: 1540px; border-radius: 82px; overflow: hidden;
  background: linear-gradient(180deg, #F3F6FB 0%, #EEF2F9 100%);
  display: flex; flex-direction: column;
}
.chat-header {
  height: 196px; background: rgba(255,255,255,0.94);
  border-bottom: 1px solid #E2E8F0;
  padding: 112px 40px 18px;
  display: flex; align-items: center; justify-content: space-between;
}
.back-btn { width: 64px; display: flex; align-items: center; }
.chat-title-group { display: flex; align-items: center; gap: 12px; }
.mini-av { width: 44px; height: 44px; object-fit: contain; }
.cname { font-size: 32px; font-weight: 700; color: #0F172A; }
.cbadge {
  font-size: 20px; font-weight: 600; color: #B48A3E;
  background: #FEF6D8; padding: 3px 12px; border-radius: 8px;
}
.more-dots { width: 64px; text-align: right; font-size: 28px; font-weight: 700; color: #334155; letter-spacing: 2px; }
.chat-ts {
  text-align: center; margin-top: 28px; font-size: 21px; color: #94A3B8; font-weight: 500;
}
.chat-space { flex: 1; }
.input-bar {
  height: 170px; background: #FFFFFF; border-top: 1px solid #E2E8F0;
  padding: 20px 32px 66px; display: flex; align-items: center; gap: 16px;
}
.mic-btn {
  width: 62px; height: 62px; border-radius: 50%; background: #EFF6FF;
  display: flex; align-items: center; justify-content: center;
}
.input-pill {
  flex: 1; height: 64px; border-radius: 32px; background: #F1F5F9;
  display: flex; align-items: center; padding: 0 24px;
  font-size: 23px; color: #64748B;
}
.send-spark {
  width: 62px; height: 62px; border-radius: 50%;
  background: linear-gradient(135deg, #2563EB, #3B82F6);
  color: #fff; font-size: 28px; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 8px 20px rgba(37,99,235,0.28);
}
""")
print("Updated phone_shell, screen_home, screen_hiklink_list, screen_chat_base!")
