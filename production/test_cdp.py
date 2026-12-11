from pathlib import Path
import subprocess, tempfile, os, time, json, urllib.request
import websocket

chrome = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
with tempfile.TemporaryDirectory() as td:
    html = os.path.join(td, 'test.html')
    with open(html, 'w', encoding='utf-8') as f:
        f.write('<html><body style="margin:0;background:#111;color:#fff;font-size:60px"><div id="t">0</div><script>window.setT=(v)=>{document.getElementById("t").textContent=v;}</script></body></html>')
    proc = subprocess.Popen([
        chrome, '--headless=new', '--no-sandbox', '--disable-gpu',
        '--remote-debugging-port=0', f'--user-data-dir={td}/prof',
        '--window-size=1080,1920', '--hide-scrollbars',
        'file:///' + html.replace('\\', '/')
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        port_file = os.path.join(td, 'prof', 'DevToolsActivePort')
        for _ in range(50):
            if os.path.exists(port_file):
                lines = open(port_file).read().strip().splitlines()
                if len(lines) >= 2:
                    port = int(lines[0])
                    break
            time.sleep(0.1)
        targets = json.loads(urllib.request.urlopen(f'http://127.0.0.1:{port}/json').read())
        ws_url = [t['webSocketDebuggerUrl'] for t in targets if t.get('type') == 'page'][0]
        ws = websocket.create_connection(ws_url)
        def cdp(method, params=None, mid=1):
            ws.send(json.dumps({'id': mid, 'method': method, 'params': params or {}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get('id') == mid:
                    return msg
        cdp('Emulation.setDeviceMetricsOverride', {'width': 1080, 'height': 1920, 'deviceScaleFactor': 1, 'mobile': False}, 1)
        cdp('Runtime.evaluate', {'expression': 'window.setT("frame-42")'}, 2)
        res = cdp('Page.captureScreenshot', {'format': 'png'}, 3)
        print('Captured base64 len:', len(res['result']['data']))
        ws.close()
    finally:
        proc.terminate()
        proc.wait(timeout=5)
