import subprocess, tempfile
from pathlib import Path

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
LAYERS = (Path(__file__).resolve().parent / 'layers')

FONT_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body {
    background: transparent;
    font-family: "Noto Sans SC", "Microsoft YaHei UI", "Segoe UI Variable", sans-serif;
    -webkit-font-smoothing: antialiased;
    overflow: hidden;
  }
"""

def render_title(name, text, dot_color):
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{FONT_CSS}
.wrap {{
  width: 1000px; height: 116px;
  display: flex; align-items: center; justify-content: center;
}}
.pill {{
  display: inline-flex; align-items: center; gap: 16px;
  padding: 16px 36px; border-radius: 999px;
  background: rgba(255,255,255,0.92);
  border: 1.5px solid rgba(255,255,255,0.95);
  box-shadow: 0 10px 28px rgba(15,23,42,0.08);
}}
.dot {{
  width: 14px; height: 14px; border-radius: 50%; background: {dot_color}; flex-shrink: 0;
}}
.txt {{
  font-size: 42px; font-weight: 800; color: #0F172A; letter-spacing: 1px; white-space: nowrap;
}}
</style></head><body>
<div class="wrap"><div class="pill"><span class="dot"></span><span class="txt">{text}</span></div></div>
</body></html>"""
    with tempfile.TemporaryDirectory() as td:
        hp = Path(td) / f'{name}.html'
        hp.write_text(html, encoding='utf-8')
        out = LAYERS / f'{name}.png'
        subprocess.run([
            CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
            '--default-background-color=00000000',
            '--window-size=1000,116', '--hide-scrollbars',
            f'--screenshot={out}',
            'file:///' + str(hp).replace('\\', '/')
        ], check=True, capture_output=True)
        print(f'Rendered {name}.png (1000x116)')

render_title('title_step1', '手机打开HIKLINK', '#E11D2E')
render_title('title_step2', '点击「出差助手」机器人', '#2563EB')
render_title('title_step3', '开口即记 · AI智能记录', '#10B981')
