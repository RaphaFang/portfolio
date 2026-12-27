"""Makes the pictures that LinkedIn and others show for a shared link: app/static/share/<project>.png and home.png.

Start the site first (PORT=8003 ./run.sh), then: python tools/make_share_images.py [http://localhost:8003]
Needs Google Chrome and the package websockets. Run it again after changing a name, a summary or a picture.
Siyu's scripts/make_share_images.py does the same for the other site, with the same sizes.
"""
import asyncio
import base64
import json
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

import websockets

LOCAL = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8003"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = Path(__file__).resolve().parent.parent / "app/static/share"

HOME = """document.head.insertAdjacentHTML('beforeend', `<style>body{padding:0!important;overflow:hidden}.side,.dock,.theme,.said,.shown,.role .cv,main>section{display:none!important}
main{max-width:none;padding:44px 72px 0}.top{min-height:566px;height:566px;grid-template:'name' auto 'role' auto 'dots' minmax(0,1fr)/1fr}.top h1{font-size:140px}.role p{font-size:30px}.field-of-dots{width:700px}</style>`)"""
CARD = """((slug, name) => { const card = document.querySelector(`.project[href="/projects/${slug}/"]`), picture = card.querySelector('.cover > div').innerHTML;
document.body.className = ''; document.body.innerHTML = `<style>body{padding:0!important;overflow:hidden}
.it{width:1200px;height:630px;padding:0 72px;display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}.it h1{font-size:58px;line-height:1.06;text-wrap:balance}
.it>div>p{font-size:27px;line-height:1.35;color:var(--soft);margin-top:22px}.it>div>b{display:block;font-size:24px;margin-top:40px}.cover{padding:0;font-size:20px}.cover .meter{font-size:20px}</style>
<div class="it"><div><h1></h1><p></p><b></b></div><div class="cover" style="display:block">${picture}</div></div>`;
document.querySelector('.it h1').textContent = window.names[slug][0]; document.querySelector('.it p').textContent = window.names[slug][1]; document.querySelector('.it b').textContent = name })"""


async def main():
    folder = tempfile.mkdtemp()
    chrome = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={folder}", "--no-first-run", "--hide-scrollbars", "--remote-debugging-port=0", "about:blank"], stderr=subprocess.PIPE, text=True)
    try:
        port = next(m[1] for line in chrome.stderr if (m := re.search(r"127\.0\.0\.1:(\d+)", line)))
        page = next(t for t in json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/json")) if t["type"] == "page")
        async with websockets.connect(page["webSocketDebuggerUrl"], max_size=None) as ws:
            n = 0

            async def call(method, **params):
                nonlocal n
                n += 1
                await ws.send(json.dumps({"id": n, "method": method, "params": params}))
                while (r := json.loads(await asyncio.wait_for(ws.recv(), 20))).get("id") != n:
                    pass
                return r["result"]

            async def js(code):
                r = await call("Runtime.evaluate", expression=code, returnByValue=True)
                assert "exceptionDetails" not in r, r
                return r["result"].get("value")

            async def home():
                await call("Page.navigate", url=LOCAL + "/")
                await asyncio.sleep(1)

            async def save(name):
                (OUT / f"{name}.png").write_bytes(base64.b64decode((await call("Page.captureScreenshot", format="png"))["data"]))

            await call("Emulation.setDeviceMetricsOverride", width=1200, height=630, deviceScaleFactor=1, mobile=False)
            await call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark"}])
            await home()
            name = await js("document.querySelector('h1').textContent")
            texts = json.loads(await js("JSON.stringify(Object.fromEntries([...document.querySelectorAll('[data-sorted=topic] .project')].map(a => [a.pathname.split('/')[2], [a.querySelector('h4').textContent, a.querySelector('h4 + p').textContent]])))"))
            await js(HOME)
            await asyncio.sleep(3)
            await save("home")
            for slug in texts:
                await home()
                await js(f"window.names = {json.dumps(texts)}; {CARD}({json.dumps(slug)}, {json.dumps(name)})")
                await asyncio.sleep(.3)
                await save(slug)
    finally:
        chrome.kill()
        chrome.wait()
        shutil.rmtree(folder, ignore_errors=True)


OUT.mkdir(exist_ok=True)
asyncio.run(main())
print({f.stem: f.stat().st_size // 1000 for f in sorted(OUT.glob("*.png"))}, "kB")
