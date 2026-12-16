# -*- coding: utf-8 -*-
"""Makes a branded cover for a blog article: img/blog/<slug>.webp, 1200 x 675, under 150 KB.

Used by the weekly Claude agent (content/blog/INSTRUCCIONES_CLAUDE.md) when there is no photo. Marketing can
replace it later with a photo of the firm's own or a licensed one from /admin/.

Usage (from the repository root):
    python tools/portada.py <category> <slug> "<title>"

Needs Playwright with Chromium and Pillow (pip install -r tools/requirements-portadas.txt). It is NOT part of
the site build, so the GitHub Action does not need them.
"""
import base64, html, io, os, sys

from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog as B  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Same background colours as the hero overlays of each area ("GyM_Optimizacion_Visual_v2.md" §4)
BG = {"comercial": "#223042", "contratacion-estatal": "#223042", "publico": "#223042", "emprendimiento": "#223042",
      "tributario": "#201d19", "laboral": "#652141", "penal": "#201d19", "extincion-de-dominio": "#223042"}
WINE, ICE = "#652141", "#e8eff6"


def page(cat, title):
    logo = base64.b64encode(open(os.path.join(ROOT, "img", "logo-blanco.png"), "rb").read()).decode()
    bg = BG[cat]
    # The category label is white on wine; on the wine (Laboral) background it turns white with wine text.
    tag_bg, tag_fg = ("#ffffff", WINE) if bg == WINE else (WINE, "#ffffff")
    size = 68 if len(title) <= 45 else 60 if len(title) <= 60 else 54
    return f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700&family=Lora:wght@600&display=swap">
<style>
  html, body {{ margin: 0; width: 1200px; height: 675px; }}
  body {{ background: {bg}; color: #fff; font-family: Lato, Arial, sans-serif; position: relative; overflow: hidden; }}
  body::before {{ content: ""; position: absolute; right: -180px; top: -180px; width: 620px; height: 620px;
                 border-radius: 50%; border: 70px solid rgba(255,255,255,.05); }}
  .wrap {{ position: absolute; inset: 64px 80px 60px; display: flex; flex-direction: column; }}
  .logo {{ height: 84px; width: auto; align-self: flex-start; }}
  .tag {{ margin-top: auto; align-self: flex-start; background: {tag_bg}; color: {tag_fg}; font-weight: 700;
         font-size: 22px; letter-spacing: .06em; text-transform: uppercase; padding: 10px 20px; border-radius: 999px; }}
  h1 {{ font-family: Lora, Georgia, serif; font-weight: 600; font-size: {size}px; line-height: 1.15; margin: 26px 0 0;
       max-width: 1000px; }}
  .foot {{ margin-top: 34px; font-size: 22px; color: {ICE}; opacity: .85; }}
</style></head><body><div class="wrap">
  <img class="logo" src="data:image/png;base64,{logo}" alt="">
  <div class="tag">{html.escape(B.CATEGORIES[cat]["name"])}</div>
  <h1>{html.escape(title)}</h1>
  <div class="foot">gymconsultoresjuridicos.com/blog</div>
</div></body></html>"""


def main():
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    cat, slug, title = sys.argv[1:]
    if cat not in B.CATEGORIES:
        sys.exit(f"Categoría no válida: {cat}. Use una de: {', '.join(B.CATEGORIES)}")
    if not B.SLUG_RE.match(slug):
        sys.exit(f"Dirección no válida: {slug}")
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch()
        except Exception:  # noqa: BLE001 - Claude's cloud sessions keep Chromium in /opt/pw-browsers
            browser = p.chromium.launch(executable_path="/opt/pw-browsers/chromium")
        pg = browser.new_page(viewport={"width": 1200, "height": 675}, device_scale_factor=1)
        pg.set_content(page(cat, title), wait_until="networkidle")
        pg.evaluate("document.fonts.ready")
        png = pg.screenshot(type="png")
        browser.close()
    out = os.path.join(ROOT, "img", "blog", f"{slug}.webp")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    im = Image.open(io.BytesIO(png)).convert("RGB")
    for q in (85, 75, 65, 55):
        im.save(out, "WEBP", quality=q, method=6)
        if os.path.getsize(out) <= 150 * 1024:
            break
    print(f"img/blog/{slug}.webp ({os.path.getsize(out) // 1024} KB)")


if __name__ == "__main__":
    main()
