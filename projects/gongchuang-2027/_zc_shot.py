# -*- coding: utf-8 -*-
import base64, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _zcode_ctl as Z

ws, page = None, None
pages = Z.http_json("/json/list")
for p in pages:
    if p.get("type") == "page":
        page = p
        break
ws = Z.WS(page["webSocketDebuggerUrl"])
try:
    ws.call("Page.enable")
    r = ws.call("Page.captureScreenshot", {"format": "png"})
    if isinstance(r, dict) and "result" in r:
        r = r["result"]
    data = r["data"] if isinstance(r, dict) and "data" in r else r
    out = sys.argv[1] if len(sys.argv) > 1 else "_zc_shot.png"
    with open(out, "wb") as f:
        f.write(base64.b64decode(data))
    print("saved", out, os.path.getsize(out))
finally:
    ws.sock.close()
