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
ICON_URI = b64_img(ASSETS / 'hiklink_icon.png')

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

# 1. Phone Bezel Frame (820x1620), inner screen viewport: x=40..780 (740w), y=40..1580 (1540h), radius 92px
# Note: using CSS mask / hole so the screen area inside is 100% transparent, while Dynamic Island & top status bar sit ON TOP!
render_html('phone_shell', 820, 1620, """
<div class="phone-wrap">
  <div class="outer-frame"></div>
  <div class="inner-rim"></div>
  <!-- Status bar & Dynamic Island overlay -->
  <div class="status-bar">
    <div class="time">10:00</div>
    <div class="island"><div class="lens"></div></div>
    <div class="icons">
      <svg width="28" height="18" viewBox="0 0 28 18" fill="#111827">
        <rect x="0" y="11" width="4" height="6" rx="1"/>
        <rect x="6" y="8" width="4" height="9" rx="1"/>
        <rect x="12" y="4" width="4" height="13" rx="1"/>
        <rect x="18" y="0" width="4" height="17" rx="1" opacity="0.35"/>
      </svg>
      <svg width="24" height="18" viewBox="0 0 24 18" fill="none" stroke="#111827" stroke-width="2.2" stroke-linecap="round">
        <path d="M2 6C7.5 1.5 16.5 1.5 22 6"/>
        <path d="M5.5 10C9 7 15 7 18.5 10"/>
        <circle cx="12" cy="14.5" r="1.6" fill="#111827" stroke="none"/>
      </svg>
      <div class="battery"><span>80</span></div>
    </div>
  </div>
  <div class="home-indicator"></div>
  <div class="glass-sheen"></div>
</div>
""", """
.phone-wrap { position: relative; width: 820px; height: 1620px; }
.outer-frame {
  position: absolute; inset: 0;
  border-radius: 118px;
  border: 14px solid #1E2430;
  box-shadow: inset 0 0 0 3px rgba(255,255,255,0.22), inset 0 0 0 6px rgba(15,23,42,0.5);
  background: transparent;
}
.inner-rim {
  position: absolute; inset: 14px;
  border-radius: 104px;
  border: 26px solid #0B0F17;
  box-shadow: inset 0 0 0 2px rgba(255,255,255,0.08);
  background: transparent;
}
.status-bar {
  position: absolute; top: 58px; left: 72px; right: 72px; height: 52px;
  display: flex; align-items: center; justify-content: space-between;
  padding: 0 18px;
}
.time {
  font-size: 25px; font-weight: 700; color: #111827; letter-spacing: 0.5px;
  background: rgba(255,255,255,0.72); padding: 3px 12px; border-radius: 14px;
}
.island {
  width: 196px; height: 48px; border-radius: 26px; background: #090C12;
  display: flex; align-items: center; justify-content: flex-end; padding-right: 16px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.25);
}
.lens {
  width: 18px; height: 18px; border-radius: 50%;
  background: radial-gradient(circle at 35% 35%, #3B82F6 0%, #1E293B 45%, #020617 100%);
  border: 2px solid #1E293B;
}
.icons {
  display: flex; align-items: center; gap: 10px;
  background: rgba(255,255,255,0.72); padding: 4px 12px; border-radius: 14px;
}
.battery {
  width: 38px; height: 20px; border-radius: 6px; background: #111827;
  color: #fff; font-size: 13px; font-weight: 700;
  display: flex; align-items: center; justify-content: center;
  position: relative;
}
.battery::after {
  content: ""; position: absolute; right: -4px; top: 6px; width: 3px; height: 8px;
  border-radius: 0 2px 2px 0; background: #111827;
}
.home-indicator {
  position: absolute; bottom: 54px; left: 50%; transform: translateX(-50%);
  width: 240px; height: 9px; border-radius: 6px; background: rgba(15, 23, 42, 0.28);
}
.glass-sheen {
  position: absolute; inset: 40px; border-radius: 82px;
  border: 1.5px solid rgba(255,255,255,0.45);
  pointer-events: none;
}
""")

# 2. Screen Home (740x1540) - soft frosted iOS home screen with open spotlight in center for HIKLINK icon
tiles = []
colors = [
    ('linear-gradient(135deg,#FDE68A,#F59E0B)', '日程'),
    ('linear-gradient(135deg,#BFDBFE,#3B82F6)', '云盘'),
    ('linear-gradient(135deg,#C7D2FE,#6366F1)', '审批'),
    ('linear-gradient(135deg,#A7F3D0,#10B981)', '考勤'),
    ('linear-gradient(135deg,#FBCFE8,#EC4899)', '报销'),
    None, # HERO SPOTLIGHT (row 2 col 2 -> actually we'll use 3x3 clean layout, center is index 4!)
    ('linear-gradient(135deg,#DDD6FE,#8B5CF6)', '会议'),
    ('linear-gradient(135deg,#FED7AA,#F97316)', '资讯'),
    ('linear-gradient(135deg,#BAE6FD,#0EA5E9)', '文档'),
]
grid_html = ''
for idx, item in enumerate(tiles):
    pass

# Let's build a clean 3x3 icon grid in the center + top 2 widget cards (weather/plan style) + bottom dock!
widget_html = """
<div class="screen">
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
    None, # Center slot (index 4) left clear for dynamic hiklink_icon.png!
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
  background: rgba(255,255,255,0.68); backdrop-filter: blur(20px);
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

# 3. Screen HIKLINK Message List (740x1540)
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
    <!-- Hero slot for 图3 (assistant_row.png) -->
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
  width: 740px; height: 1540px; border-radius: 82px; overflow: hidden;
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

# 4. Hero Card wrapping exact 图3 (assistant_row.png) (960x210)
render_html('card_assistant_hero', 960, 210, f"""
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

# 5. Screen Chat Base (740x1540) - 出差助手 chat shell
render_html('screen_chat_base', 740, 1540, f"""
<div class="chat-screen">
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
  width: 740px; height: 1540px; border-radius: 82px; overflow: hidden;
  background: linear-gradient(180deg, #F3F6FB 0%, #EEF2F9 100%);
  display: flex; flex-direction: column;
}
.chat-header {
  height: 196px; background: rgba(255,255,255,0.94);
  border-bottom: 1px solid #E2E8F0;
  padding: 112px 30px 18px;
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
.more-dots { width: 64px; text-align: right; font-size: 30px; font-weight: 700; color: #334155; letter-spacing: 2px; }
.chat-ts {
  text-align: center; margin-top: 28px; font-size: 21px; color: #94A3B8; font-weight: 500;
}
.chat-space { flex: 1; }
.input-bar {
  height: 170px; background: #FFFFFF; border-top: 1px solid #E2E8F0;
  padding: 20px 28px 66px; display: flex; align-items: center; gap: 16px;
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

# 6. Animated Chat Bubble 1 (AI Welcome Card, 680x440)
render_html('chat_bubble_1', 680, 440, f"""
<div class="row">
  <div class="av-box"><img src="{AVATAR_URI}" /></div>
  <div class="bubble">
    <div class="b-title">您好！我是出差小助手</div>
    <div class="b-text">通过自然语言即可快速记录当天工作内容，自动结构化提取关键信息：</div>
    <div class="tags">
      <span class="tag">时间地点</span>
      <span class="tag">项目名称</span>
      <span class="tag">工作内容</span>
      <span class="tag">风险与待办</span>
    </div>
    <div class="b-foot">直接发消息或语音转文字即可开始 ✨</div>
  </div>
</div>
""", """
.row { width: 680px; height: 440px; padding: 14px 12px; display: flex; align-items: flex-start; gap: 18px; }
.av-box {
  width: 82px; height: 82px; border-radius: 20px; background: #FFFFFF;
  box-shadow: 0 8px 20px rgba(15,23,42,0.08);
  display: flex; align-items: center; justify-content: center; padding: 8px; flex-shrink: 0;
}
.av-box img { width: 68px; height: 68px; object-fit: contain; }
.bubble {
  flex: 1; background: #FFFFFF; border-radius: 6px 28px 28px 28px;
  padding: 28px 28px 24px;
  box-shadow: 0 16px 36px rgba(15,23,42,0.08);
  border: 1.5px solid rgba(226,232,240,0.9);
  display: flex; flex-direction: column; gap: 16px;
}
.b-title { font-size: 28px; font-weight: 700; color: #0F172A; }
.b-text { font-size: 24px; line-height: 1.55; color: #334155; }
.tags { display: flex; flex-wrap: wrap; gap: 10px; }
.tag {
  font-size: 20px; font-weight: 600; color: #1D4ED8;
  background: #EFF6FF; border: 1px solid #BFDBFE;
  padding: 6px 14px; border-radius: 12px;
}
.b-foot { font-size: 21px; color: #64748B; font-weight: 500; margin-top: 2px; }
""")

# 7. Animated Chat Bubble 2 (Sample User Input + AI Ready Pill, 660x240)
render_html('chat_bubble_2', 660, 240, """
<div class="wrap">
  <div class="user-row">
    <div class="u-bubble">今天在杭州跟进智慧园区项目，已确认一期交付节点</div>
    <div class="u-av">我</div>
  </div>
  <div class="ai-pill">
    <span class="check">✓</span>
    <span>已自动识别：地点 · 项目 · 进度与待办</span>
  </div>
</div>
""", """
.wrap { width: 660px; height: 240px; padding: 10px 12px; display: flex; flex-direction: column; align-items: flex-end; gap: 18px; }
.user-row { display: flex; align-items: flex-start; gap: 14px; }
.u-bubble {
  max-width: 520px; background: linear-gradient(135deg, #2563EB, #3B82F6);
  color: #FFFFFF; font-size: 24px; line-height: 1.48; font-weight: 500;
  padding: 20px 24px; border-radius: 26px 6px 26px 26px;
  box-shadow: 0 12px 26px rgba(37,99,235,0.25);
}
.u-av {
  width: 70px; height: 70px; border-radius: 20px;
  background: linear-gradient(135deg, #1E293B, #334155); color: #fff;
  font-size: 26px; font-weight: 700; display: flex; align-items: center; justify-content: center;
  flex-shrink: 0;
}
.ai-pill {
  align-self: flex-start; margin-left: 16px;
  background: rgba(255,255,255,0.95); border: 1.5px solid #BBF7D0;
  box-shadow: 0 10px 24px rgba(16,185,129,0.14);
  padding: 12px 22px; border-radius: 999px;
  display: flex; align-items: center; gap: 12px;
  font-size: 22px; font-weight: 600; color: #065F46;
}
.check {
  width: 28px; height: 28px; border-radius: 50%; background: #10B981; color: #fff;
  display: flex; align-items: center; justify-content: center; font-size: 18px; font-weight: 800;
}
""")

# 8. Kinetic Top Title Badges (980x190)
def render_title(name, pill_text, main_text, dot_color, pill_bg, pill_fg):
    render_html(name, 980, 190, f"""
    <div class="t-wrap">
      <div class="pill" style="background:{pill_bg};color:{pill_fg}">
        <span class="tdot" style="background:{dot_color}"></span>
        <span>{pill_text}</span>
      </div>
      <div class="headline">{main_text}</div>
    </div>
    """, """
    .t-wrap {
      width: 980px; height: 190px;
      display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 14px;
    }
    .pill {
      display: inline-flex; align-items: center; gap: 12px;
      padding: 10px 26px; border-radius: 999px;
      font-size: 25px; font-weight: 700; letter-spacing: 1px;
      box-shadow: 0 8px 22px rgba(15,23,42,0.06);
      border: 1px solid rgba(255,255,255,0.8);
    }
    .tdot { width: 12px; height: 12px; border-radius: 50%; }
    .headline {
      font-size: 58px; font-weight: 800; color: #0F172A; letter-spacing: 1.5px;
      text-shadow: 0 4px 16px rgba(255,255,255,0.9);
    }
    """)

render_title('title_step1', 'STEP 01 · 打开 HIKLINK', '一键进入移动工作台', '#E11D2E', 'rgba(255,255,255,0.92)', '#BE123C')
render_title('title_step2', 'STEP 02 · 点击「出差助手」', '认准官方智能机器人', '#2563EB', 'rgba(255,255,255,0.92)', '#1D4ED8')
render_title('title_step3', '出差助手 · AI 智能记录', '开口即记 · 结构化归档', '#10B981', 'rgba(255,255,255,0.94)', '#0F172A')

# 9. Touch Cursor Sprite (160x160)
render_html('touch_cursor', 160, 160, """
<div class="cursor">
  <div class="outer-ring"></div>
  <div class="inner-core"></div>
</div>
""", """
.cursor {
  width: 160px; height: 160px; display: flex; align-items: center; justify-content: center;
  position: relative;
}
.outer-ring {
  width: 96px; height: 96px; border-radius: 50%;
  background: rgba(255,255,255,0.38);
  border: 4px solid rgba(255,255,255,0.92);
  box-shadow: 0 10px 28px rgba(15,23,42,0.28);
}
.inner-core {
  position: absolute; width: 40px; height: 40px; border-radius: 50%;
  background: rgba(255,255,255,0.96);
  box-shadow: 0 4px 12px rgba(15,23,42,0.22);
}
""")

print("All UI layers generated successfully!")
