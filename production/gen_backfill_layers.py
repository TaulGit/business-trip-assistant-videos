import subprocess, tempfile, base64
from PIL import Image
from pathlib import Path

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
ASSETS = (Path(__file__).resolve().parent / 'assets')
LAYERS = (Path(__file__).resolve().parent / 'layers_backfill')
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
            CHROME, f'--user-data-dir={td}/profile', '--headless=new', '--no-sandbox', '--disable-gpu',
            '--default-background-color=00000000',
            f'--window-size={w},{h+230}', '--hide-scrollbars',
            f'--screenshot={out}',
            'file:///' + str(hp).replace('\\', '/')
        ], check=True, capture_output=True)
        with Image.open(out) as source:
            layer = source.crop((0, 0, w, h))
        layer.save(out)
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



render_title('title_1','隔天补记 · 发送昨天的情况','#2563EB')
render_title('title_2','助手正在整理','#0EA5E9')
render_title('title_3','已保存 · 归入昨天的记录','#10B981')
render_html('user_bubble', 660, 330, """
<div class="u-row">
  <div class="u-bub">昨天针对xx实验室项目，同区域研发、总部研发、客户和总包进行需求交流确认，明确建设内容，梳理报价和功能清单</div>
  <div class="u-av">我</div>
</div>
""", """
.u-row { width: 660px; height: 330px; padding: 10px 12px; display: flex; align-items: flex-start; justify-content: flex-end; gap: 14px; }
.u-bub { max-width: 536px; background: #A9D0F5; color: #0F172A; font-size: 31px; line-height: 1.42; padding: 18px 22px; border-radius: 16px; box-shadow: 0 8px 20px rgba(15,23,42,0.06); }
.u-av { width: 74px; height: 74px; border-radius: 16px; background: linear-gradient(135deg,#334155,#1E293B); color:#fff; font-size:30px; font-weight:700; display:flex; align-items:center; justify-content:center; flex-shrink:0; }
""")
