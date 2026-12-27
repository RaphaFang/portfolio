"""Makes the pictures that LinkedIn and others show for a shared link, and the tags in each page that point to them.

Start the site first, then: python scripts/make_share_images.py [http://127.0.0.1:4173]
Needs Google Chrome. Run it again after changing a name, a line in projects.js or a picture in covers.js.
"""

import asyncio
import base64
import html
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.request

import websockets

ROOT = pathlib.Path(__file__).resolve().parent.parent
LOCAL = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4173"
LIVE = "https://siyu.all-at-once.here"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
OUT = ROOT / "site/share"

# Runs in the home page, which has the pictures, the styles and the dots
HOME = """(() => { document.documentElement.dataset.theme = 'dark';
document.head.insertAdjacentHTML('beforeend', `<style>body{padding:0!important;overflow:hidden}.side,.dock,.theme,.said,.shown,main>section{display:none!important}
main{max-width:none;padding:44px 72px 0}.top{min-height:566px;height:566px;grid-template:'name' auto 'role' auto 'dots' minmax(0,1fr)/1fr}.top h1{font-size:140px}.top>.soft{font-size:30px}.field-of-dots{width:760px}</style>`) })()"""
CARD = """((p, picture) => { document.body.className = ''; document.body.innerHTML = `<style>body{padding:0!important;overflow:hidden}
.it{width:1200px;height:630px;padding:0 72px;display:grid;grid-template-columns:1fr 1fr;gap:56px;align-items:center}.it h1{font-size:62px;line-height:1.06;text-wrap:balance}
.it p{font-size:27px;line-height:1.35;color:var(--soft);margin-top:22px}.it b{display:block;font-size:24px;margin-top:40px}.cover{padding:0}</style>
<div class="it"><div><h1>${p.name}</h1><p>${p.line}</p><b>Si-Yu Fang</b></div><div class="cover">${picture}</div></div>` })"""


async def main():
    folder = tempfile.mkdtemp()
    chrome = subprocess.Popen(
        [CHROME, "--headless=new", f"--user-data-dir={folder}", "--no-first-run", "--hide-scrollbars", "--remote-debugging-port=0", "about:blank"],
        stderr=subprocess.PIPE, text=True)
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

            async def save(name):
                shot = await call("Page.captureScreenshot", format="png")
                (OUT / f"{name}.png").write_bytes(base64.b64decode(shot["data"]))

            await call("Emulation.setDeviceMetricsOverride", width=1200, height=630, deviceScaleFactor=1, mobile=False)
            await call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": "dark"}])
            await call("Page.navigate", url=LOCAL + "/")
            await asyncio.sleep(1.5)
            projects = json.loads(await js("JSON.stringify(projects.filter(p => p.status != 'soon'))"))
            await js(HOME)
            await asyncio.sleep(2.5)
            await save("home")
            for p in projects:
                await js(f"{CARD}(projects.find(p => p.id == '{p['id']}'), (c => c[0].startsWith('<img') ? c[2] : c[0])(covers['{p['id']}']))")
                await asyncio.sleep(0.2)
                await save(p["id"])
            return projects
    finally:
        chrome.kill()
        chrome.wait()
        shutil.rmtree(folder, ignore_errors=True)


def tag(file, address, image, title, line):
    """Programs that read shared links do not run JavaScript, so the tags must be in the page itself."""
    e = lambda s: html.escape(s, quote=True)
    page = file.read_text()
    new = (f'<!-- share --><meta property="og:type" content="website"><meta property="og:url" content="{LIVE}{address}"><meta property="og:title" content="{e(title)}">'
           f'<meta property="og:description" content="{e(line)}"><meta property="og:image" content="{LIVE}/share/{image}.png"><meta property="og:image:width" content="1200">'
           '<meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image"><!-- /share -->')
    if 'name="description"' not in page.split("<!-- share -->")[0]:
        new = new.replace("<!-- share -->", f'<!-- share --><meta name="description" content="{e(line)}">', 1)
    page = re.sub(r"<!-- share -->.*?<!-- /share -->", "", page, flags=re.S)
    file.write_text(page.replace("</title>", "</title>" + new, 1))


OUT.mkdir(exist_ok=True)
found = asyncio.run(main())
tag(ROOT / "site/index.html", "/", "home", "Si-Yu Fang", "Data pipelines, backend systems and machine learning, with projects you can try in the browser.")
for p in found:
    tag(ROOT / f"projects/{p['id']}/page/index.html", f"/projects/{p['id']}/", p["id"], p["name"] + " · Si-Yu Fang", p["line"])
print({f.stem: f.stat().st_size // 1000 for f in sorted(OUT.glob("*.png"))}, "kB")
