"""Takes the home page pictures from the running site, in light and dark.

Start the site first, then: python scripts/make_thumbs.py [http://127.0.0.1:4173] [project ids]
Needs Google Chrome and `websockets`. Pictures go to site/media/<id>-light.webp and <id>-dark.webp.
"""
import asyncio, base64, json, pathlib, re, subprocess, sys, tempfile, urllib.request

import websockets

ROOT = pathlib.Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4173"
ids = sys.argv[2:] or [i for i, s in re.findall(r"\{id:'(\w+)'.*?status:'(\w*)'", (ROOT / "site/projects.js").read_text()) if s != "soon"]


async def shoot(socket, project, mode):
    async with websockets.connect(socket, max_size=None) as ws:
        async def call(method, **params):
            await ws.send(json.dumps({"id": 1, "method": method, "params": params}))
            while (reply := json.loads(await asyncio.wait_for(ws.recv(), 30))).get("id") != 1:
                pass
            return reply["result"]

        width = 700 if project == "reports" else 640  # its three switches need more room
        await call("Emulation.setDeviceMetricsOverride", width=width, height=width * 5 // 8, deviceScaleFactor=1600 / width, mobile=False)
        await call("Emulation.setEmulatedMedia", features=[{"name": "prefers-color-scheme", "value": mode}])
        await call("Page.navigate", url=f"{base}/projects/{project}/?thumb")
        await asyncio.sleep(12 if project == "bitcoin" else 4)  # Bitcoin waits for a live window
        png = base64.b64decode((await call("Page.captureScreenshot", format="webp", quality=82))["data"])
        (ROOT / f"site/media/{project}-{mode}.webp").write_bytes(png)
        print(f"{project} {mode}: {len(png) // 1024} KB")


async def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        chrome = subprocess.Popen([CHROME, "--headless=new", f"--user-data-dir={profile}", "--no-first-run", "--hide-scrollbars", "--remote-debugging-port=0", "about:blank"], stderr=subprocess.PIPE, text=True)
        try:
            port = next(m[1] for line in chrome.stderr if (m := re.search(r"127\.0\.0\.1:(\d+)", line)))
            tabs = []
            for project in ids:
                for mode in ("light", "dark"):
                    new = urllib.request.Request(f"http://127.0.0.1:{port}/json/new?about:blank", method="PUT")
                    tabs.append(shoot(json.load(urllib.request.urlopen(new))["webSocketDebuggerUrl"], project, mode))
            await asyncio.gather(*tabs)
        finally:
            chrome.kill()
            chrome.wait()


asyncio.run(main())
