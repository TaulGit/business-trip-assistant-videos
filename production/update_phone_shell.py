import subprocess, tempfile
from pathlib import Path

CHROME = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
LAYERS = (Path(__file__).resolve().parent / 'layers')

html = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: transparent; overflow: hidden; }
  .phone-wrap { position: relative; width: 784px; height: 1584px; }
  .outer-frame {
    position: absolute; inset: 0; border-radius: 104px;
    border: 8px solid #1E2430;
    box-shadow: inset 0 0 0 2.5px rgba(255,255,255,0.22), inset 0 0 0 5px rgba(15,23,42,0.5);
  }
  .inner-rim {
    position: absolute; inset: 8px; border-radius: 96px;
    border: 14px solid #0B0F17;
    box-shadow: inset 0 0 0 1.5px rgba(255,255,255,0.08);
  }
  .island {
    position: absolute; top: 42px; left: 50%; transform: translateX(-50%);
    width: 188px; height: 46px; border-radius: 24px; background: #090C12;
    display: flex; align-items: center; justify-content: flex-end; padding-right: 15px;
    box-shadow: 0 2px 10px rgba(0,0,0,0.25);
  }
  .lens {
    width: 17px; height: 17px; border-radius: 50%;
    background: radial-gradient(circle at 35% 35%, #3B82F6 0%, #1E293B 45%, #020617 100%);
    border: 2px solid #1E293B;
  }
  .home-indicator {
    position: absolute; bottom: 36px; left: 50%; transform: translateX(-50%);
    width: 236px; height: 8px; border-radius: 5px; background: rgba(15, 23, 42, 0.25);
  }
  .glass-sheen {
    position: absolute; inset: 22px; border-radius: 82px;
    border: 1.5px solid rgba(255,255,255,0.45);
  }
</style></head><body>
<div class="phone-wrap">
  <div class="outer-frame"></div>
  <div class="inner-rim"></div>
  <div class="island"><div class="lens"></div></div>
  <div class="home-indicator"></div>
  <div class="glass-sheen"></div>
</div>
</body></html>"""

with tempfile.TemporaryDirectory() as td:
    hp = Path(td) / 'shell.html'
    hp.write_text(html, encoding='utf-8')
    out = LAYERS / 'phone_shell.png'
    subprocess.run([
        CHROME, '--headless=new', '--no-sandbox', '--disable-gpu',
        '--default-background-color=00000000',
        '--window-size=784,1584', '--hide-scrollbars',
        f'--screenshot={out}',
        'file:///' + str(hp).replace('\\', '/')
    ], check=True, capture_output=True)
    print('Rendered slim phone_shell.png (784x1584)')
