#!/usr/bin/env python3
"""Crea las imágenes de Trams.cat con el mismo dibujo que la web.

Uso:  python3 og.py   (y después python3 build.py)

  public/art/<id>.svg  ilustración de cada prueba (cabecera de su página)
  public/og/<id>.jpg   imagen de 1200x630 para WhatsApp y redes, con nombre, fecha y lugar
  public/og.jpg        imagen general de la web, con el mapa de Catalunya

Necesita Playwright con Chromium (pip install playwright && playwright install chromium).
Si no está, la web funciona igual: build.py usa las imágenes que haya.
"""
import functools
import http.server
import json
import os
import threading

from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, "public")
W, H = 1200, 630
PRICE_COL = {"free": "#0b7a43", "likely": "#0b7a43", "paid": "#b34700", "unknown": "#65707a"}


def serve():
    class Quiet(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a):
            pass

    handler = functools.partial(Quiet, directory=PUB)
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def when(e):
    a = [int(x) for x in e["start"].split("-")]
    b = [int(x) for x in e["end"].split("-")]
    if e["start"] == e["end"]:
        return f"{a[2]}/{a[1]}/{a[0]}"
    if a[1] == b[1] and a[0] == b[0]:
        return f"{a[2]}–{b[2]}/{b[1]}/{b[0]}"
    return f"{a[2]}/{a[1]}–{b[2]}/{b[1]}/{b[0]}"


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def page(base, inner, css):
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8">
<link rel="stylesheet" href="{base}/assets/fonts.css">
<style>html,body{{margin:0;width:{W}px;height:{H}px;overflow:hidden}}*{{box-sizing:border-box}}{css}</style>
</head><body>{inner}</body></html>"""


def main():
    data = json.load(open(os.path.join(PUB, "events.json"), encoding="utf-8"))
    events = data["events"]
    m = json.load(open(os.path.join(PUB, "map.json"), encoding="utf-8"))
    index = open(os.path.join(PUB, "index.html"), encoding="utf-8").read()
    i = index.index('<svg class="logo"')
    logo = index[i:index.index("</svg>", i) + 6].replace("var(--acc)", "#d7191c")

    os.makedirs(os.path.join(PUB, "art"), exist_ok=True)
    os.makedirs(os.path.join(PUB, "og"), exist_ok=True)
    ids = {e["id"] for e in events}
    for folder, ext in (("art", ".svg"), ("og", ".jpg")):
        for f in os.listdir(os.path.join(PUB, folder)):
            if f.endswith(ext) and f[: -len(ext)] not in ids:
                os.remove(os.path.join(PUB, folder, f))

    srv, base = serve()
    brand_css = (".brand{position:absolute;left:44px;top:40px;display:flex;align-items:center;gap:12px;background:#fff;"
                 "border-radius:16px;padding:10px 20px 10px 12px;font:800 42px/1 'Barlow Condensed';color:#111417;"
                 "box-shadow:0 8px 24px rgba(0,0,0,.18)}.brand svg{width:46px;height:46px}.brand b span{color:#56606a}")
    brand = f'<div class="brand">{logo}<b>Trams<span>.cat</span></b></div>'
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            pg = browser.new_page(viewport={"width": W, "height": H}, device_scale_factor=1)
            pg.goto(base + "/index.html")
            pg.wait_for_function("() => !!(window.__tc && window.__tc.art)")
            for e in events:
                svg = pg.evaluate("e => window.__tc.art(e)", e)
                if "xmlns=" not in svg[:300]:
                    svg = svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
                with open(os.path.join(PUB, "art", e["id"] + ".svg"), "w", encoding="utf-8") as f:
                    f.write(svg)
                big = svg.replace("<svg ", f'<svg width="{W}" height="{H}" ', 1)
                css = (".bg svg{display:block}.sh{position:absolute;inset:0;background:linear-gradient(180deg,"
                       "rgba(17,20,23,0) 28%,rgba(17,20,23,.5) 55%,rgba(17,20,23,.9) 100%)}"
                       ".bg{position:absolute;inset:0}" + brand_css +
                       ".txt{position:absolute;left:50px;right:50px;bottom:46px;color:#fff}"
                       ".when{font:600 36px/1.2 Barlow;margin-bottom:12px;display:flex;align-items:center;gap:14px}"
                       ".when i{display:inline-block;width:18px;height:18px;border-radius:50%;background:PCOL;"
                       "box-shadow:0 0 0 3px #fff}"
                       ".name{font:800 88px/.98 'Barlow Condensed';letter-spacing:-.01em;text-wrap:balance;"
                       "display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}"
                       ).replace("PCOL", PRICE_COL.get(e["price"], "#65707a"))
                inner = (f'<div class="bg">{big}</div><div class="sh"></div>{brand}'
                         f'<div class="txt"><div class="when"><i></i>{esc(when(e))} · {esc(e["town"])}</div>'
                         f'<div class="name">{esc(e["name"]["ca"])}</div></div>')
                pg.set_content(page(base, inner, css), wait_until="load")
                pg.evaluate("document.fonts.ready")
                pg.screenshot(path=os.path.join(PUB, "og", e["id"] + ".jpg"), type="jpeg", quality=82)

            # imagen general: mapa con las pruebas
            sx = lambda lon: (lon - m["lon0"]) * m["k"] * m["s"]
            sy = lambda lat: (m["lat1"] - lat) * m["s"]
            pins = "".join(f'<circle cx="{sx(e["lon"]):.1f}" cy="{sy(e["lat"]):.1f}" r="15" fill="{PRICE_COL.get(e["price"], "#65707a")}" '
                           f'stroke="#fff" stroke-width="6"/>' for e in sorted(events, key=lambda e: -e["lat"]))
            mapsvg = (f'<svg viewBox="-20 -20 {m["w"] + 40} {m["h"] + 40}" width="600" height="600">'
                      f'<path d="{m["land"]}" fill="#fff" stroke="#8a949b" stroke-width="3"/>'
                      f'<path d="{m["provb"]}" fill="none" stroke="#c3c9ce" stroke-width="2.5" stroke-dasharray="8 7"/>{pins}</svg>')
            css = ("body{background:#d4e6f1;font-family:Barlow}" + brand_css +
                   ".map{position:absolute;right:20px;top:15px}"
                   ".txt{position:absolute;left:50px;top:150px;width:600px;color:#111417}"
                   "h1{font:800 92px/.95 'Barlow Condensed';letter-spacing:-.02em;margin:0 0 18px}"
                   "h2{font:700 44px/1 'Barlow Condensed';color:#3b444b;margin:0 0 30px}"
                   "p{font:600 30px/1.3 Barlow;margin:0;color:#3b444b}"
                   "p b{display:inline-block;background:#d7191c;color:#fff;border-radius:12px;padding:6px 16px;margin-top:26px}")
            inner = (f'<div class="map">{mapsvg}</div>{brand}<div class="txt"><h1>Ral·lis i motor a Catalunya</h1>'
                     f'<h2>Rallyes y motor en Catalunya</h2><p>Mapa i calendari · gratis o de pagament</p>'
                     f'<p><b>{len(events)} proves programades</b></p></div>')
            pg.set_content(page(base, inner, css), wait_until="load")
            pg.evaluate("document.fonts.ready")
            pg.screenshot(path=os.path.join(PUB, "og.jpg"), type="jpeg", quality=85)
            browser.close()
    finally:
        srv.shutdown()
    print(f"OK: {len(events)} ilustraciones e imágenes, más og.jpg")


if __name__ == "__main__":
    main()
