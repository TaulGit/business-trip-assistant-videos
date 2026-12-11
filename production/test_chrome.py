from pathlib import Path
import subprocess, tempfile, os, json, struct, time

chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
with tempfile.TemporaryDirectory() as td:
    html = os.path.join(td, 'test.html')
    with open(html, 'w', encoding='utf-8') as f:
        f.write('<html><body style="background:#0f172a;color:#fff"><h1>Hi</h1></body></html>')
    out = os.path.join(td, 'shot.png')
    res = subprocess.run([
        chrome, '--headless=new', '--no-sandbox', '--disable-gpu',
        '--window-size=540,960', f'--screenshot={out}',
        'file:///' + html.replace('\\', '/')
    ], capture_output=True, text=True, timeout=20)
    print('rc:', res.returncode, 'exists:', os.path.exists(out), 'size:', os.path.getsize(out) if os.path.exists(out) else 0)
    if res.stderr:
        print('stderr:', res.stderr[:500])
