"""Take a screenshot of the running Streamlit app once the answer has rendered (Chrome DevTools protocol).
usage: screenshot.py URL OUT.png WAIT_TEXT [click_selector_text]"""
import asyncio, base64, json, subprocess, sys, time, urllib.request, tempfile
import websockets

url, out, wait_text = sys.argv[1:4]
PORT = 9333

async def main():
    prof = tempfile.mkdtemp()
    p = subprocess.Popen(["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", f"--remote-debugging-port={PORT}",
                          f"--user-data-dir={prof}", "--window-size=1400,1100", "about:blank"],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                tabs = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json"))
                break
            except Exception:
                time.sleep(0.3)
        ws = await websockets.connect(next(t for t in tabs if t["type"] == "page")["webSocketDebuggerUrl"], max_size=64 * 2**20)
        n = 0
        async def cmd(method, **params):
            nonlocal n
            n += 1
            await ws.send(json.dumps(dict(id=n, method=method, params=params)))
            while True:
                m = json.loads(await ws.recv())
                if m.get("id") == n:
                    return m.get("result", {})
        await cmd("Emulation.setDeviceMetricsOverride", width=1400, height=1100, deviceScaleFactor=1, mobile=False)
        await cmd("Page.navigate", url=url)
        ok = False
        for _ in range(150):
            await asyncio.sleep(0.5)
            r = await cmd("Runtime.evaluate", expression=f"document.body.innerText.includes({json.dumps(wait_text)})")
            if r.get("result", {}).get("value"):
                ok = True
                break
        await asyncio.sleep(1)
        h = (await cmd("Runtime.evaluate", expression="Math.max(document.body.scrollHeight, document.querySelector('section.main, [data-testid=stMain]')?.scrollHeight||0)"))["result"]["value"]
        await cmd("Emulation.setDeviceMetricsOverride", width=1400, height=min(int(h) + 40, 2400), deviceScaleFactor=1, mobile=False)
        await asyncio.sleep(0.8)
        img = await cmd("Page.captureScreenshot", format="png")
        open(out, "wb").write(base64.b64decode(img["data"]))
        print(out, "wait_text_found=", ok)
    finally:
        p.terminate()

asyncio.run(main())
