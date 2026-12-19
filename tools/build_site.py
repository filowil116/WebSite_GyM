# -*- coding: utf-8 -*-
"""Generates every page of the G&M site, plus sitemap.xml, from the content in this file.

Usage (from the repository root):
    python tools/build_site.py                      # builds the site in the repository
    python tools/build_site.py <folder> --drafts    # local preview that also shows draft articles

The HTML it writes is plain static files that Nginx serves directly; there is no build step on the server.
Edit content HERE, then run the script: hand edits to the generated index.html files are overwritten.
Only the HTML pages, sitemap.xml and the blog/ folder are generated; css/, js/ and img/ are edited directly.
Blog articles live in content/blog/<category>/<slug>.md (tools/blog.py reads and checks them). The blog/
folder is deleted and rebuilt on every run: never put hand-made files in it.
Needs: pip install -r requirements.txt
"""
import json, os, sys, html, shutil, hashlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog as B

_args = [a for a in sys.argv[1:] if not a.startswith("--")]
DRAFTS = "--drafts" in sys.argv  # preview only: never use it for the real site
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = _args[0] if _args else REPO

def asset_version(rel):
    """Short hash of a hand-edited asset: the link changes whenever the file changes, so browsers never keep an old copy."""
    with open(os.path.join(REPO, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:10]
CSS_V, JS_V = asset_version("css/style.css"), asset_version("js/main.js")
DOMAIN = "https://gymconsultoresjuridicos.com"
GM = "G&amp;M"
PHONE_TXT = "(+57) 323 309 7429"
PHONE_TEL = "+573233097429"
WA = "573233097429"
US_PHONE_TXT = "(+1) 754 236 3875"
US_PHONE_TEL = "+17542363875"
EMAIL = "info@gymconsultoresjuridicos.com"
US_EMAIL = "info@gymconsultingbpo.com"
ADDRESS_1 = "Calle 93A # 13-24, Piso 5, Edificio QBO"
ADDRESS_2 = "Bogotá D.C., Colombia"
HOURS = "Lunes a sábado, 8:00 a. m. – 5:00 p. m."
IG = "https://www.instagram.com/gymconsultoresjuridicos/"
LI = "https://www.linkedin.com/company/g-m-consultores-juridicos/"
MAP_EMBED = "https://www.google.com/maps?q=" + "Calle%2093A%20%2313-24%2C%20Edificio%20QBO%2C%20Bogot%C3%A1" + "&output=embed"
HUB = "/servicios-legales-abogada-bogota/"  # Servicios hub (old indexed URL, reused)
CONTACT = "/inicio/contacto/"
# Online payments (header)
PAY_PSE = "https://www.psepagos.co/PSEHostingUI/ShowTicketOffice.aspx?ID=13589"
PAY_WOMPI = "https://checkout.wompi.co/l/VPOS_QT2J80"
MAP_LINK = "https://www.google.com/maps/search/?api=1&query=" + "Calle%2093A%20%2313-24%2C%20Edificio%20QBO%2C%20Bogot%C3%A1"

def wa_link(msg):
    from urllib.parse import quote
    return f"https://wa.me/{WA}?text={quote(msg)}"

# ---------------------------------------------------------------- icons
ICONS = {
    "comercial": '<path d="M4 21V8l8-5 8 5v13M9 21v-6h6v6M3 21h18"/>',
    "estatal": '<path d="M3 21h18M5 21V10M9.5 21V10M14.5 21V10M19 21V10M2 10l10-6 10 6z"/>',
    "tributario": '<rect x="4" y="3" width="16" height="18" rx="2"/><path d="M8 7h8M8 11h2M12 11h2M16 11h0M8 15h2M12 15h2M8 18h8"/>',
    "laboral": '<rect x="3" y="7" width="18" height="13" rx="2"/><path d="M8 7V5a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2M3 13h18"/>',
    "publico": '<path d="M12 3v18M5 7h14M7 7l-3 7a3 3 0 0 0 6 0L7 7Zm10 0-3 7a3 3 0 0 0 6 0l-3-7ZM8 21h8"/>',
    "empresa": '<path d="M12 2c3 2.5 4.5 6 4.5 10l-2 4h-5l-2-4C7.5 8 9 4.5 12 2Z"/><circle cx="12" cy="9" r="1.6"/><path d="M9.5 16 7 20l3-1M14.5 16 17 20l-3-1"/>',
    "infra": '<path d="M2 20h20M4 20V9l5-3v14M9 20V4l7 3v13M16 20v-9l4 2v7"/>',
    "licores": '<path d="M10 2h4v5l2 3v11a1 1 0 0 1-1 1H9a1 1 0 0 1-1-1V10l2-3z"/><path d="M8 13h8"/>',
    "tecnologia": '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M8 9l-2 1.5L8 12M16 9l2 1.5L16 12M13 8l-2 5"/>',
    "manufactura": '<path d="M2 20V10l6 4v-4l6 4V6h3l1 14z"/><path d="M2 20h20"/>',
    "shield": '<path d="M12 3 4 6v6c0 4.4 3.4 8.3 8 9 4.6-.7 8-4.6 8-9V6l-8-3Z"/><path d="m9 12 2 2 4-4"/>',
    "chat": '<path d="M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12Z"/>',
    "doc": '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h6"/>',
    "clock": '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    "people": '<circle cx="8" cy="7" r="3"/><circle cx="17" cy="9" r="2.5"/><path d="M2 20c0-3.3 2.7-6 6-6s6 2.7 6 6M14 20c0-2.5 1.3-4.5 3-4.5s4 1.5 4 4.5"/>',
    "globe": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.5 3.8 5.5 3.8 9s-1.3 6.5-3.8 9c-2.5-2.5-3.8-5.5-3.8-9S9.5 5.5 12 3Z"/>',
    "scale": '<path d="M12 3v18M5 7h14M7 7l-3 7a3 3 0 0 0 6 0L7 7Zm10 0-3 7a3 3 0 0 0 6 0l-3-7ZM8 21h8"/>',
    "target": '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    "money": '<rect x="2" y="6" width="20" height="12" rx="2"/><circle cx="12" cy="12" r="2.5"/><path d="M6 12h0M18 12h0"/>',
    "phone": '<path d="M5 3h3.5l2 5-2.5 1.5a11 11 0 0 0 6.5 6.5L16 13.5l5 2V19a2 2 0 0 1-2 2A17 17 0 0 1 3 5a2 2 0 0 1 2-2Z"/>',
    "calendar": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M16 3v4M8 3v4M3 10h18M8 14h2M14 14h2M8 17h2"/>',
    "penal": '<path d="m14 3 7 7M11 6l7 7M12.5 4.5l-4 4 7 7 4-4M10.5 10.5 3 18l3 3 7.5-7.5M3 21h9"/>',
    "extincion": '<path d="M3 11 12 4l9 7M5 10v10h6"/><rect x="13" y="15" width="8" height="6" rx="1"/><path d="M15 15v-2a2 2 0 0 1 4 0v2"/>',
}
def icon(name):
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3Zm0 23.6a10.6 10.6 0 0 1-5.4-1.5l-.4-.2-3.9 1 1-3.8-.2-.4A10.6 10.6 0 1 1 16 26.6Zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.3 3.4 14.7 14.7 0 0 0 5.7 5c2.1.9 2.9 1 4 .8a3.4 3.4 0 0 0 2.2-1.6 2.8 2.8 0 0 0 .2-1.6c-.1-.2-.3-.3-.6-.4Z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7.2A4.8 4.8 0 1 0 12 16.8 4.8 4.8 0 0 0 12 7.2Zm0 7.9a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2Zm6.1-8.1a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0ZM21.4 8c-.1-1.6-.4-3-1.6-4.2S17.6 2.3 16 2.2c-1.6-.1-6.4-.1-8 0-1.6.1-3 .4-4.2 1.6S2.3 6.4 2.2 8c-.1 1.6-.1 6.4 0 8 .1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.4.1 8 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.4 0-8Zm-2.1 9.9a3.2 3.2 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.6.4s-4.4.1-5.6-.4a3.2 3.2 0 0 1-1.8-1.8c-.5-1.3-.4-4.3-.4-5.6s-.1-4.4.4-5.6a3.2 3.2 0 0 1 1.8-1.8C7.6 4.4 10.7 4.5 12 4.5s4.4-.1 5.6.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.6s.1 4.4-.4 5.6Z"/></svg>'
LI_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.9 21H2.8V8.9h4.1V21ZM4.8 7.2a2.4 2.4 0 1 1 0-4.8 2.4 2.4 0 0 1 0 4.8ZM21.2 21h-4.1v-5.9c0-1.4 0-3.2-2-3.2s-2.2 1.5-2.2 3.1v6H8.8V8.9h3.9v1.7h.1a4.3 4.3 0 0 1 3.9-2.1c4.1 0 4.9 2.7 4.9 6.3V21Z"/></svg>'

# ---------------------------------------------------------------- team data
TEAM = {
    "garcia": dict(name="Wilson Enrique García Valderrama", initials="WG", title="Derecho Público, Contratación y Comercial",
        bio="Abogado, magíster en Derecho del Estado con énfasis en Derecho Público. Cuenta con más de 7 años de experiencia en litigios con el sector público, contratación pública y comercial, y como consultor en asuntos comerciales y societarios.",
        photo="wilson-e-garcia-abogado-gm-consultores-juridicos.webp",
        alt="Wilson Enrique García Valderrama, abogado en derecho público y comercial de G&M Consultores Jurídicos",
        areas=["comercial", "estatal", "publico"]),
    "martinez": dict(name="Juan C. Martínez", initials="JM", title="Derecho Tributario y Aduanero",
        bio="Abogado especialista en Derecho Tributario Corporativo y en Derecho Aduanero y del Comercio Exterior, magíster en Derecho Internacional de los Negocios. Más de 5 años de experiencia en servicios legales y tributarios, consultoría y litigio. Docente de derecho tributario en la Universidad Externado de Colombia.",
        photo="juan-c-martinez-abogado-gm-consultores-juridicos.webp",
        alt="Juan C. Martínez, abogado tributario de G&M Consultores Jurídicos",
        areas=["tributario", "dian"], alumni="Universidad Externado de Colombia", alumni_rel="worksFor_teaching"),
    "gloria": dict(name="Gloria Beatriz Valderrama", initials="GV", title="Litigio y Acciones Colectivas",
        bio="Abogada con maestría en Derechos Humanos y especializaciones en derecho procesal. Más de 15 años de experiencia en litigios civiles y acciones colectivas.",
        photo="gloria-beatriz-valderrama-abogada-gm-consultores-juridicos.webp",
        alt="Gloria Beatriz Valderrama, abogada litigante de G&M Consultores Jurídicos",
        areas=["publico", "comercial"]),
    "rodriguez": dict(name="Juan Felipe Rodríguez", initials="JR", title="Derecho Laboral y Disciplinario",
        bio="Abogado egresado <em>Cum Laude</em> de la Universidad Militar Nueva Granada, con más de 4 años de experiencia en derecho laboral, función pública y derecho disciplinario.",
        photo="juan-felipe-rodriguez-abogado-gm-consultores-juridicos.webp",
        alt="Juan Felipe Rodríguez, abogado laboral de G&M Consultores Jurídicos",
        areas=["laboral", "publico"], alumni="Universidad Militar Nueva Granada"),
    "jaramillo": dict(name="Wilson García Jaramillo", initials="WJ", title="Derecho Penal",
        bio="Abogado, magíster en Derecho Penal y especialista en Derecho Penal, Derecho Procesal Penal y Derechos Humanos. Más de 20 años de experiencia en litigio penal y 10 años en extinción de dominio.",
        photo="wilson-garcia-jaramillo-abogado-gm-consultores-juridicos.webp",
        alt="Wilson García Jaramillo, abogado penalista de G&M Consultores Jurídicos",
        areas=["penal", "extincion", "dian"]),
    "leidy": dict(name="Leidy A. Valderrama", initials="LV", title="Comercial, Laboral y Público",
        bio="Abogada con experiencia en derecho comercial, laboral y público.",
        photo="leidy-a-valderrama-abogada-gm-consultores-juridicos.webp",
        alt="Leidy A. Valderrama, abogada de G&M Consultores Jurídicos",
        areas=["comercial", "laboral", "publico"]),
    "moncayo": dict(name="María F. Moncayo", initials="MM", title="Derecho Laboral y Función Pública",
        bio="Abogada especialista en derecho procesal, con experiencia en derecho laboral y función pública.",
        photo=None, alt="", areas=["laboral", "publico"]),
}
TEAM_ORDER = ["garcia", "martinez", "gloria", "rodriguez", "jaramillo", "leidy", "moncayo"]
# Anchor on /equipo/ and one-line credential for the carousel cards (taken from each bio; no new claims)
TEAM_EXTRA = {
    "garcia": ("wilson-e-garcia", "Magíster en Derecho del Estado"),
    "martinez": ("juan-c-martinez", "Magíster en Derecho Internacional de los Negocios"),
    "gloria": ("gloria-beatriz-valderrama", "Magíster en Derechos Humanos"),
    "jaramillo": ("wilson-jaramillo", "Magíster en Derecho Penal"),
    "rodriguez": ("juan-felipe-rodriguez", "Abogado <em>Cum Laude</em>, U. Militar Nueva Granada"),
    "leidy": ("leidy-a-valderrama", "Experiencia en derecho comercial, laboral y público"),
    "moncayo": ("maria-f-moncayo", "Especialista en derecho procesal"),
}
for _k, (_slug, _cred) in TEAM_EXTRA.items():
    TEAM[_k]["slug"], TEAM[_k]["cred"] = _slug, _cred
FEMALE = {"gloria", "leidy", "moncayo"}

# Google Business Profile (data confirmed Dec 2026; update the count by hand about once a month)
G_RATING = "5.0"
G_COUNT = 89
G_REVIEWS_URL = "https://maps.app.goo.gl/NQSsiNi3HCQr26oF7"  # Google Business Profile (doc §7.4)
# Wave 2 §2.7: the review cards are now the SociableKIT widget (it updates from Google by itself)
SK_EMBED_ID = "25735370"
STARS = '<span class="stars" aria-hidden="true">★★★★★</span>'

SERVICES = {
    "comercial": ("/abogado-derecho-comercial/", "Derecho Comercial y Societario", "Derecho Comercial"),
    "estatal": ("/abogado-contratacion-estatal/", "Contratación Estatal", "Contratación Estatal"),
    "tributario": ("/inicio/derecho-tributario/", "Derecho Tributario", "Derecho Tributario"),
    "dian": ("/abogado-tributario-dian/", "Defensa y acuerdos con la DIAN", "DIAN"),
    "laboral": ("/abogado-laboral/", "Derecho Laboral", "Derecho Laboral"),
    "publico": ("/inicio/abogado-publico/", "Derecho Público y Administrativo", "Derecho Público"),
    "empresa": ("/crear-empresa-colombia/", "Crear su empresa", "Crear su empresa"),
    "penal": ("/abogado-penal/", "Derecho Penal", "Derecho Penal"),
    "extincion": ("/abogado-extincion-de-dominio/", "Extinción de Dominio", "Extinción de Dominio"),
}
# ---------------------------------------------------------------- blog articles ("GyM_website_blogs.md" §10)
ARTICLES, _errors, _warnings = B.load_articles(REPO, TEAM, SERVICES, include_drafts=DRAFTS)
B.report(_errors, _warnings)  # stops the build if a published article breaks a rule
_cal_warnings = B.load_calendar(REPO, TEAM, SERVICES)[1]
B.report([], _cal_warnings)
BLOG_ON = bool(ARTICLES)      # no article: no menu item, no module, no blog pages (§11.3)
CAT_ARTS = {c: [a for a in ARTICLES if a["category"] == c] for c in B.CATEGORIES}
GUIDES = {}  # FAQ question on a service page -> article URL ("Lea la guía completa →", §7.3)
for _a in ARTICLES:
    if _a.get("faq_link"):
        GUIDES[str(_a["faq_link"]).strip()] = _a["url"]
GUIDES_USED = set()

AREA_OPTIONS = ["Derecho Comercial y Societario", "Contratación Estatal", "Derecho Tributario",
                "Deudas o procesos con la DIAN", "Derecho Laboral", "Derecho Público y Administrativo",
                "Crear mi empresa", "Derecho Penal", "Extinción de Dominio", "Otro asunto"]

# ---------------------------------------------------------------- shared blocks
def menu(active):
    def a(href, text):
        cur = ' aria-current="page"' if href == active else ""
        return f'<a href="{href}"{cur}>{text}</a>'
    svc = "".join(
        f'<li{" class=\"indent\"" if k in ("dian", "extincion") else ""}>{a(SERVICES[k][0], SERVICES[k][1])}</li>'
        for k in ["comercial", "estatal", "tributario", "dian", "laboral", "publico", "penal", "extincion", "empresa"])
    return f'''<nav id="menu" class="nav" aria-label="Principal">
        <ul class="menu">
          <li>{a("/", "Inicio")}</li>
          <li class="has-sub">{a("/nosotros/", "Nosotros")}
            <ul class="sub">
              <li>{a("/nosotros/", "Quiénes somos")}</li>
              <li>{a("/equipo/", "Equipo")}</li>
              <li><a href="/nosotros/#metodo">Nuestro método</a></li>
            </ul>
          </li>
          <li class="has-sub">{a(HUB, "Servicios")}
            <ul class="sub">{svc}</ul>
          </li>
          <li>{a("/sectores/", "Sectores")}</li>{f"""
          <li>{a("/blog/", "Blog")}</li>""" if BLOG_ON else ""}
          <li>{a("/inicio/contacto/", "Contacto")}</li>
        </ul>
        <div class="header-cta">
          <div class="header-pay" role="group" aria-label="Pagos en línea">
            <a href="{PAY_PSE}" class="pay-link" target="_blank" rel="noopener" title="Pago por PSE"><img src="/img/pagos/pse.png" alt="" width="34" height="34"><span>Pago por PSE</span></a>
            <a href="{PAY_WOMPI}" class="pay-link" target="_blank" rel="noopener" title="Pago por Wompi"><img src="/img/pagos/wompi.png" alt="" width="34" height="34"><span>Pago por Wompi</span></a>
          </div>
          <a href="/inicio/contacto/#formulario" class="btn btn-primary btn-sm">Agendar consulta</a>
          <a href="{wa_link("Hola, quiero agendar una consulta con G&M Consultores Jurídicos.")}" class="header-wa" target="_blank" rel="noopener" aria-label="Escríbanos por WhatsApp">{WA_SVG}</a>
        </div>
      </nav>'''

def header(active):
    return f'''<a class="skip-link" href="#contenido">Saltar al contenido</a>
  <header class="site-header">
    <div class="container header-inner">
      <a href="/" class="brand"><img src="/img/logo.png" alt="G&amp;M Consultores Jurídicos" width="435" height="206"></a>
      <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="menu" aria-label="Abrir menú"><span></span><span></span><span></span></button>
      {menu(active)}
    </div>
  </header>'''

def footer(wa_msg, agendar=CONTACT + "#formulario"):
    svc = "".join(f'<li><a href="{SERVICES[k][0]}">{SERVICES[k][1]}</a></li>'
                  for k in ["comercial", "estatal", "tributario", "laboral", "publico", "penal", "extincion", "empresa"])
    return f'''<footer class="site-footer on-dark">
    <div class="container footer-grid">
      <div>
        <img class="footer-logo" src="/img/logo-blanco.png" alt="G&amp;M Consultores Jurídicos" width="435" height="206" loading="lazy">
        <p>Anticipar el riesgo cuesta menos que resolver el conflicto.</p>
        <div class="social">
          <a href="{IG}" target="_blank" rel="noopener" aria-label="Instagram de G&amp;M Consultores Jurídicos">{IG_SVG}</a>
          <a href="{LI}" target="_blank" rel="noopener" aria-label="LinkedIn de G&amp;M Consultores Jurídicos">{LI_SVG}</a>
        </div>
      </div>
      <div>
        <h2>Servicios</h2>
        <ul>{svc}</ul>
      </div>
      <div>
        <h2>La firma</h2>
        <ul>
          <li><a href="/nosotros/">Quiénes somos</a></li>
          <li><a href="/equipo/">Equipo</a></li>
          <li><a href="/nosotros/#metodo">Nuestro método</a></li>
          <li><a href="/sectores/">Sectores</a></li>{"""
          <li><a href="/blog/">Blog</a></li>""" if BLOG_ON else ""}
          <li><a href="/inicio/contacto/">Contacto</a></li>
        </ul>
      </div>
      <div>
        <h2>Oficina Bogotá</h2>
        <address>
          <strong>G&amp;M Consultores Jurídicos</strong><br>
          {ADDRESS_1}<br>{ADDRESS_2}<br>
          <a href="tel:{PHONE_TEL}">{PHONE_TXT}</a><br>
          {HOURS}<br>
          <a href="mailto:{EMAIL}">{EMAIL}</a>
        </address>
        <p class="footer-rating"><a href="{G_REVIEWS_URL}" target="_blank" rel="noopener"><span aria-hidden="true">★</span> {G_RATING} en Google</a></p>
        <h2 style="margin-top:1.5rem">Estados Unidos</h2>
        <p><a href="tel:{US_PHONE_TEL}">{US_PHONE_TXT}</a><br><a href="mailto:{US_EMAIL}">{US_EMAIL}</a></p>
      </div>
    </div>
    <div class="container footer-bottom">
      <p>© <span id="year">2026</span> G&amp;M Consultores Jurídicos. Todos los derechos reservados.</p>
      <ul>
        <li><a href="/politica-de-tratamiento-de-datos/">Política de Tratamiento de Datos</a></li>
        <li><a href="/aviso-legal/">Aviso legal</a></li>
        <li><a href="/admin/" rel="nofollow">Blog Panel</a></li>
      </ul>
    </div>
  </footer>

  <a class="wa-float" href="{wa_link(wa_msg)}" target="_blank" rel="noopener" aria-label="Escríbanos por WhatsApp">{WA_SVG}</a>
  <nav class="action-bar" aria-label="Contacto rápido">
    <a href="tel:{PHONE_TEL}">{icon("phone")}<span>Llamar</span></a>
    <a href="{wa_link(wa_msg)}" target="_blank" rel="noopener">{WA_SVG}<span>WhatsApp</span></a>
    <a href="{agendar}" class="action-main">{icon("calendar")}<span>Agendar</span></a>
  </nav>'''

ORG_ID = DOMAIN + "/#organizacion"
def legal_service_schema():
    return {
        "@type": "LegalService", "@id": ORG_ID,
        "name": "G&M Consultores Jurídicos", "url": DOMAIN + "/",
        "logo": DOMAIN + "/img/logo.png", "image": DOMAIN + "/img/og-image.jpg",
        "telephone": "+57 323 309 7429", "email": EMAIL,
        "slogan": "Anticipar el riesgo cuesta menos que resolver el conflicto.",
        "address": {"@type": "PostalAddress", "streetAddress": ADDRESS_1,
                    "addressLocality": "Bogotá D.C.", "addressRegion": "Bogotá D.C.", "addressCountry": "CO"},
        "openingHoursSpecification": [{"@type": "OpeningHoursSpecification",
            "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"],
            "opens": "08:00", "closes": "17:00"}],
        "areaServed": "CO", "sameAs": [IG, LI],
    }

def breadcrumb_schema(trail):
    return {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "name": n, "item": DOMAIN + u} for i, (n, u) in enumerate(trail)]}

def breadcrumb_html(trail):
    items = []
    for i, (n, u) in enumerate(trail):
        if i == len(trail) - 1:
            items.append(f'<li aria-current="page">{n}</li>')
        else:
            items.append(f'<li><a href="{u}">{n}</a></li>')
    return f'<nav class="breadcrumb" aria-label="Ruta de navegación"><ol>{"".join(items)}</ol></nav>'

def faq_schema(faqs):
    import re
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}}
        for q, a in faqs]}

def page(path, title, desc, h_active, body, schema_items, wa_msg, og_title=None, noindex=False,
         og_type="website", og_image=None, head_extra=""):
    """og_image: (absolute URL, width, height, alt) for articles; default is the firm's image."""
    url = DOMAIN + path
    graph = {"@context": "https://schema.org", "@graph": schema_items}
    robots = '\n  <meta name="robots" content="noindex">' if noindex else ""
    oi = og_image or (f"{DOMAIN}/img/og-image.jpg", 1200, 630, "Logotipo de G&amp;M Consultores Jurídicos")
    doc = f'''<!DOCTYPE html>
<html lang="es-CO">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">{robots}
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#223042">
  <meta property="og:type" content="{og_type}">
  <meta property="og:locale" content="es_CO">
  <meta property="og:site_name" content="G&amp;M Consultores Jurídicos">
  <meta property="og:title" content="{og_title or title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{oi[0]}">
  <meta property="og:image:width" content="{oi[1]}">
  <meta property="og:image:height" content="{oi[2]}">
  <meta property="og:image:alt" content="{oi[3]}">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700&amp;family=Lora:wght@500;600&amp;display=swap">
  <link rel="stylesheet" href="/css/style.css?v={CSS_V}">{head_extra}
  <script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
  <script>document.documentElement.classList.add('js');</script>
  <script src="/js/main.js?v={JS_V}" defer></script>
</head>
<body>
  {header(h_active)}

  <main id="contenido">
{body}
  </main>

  {footer(wa_msg, "#formulario" if 'id="formulario"' in body else CONTACT + "#formulario")}
</body>
</html>
'''
    out = os.path.join(ROOT, path.strip("/").replace("/", os.sep), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    if path.endswith(".html"):
        out = os.path.join(ROOT, path.strip("/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(doc)
    # sanity: exactly one h1
    assert doc.count("<h1") == 1, (path, doc.count("<h1"))
    return path

def reviews_strip():
    return f'''<p class="rating-strip">{STARS} <strong>{G_RATING}</strong> · {G_COUNT} reseñas en Google · <a href="{G_REVIEWS_URL}" target="_blank" rel="noopener">Ver reseñas</a></p>'''

def sector_carousel(label="Experiencia en sectores clave"):
    """§2.1: the four sectors rotate (autoplay, 4 s) next to the fixed figures. All four stay in the HTML."""
    n = len(SECTORS)
    slides = "".join(f'''
              <div class="slide sector" role="group" aria-roledescription="diapositiva" aria-label="Sector {i + 1} de {n}">{icon(k)}<div><h3>{h}</h3><p>{SECTOR_LINES[k]}</p></div></div>'''
        for i, (k, h, _) in enumerate(SECTORS))
    return f'''<div class="trust-sectors">
          <h2 class="mini-h2">{label}</h2>
          <div class="carousel sector-carousel" data-autoplay="4000" data-progress role="region" aria-roledescription="carrusel" aria-label="Sectores en los que tenemos experiencia">
            <div class="carousel-track" tabindex="0">{slides}
            </div>
          </div>
          <a class="trust-more" href="/sectores/">Ver sectores <span aria-hidden="true">→</span></a>
        </div>'''

def trust_bar(reviews=False, sectors=False, title="", area="", sector_label="Experiencia en sectores clave"):
    """Thin band: 4 fixed figures; optionally the sector carousel (§2.1), a small heading and the page's area line (§2.6.3)."""
    # TODO [CONFIRM]: "+25 años" pendiente de decisión (ver documento, sección 1.5)
    strip = f"\n        {reviews_strip()}" if reviews else ""
    figures = '''<ul class="trust-figures">
          <li><strong>+25</strong><span>años de experiencia de nuestro equipo</span></li>
          <li><strong>+450</strong><span>casos de éxito en causas legales</span></li>
          <li><strong>+80</strong><span>proyectos públicos y privados</span></li>
          <li><strong>2</strong><span>países: Colombia y Estados Unidos</span></li>
        </ul>'''
    head = f'<h2 class="trust-title">{title}</h2>' if title else ""
    line = f'<p class="trust-area">{area}</p>' if area else ""
    main = f'<div class="trust-main">{head}{figures}{line}</div>'
    inner = f'<div class="trust-grid">{main}\n        {sector_carousel(sector_label)}</div>' if sectors else main
    return f'''    <section class="trust{" has-sectors" if sectors else ""}" aria-label="G&amp;M en cifras">
      <div class="container">
        {inner}{strip}
      </div>
    </section>'''

def section_head(eyebrow, h2, intro="", left=False):
    p = f"<p>{intro}</p>" if intro else ""
    eb = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    return f'<header class="section-head{" left" if left else ""} reveal">{eb}<h2>{h2}</h2>{p}</header>'

def cards(items, cols=3, icon_name=None, cls=""):
    out = []
    for it in items:
        h3, text = it[0], it[1]
        ic = icon(it[2]) if len(it) > 2 and it[2] else (icon(icon_name) if icon_name else "")
        out.append(f'<article class="card reveal">{ic}<h3>{h3}</h3><p>{text}</p></article>')
    return f'<div class="grid grid-{cols}{" " + cls if cls else ""}">{"".join(out)}</div>'

def features(items, cols=4, hl="h3"):
    """Compact icon list with no boxes (§2.2, §2.6.1): icon, title and one line each."""
    lis = "".join(f'<li class="reveal">{icon(ic)}<{hl}>{t}</{hl}><p>{p}</p></li>' for t, p, ic in items)
    return f'<ul class="features features-{cols}">{lis}</ul>'

def steps(items, hl="h3"):
    """Timeline (doc §6): an ordered list; CSS draws the line and the numbered circles."""
    lis = "".join(f'<li style="--i:{i}"><span class="step-num" aria-hidden="true">{i + 1}</span><{hl}>{h}</{hl}><p>{p}</p></li>'
                  for i, (h, p) in enumerate(items))
    return f'<ol class="timeline reveal" style="--n:{len(items)}">{lis}</ol>'

def why_items(area_phrase):
    """Wave 3 §3.3: short lines (about 12 words) so each reason can be read while the carousel shows it."""
    return [
        ("Primera consulta sin costo", "Le explicamos su caso y sus opciones, nos contrate o no.", "chat"),
        ("Honorarios claros y a la medida", "Propuesta por escrito desde el inicio. Sin costos sorpresa.", "money"),
        ("Comunicación directa y constante", "Usted habla con su abogado y recibe avances periódicos.", "people"),
        ("Especialistas y magísteres", f"Abogados especialistas y con maestría en {area_phrase}.", "scale"),
        ("Su empresa siempre al día", "Le avisamos de los cambios normativos que le afectan.", "doc"),
        ("Ágiles y adaptables", "Tiempos de respuesta definidos, para empresas de todo tamaño.", "clock"),
    ]

WHY_HOME = [
    ("Enfoque preventivo", "Anticipamos los riesgos legales y fiscales antes de que sean conflictos.", "shield"),
    ("Especialistas y magísteres", "Maestrías en derecho público, tributario, laboral, penal y comercial.", "scale"),
    ("Experiencia litigando contra el Estado", "Contratación estatal y defensa frente a entidades públicas.", "estatal"),
    ("Presencia en Colombia y EE. UU.", "Sede en Bogotá, cobertura nacional y presencia en Florida.", "globe"),
]

def why_method(reasons, method, why_label, method_title="", why_hl="h4", label_tag="h3"):
    """Wave 3: the "Por qué G&M" carousel (autoplay 3.5 s, no progress line; same behavior as the sectors), centered,
    with the method below as the usual horizontal timeline (vertical under 900 px). Every reason stays in the HTML."""
    n = len(reasons)
    slides = "".join(f'''
              <div class="slide sector why-slide" role="group" aria-roledescription="diapositiva" aria-label="Razón {i + 1} de {n}">{icon(ic)}<div><{why_hl}>{t}</{why_hl}><p>{txt}</p></div></div>'''
        for i, (t, txt, ic) in enumerate(reasons))
    mtitle = f'<h3 class="sub-head reveal">{method_title}</h3>' if method_title else ""
    return f'''<div class="why-col reveal">
          <{label_tag} class="mini-h2">{why_label}</{label_tag}>
          <div class="carousel why-carousel" data-autoplay="3500" role="region" aria-roledescription="carrusel" aria-label="Por qué elegir a G&amp;M">
            <div class="carousel-track" tabindex="0">{slides}
            </div>
          </div>
        </div>
        {mtitle}
        {steps(method, "h4")}'''

def service_why(h2, benefits, area_phrase, method, alt=False, eyebrow="Prevención", after_benefits=""):
    """Merged section (§2.6.1, row 6; wave 3): a) 4 benefits, b) why-G&M carousel, c) the method below it."""
    return f'''    <section class="section{" section-alt" if alt else ""}" id="por-que">
      <div class="container">
        {section_head(eyebrow, h2)}
        {features(benefits, 4)}{after_benefits}
        {why_method(why_items(area_phrase), method, "¿Por qué contratar a G&amp;M?", "Cómo trabajamos")}
      </div>
    </section>'''

def photo_img(m):
    if not m["photo"]:
        return ""
    return f'<img src="/img/equipo/{m["photo"]}" alt="{html.escape(m["alt"])}" width="700" height="500" loading="lazy" onerror="this.remove()">'

def member_card(key, link_areas=True, anchor=False):
    m = TEAM[key]
    img = photo_img(m)
    areas = ""
    if link_areas:
        tags = "".join(f'<a href="{SERVICES[a][0]}">{SERVICES[a][2]}</a>' for a in m["areas"])
        areas = f'<div class="areas">{tags}</div>'
    aid = f' id="{m["slug"]}"' if anchor else ""
    return f'''<article class="member reveal"{aid}>
            <div class="photo" data-initials="{m["initials"]}">{img}</div>
            <div class="member-body">
              <h3>{m["name"]}</h3>
              <p class="role">{m["title"]}</p>
              <p>{m["bio"]}</p>
              {areas}
            </div>
          </article>'''

def carousel_card(key, i, n):
    m = TEAM[key]
    who = "Abogada" if key in FEMALE else "Abogado"
    return f'''<article class="slide lawyer" role="group" aria-roledescription="diapositiva" aria-label="{who} {i} de {n}">
            <div class="photo" data-initials="{m["initials"]}">{photo_img(m)}</div>
            <div class="lawyer-body">
              <h3>{m["name"]}</h3>
              <p class="area">{m["title"]}</p>
              <p class="cred">{m["cred"]}</p>
              <a class="more" href="/equipo/#{m["slug"]}">Ver perfil <span aria-hidden="true">→</span><span class="sr-only"> de {m["name"]}</span></a>
            </div>
          </article>'''

def team_carousel(keys):
    """Lawyer carousel (doc §5): the area's lawyers first, then the rest of the team."""
    order = list(keys) + [k for k in TEAM_ORDER if k not in keys]
    n = len(order)
    cards_html = "\n          ".join(carousel_card(k, i + 1, n) for i, k in enumerate(order))
    return f'''<div class="carousel reveal" role="region" aria-roledescription="carrusel" aria-label="Equipo de abogados">
          <div class="carousel-track" tabindex="0">
          {cards_html}
          </div>
        </div>
        <p class="center" style="margin-top:2rem"><a href="/equipo/" class="btn btn-secondary">Conozca a todo el equipo</a></p>'''

def team_section(keys, h2, alt=False, intro=""):
    return f'''    <section class="section{" section-alt" if alt else ""}">
      <div class="container">
        {section_head("Equipo", h2, intro)}
        {team_carousel(keys)}
      </div>
    </section>'''

def reviews_section(alt=False):
    """§2.7: SociableKIT widget at full width (its own header shows the rating). It loads near the section (js/main.js)."""
    return f'''    <section class="section{" section-alt" if alt else ""}" id="resenas">
      <div class="container">
        {section_head("Testimonios", "Lo que dicen nuestros clientes")}
        <div class="reviews-widget">
          <div class="sk-ww-google-reviews" data-embed-id="{SK_EMBED_ID}"></div>
        </div>
        <p class="reviews-link"><a href="{G_REVIEWS_URL}" target="_blank" rel="noopener">Ver todas las reseñas en Google <span aria-hidden="true">→</span></a></p>
      </div>
    </section>'''

def guide_link(q):
    """§7.3: an FAQ answer ends with a link to the article whose front matter names this question (faq_link)."""
    if q in GUIDES:
        GUIDES_USED.add(q)
        return f' <a class="guide-link" href="{GUIDES[q]}">Lea la guía completa <span aria-hidden="true">→</span></a>'
    return ""

def faq_section(h2, faqs, alt=False, draft=False, ids=None):
    ids = ids or {}
    items = "".join(f'''
          <details class="reveal"{f' id="{ids[q]}"' if q in ids else ""}><summary><h3>{q}</h3></summary><div class="answer"><p>{a}{guide_link(q)}</p></div></details>''' for q, a in faqs)
    if draft:
        items = "\n          <!-- BORRADOR: respuestas pendientes de validación por un abogado de la firma antes de publicar -->" + items
    return f'''    <section class="section{" section-alt" if alt else ""}" id="preguntas">
      <div class="container">
        {section_head("Preguntas frecuentes", h2)}
        <div class="faq">{items}
        </div>
      </div>
    </section>'''

# ---------------------------------------------------------------- blog module (§7)
def esc(s):
    return html.escape(str(s), quote=True)

CAT_AREA = {"comercial": "derecho comercial", "contratacion-estatal": "contratación estatal", "tributario": "derecho tributario",
            "laboral": "derecho laboral", "publico": "derecho público", "emprendimiento": "emprendimiento",
            "penal": "derecho penal", "extincion-de-dominio": "extinción de dominio"}
# §7.3: page -> (H2, categories in order of preference, tag shown first). None = latest from any category.
BLOG_MODULES = {
    "home": ("Guías legales para empresas: últimos artículos de nuestro blog", None, None),
    "comercial": ("Qué es el derecho comercial: esta y otras respuestas en nuestro blog", ["comercial", "emprendimiento"], None),
    "estatal": ("Liquidación del contrato estatal: esta y otras respuestas en nuestro blog", ["contratacion-estatal", "publico"], None),
    "tributario": ("Calendario tributario 2027: esta y otras guías en nuestro blog", ["tributario"], None),
    "dian": ("Cobro coactivo de la DIAN: esta y otras respuestas en nuestro blog", ["tributario"], "dian"),
    "laboral": ("Qué es un contrato laboral: esta y otras respuestas en nuestro blog", ["laboral"], None),
    "publico": ("Qué es un contrato público: esta y otras respuestas en nuestro blog", ["publico", "contratacion-estatal"], None),
    "empresa": ("Cómo crear una SAS en Colombia: esta y otras respuestas en nuestro blog", ["emprendimiento", "comercial"], None),
    "penal": ("Derecho penal en Colombia: guías en nuestro blog", ["penal", "extincion-de-dominio"], None),
    "extincion": ("Extinción de dominio: guías en nuestro blog", ["extincion-de-dominio", "penal"], None),
    "hub": ("Guías legales por área: últimos artículos", None, None),
    "sectores": ("Artículos para su sector", None, None),
    "404": ("Quizá le interese", None, None),
}

def pick_posts(cats, tag=None, n=3, exclude=()):
    """Articles of the page's categories (tagged ones first), then the related categories (§7.4)."""
    if not cats:
        return [a for a in ARTICLES if a["url"] not in exclude][:n]
    order = list(cats) + [r for r in B.CATEGORIES[cats[0]]["related"] if r not in cats]
    out = []
    for c in order:
        arts = [a for a in CAT_ARTS[c] if a["url"] not in exclude]
        if tag:
            arts = [a for a in arts if tag in a["tags"]] + [a for a in arts if tag not in a["tags"]]
        out += [a for a in arts if a not in out]
    return out[:n]

def post_card(a, hl="h3"):
    """§7.1: the whole card is clickable (the title link is stretched over it); empty alt, the title says it."""
    return f'''<article class="post-card">
            <img src="/img/blog/{esc(a["image"])}" alt="" width="1200" height="675" loading="lazy" decoding="async">
            <div class="post-card-body">
              <p class="post-tag">{B.CATEGORIES[a["category"]]["name"]}</p>
              <{hl}><a href="{a["url"]}">{esc(a["title"])}</a></{hl}>
              <p class="post-excerpt">{esc(a["excerpt"])}</p>
              <p class="post-meta"><time datetime="{a["published"].isoformat()}">{B.date_short(a["published"])}</time> · {a["minutes"]} min</p>
            </div>
          </article>'''

def blog_module(key, alt=False):
    """Three article cards before the form or the final call to action. No articles: nothing (never placeholders)."""
    if not BLOG_ON:
        return ""
    h2, cats, tag = BLOG_MODULES[key]
    posts = pick_posts(cats, tag)
    if not posts:
        return ""
    if cats and CAT_ARTS[cats[0]]:
        more = f'<a href="/blog/{cats[0]}/">Ver todos los artículos de {CAT_AREA[cats[0]]} <span aria-hidden="true">→</span></a>'
    else:
        more = '<a href="/blog/">Ver todos los artículos del blog <span aria-hidden="true">→</span></a>'
    cards_html = "\n          ".join(post_card(a) for a in posts)
    return f'''
    <section class="section{" section-alt" if alt else ""}" id="blog">
      <div class="container">
        {section_head("Blog", h2, "Artículos especializados escritos por nuestros abogados.")}
        <div class="post-grid post-row">
          {cards_html}
        </div>
        <p class="post-more">{more}</p>
      </div>
    </section>'''

def topic_link(text, keyword, fallback=""):
    """§7.3 (Laboral "Temas frecuentes"): link the topic to its article once it is published, else to the
    fallback anchor, else plain text. Never a broken link."""
    for a in ARTICLES:
        if B.plain(a["keyword"]) == B.plain(keyword):
            return f'<a href="{a["url"]}">{text}</a>'
    return f'<a href="{fallback}">{text}</a>' if fallback else text

def cta_band(h2, text, primary=("Agendar consulta", "/inicio/contacto/#formulario"), wa_msg=None):
    sec = ""
    if wa_msg:
        sec = f'<a href="{wa_link(wa_msg)}" class="btn btn-secondary btn-lg" target="_blank" rel="noopener">Escríbanos por WhatsApp</a>'
    return f'''    <section class="cta-band on-dark">
      <div class="container">
        <h2>{h2}</h2>
        <p>{text}</p>
        <div class="actions"><a href="{primary[1]}" class="btn btn-primary btn-lg">{primary[0]}</a>{sec}</div>
      </div>
    </section>'''

FORM_N = [0]
def form(area_label, h2, intro, button, alt=True, short=False, preselect=None, section_id="formulario", related_keys=None, related_note=""):
    FORM_N[0] += 1
    n = FORM_N[0]
    if short:
        situ = "".join(f"<option>{o}</option>" for o in ["Deuda de impuestos", "Cobro coactivo", "Embargo", "Denuncia penal", "Otro"])
        fields = f'''
          <div class="row">
            <div><label for="f{n}-nombre">Nombre <span class="req">*</span></label>
            <input id="f{n}-nombre" name="nombre" type="text" autocomplete="name" required></div>
            <div><label for="f{n}-cel">Celular <span class="req">*</span></label>
            <input id="f{n}-cel" name="celular" type="tel" autocomplete="tel" required></div>
          </div>
          <label for="f{n}-sit">¿Cuál es su situación? <span class="req">*</span></label>
          <select id="f{n}-sit" name="situacion" required>{situ}</select>
          <label for="f{n}-msg">Cuéntenos brevemente su caso</label>
          <textarea id="f{n}-msg" name="mensaje" rows="3"></textarea>'''
    else:
        opts = "".join(f'<option{" selected" if o == preselect else ""}>{o}</option>' for o in AREA_OPTIONS)
        fields = f'''
          <div class="row">
            <div><label for="f{n}-nombre">Nombre <span class="req">*</span></label>
            <input id="f{n}-nombre" name="nombre" type="text" autocomplete="name" required></div>
            <div><label for="f{n}-cel">Celular <span class="req">*</span></label>
            <input id="f{n}-cel" name="celular" type="tel" autocomplete="tel" required></div>
          </div>
          <div class="row">
            <div><label for="f{n}-mail">Correo <span class="req">*</span></label>
            <input id="f{n}-mail" name="correo" type="email" autocomplete="email" required></div>
            <div><label for="f{n}-emp">Empresa</label>
            <input id="f{n}-emp" name="empresa" type="text" autocomplete="organization"></div>
          </div>
          <label for="f{n}-area">Área de interés</label>
          <select id="f{n}-area" name="area">{opts}</select>
          <label for="f{n}-msg">Mensaje <span class="req">*</span></label>
          <textarea id="f{n}-msg" name="mensaje" rows="4" required></textarea>'''
    rel = ""
    if related_note:
        rel = f'''
        <div class="form-related reveal"><p>{related_note}</p></div>'''
    elif related_keys:
        rel = f'''
        <div class="form-related reveal"><h3>Servicios relacionados</h3>{related(related_keys)}</div>'''
    return f'''    <section class="section{" section-alt" if alt else ""}" id="{section_id}">
      <div class="container narrow">
        {section_head("Contacto", h2, intro)}
        <form class="form js-contact reveal" data-area="{area_label}" novalidate>{fields}
          <label class="consent"><input type="checkbox" name="autorizacion" required> <span>Autorizo el tratamiento de mis datos personales conforme a la <a href="/politica-de-tratamiento-de-datos/" target="_blank">Política de Tratamiento de Datos</a>. <span class="req">*</span></span></label>
          <p class="form-error" role="alert" hidden>Por favor complete los campos obligatorios (*) y acepte la política de datos.</p>
          <div class="form-actions">
            <button type="submit" class="btn btn-primary" data-channel="whatsapp">{button}</button>
            <button type="submit" class="btn btn-secondary" data-channel="email">Enviar por correo</button>
          </div>
          <p class="form-note">Al enviar, se abrirá WhatsApp o su correo con el mensaje listo. También puede llamarnos al <a href="tel:{PHONE_TEL}">{PHONE_TXT}</a>.</p>
        </form>{rel}
      </div>
    </section>'''

# Hero photos (doc §4): name in img/hero/, overlay colour, object-position (subject placement)
HERO_IMAGES = {
    "inicio": ("hero-inicio", "navy", "62% 50%"),
    "comercial": ("hero-derecho-comercial", "navy", "50% 50%"),
    "estatal": ("hero-contratacion-estatal", "navy", "45% 40%"),
    "tributario": ("hero-derecho-tributario", "black", "50% 45%"),
    "dian": ("hero-dian", "wine", "50% 50%"),
    "laboral": ("hero-derecho-laboral", "wine", "50% 50%"),
    "publico": ("hero-derecho-publico", "navy", "50% 45%"),
}

def hero_img(key):
    name, overlay, pos = HERO_IMAGES[key]
    srcset = ", ".join(f"/img/hero/{name}-{w}.webp {w}w" for w in (1000, 1600, 2400))
    img = (f'<img src="/img/hero/{name}-1600.webp" srcset="{srcset}" sizes="100vw" width="2400" height="1350" '
           f'alt="" fetchpriority="high" decoding="async" style="object-position:{pos}">')
    return f" hero-image overlay-{overlay} on-dark", img

# Third-section background photos (wave 4): name in img/fondos/, overlay colour (same as the page's hero), object-position,
# optional overlay opacity (default .84, css/style.css)
SECTION_PHOTOS = {
    "inicio": ("fondo-inicio", "navy", "50% 50%"),
    "comercial": ("fondo-comercial", "navy", "50% 50%"),
    "estatal": ("fondo-contratacion-estatal", "navy", "50% 50%"),
    "tributario": ("fondo-tributario", "black", "50% 50%"),
    "dian": ("fondo-dian", "wine", "50% 50%", .9),  # light photo: stronger overlay
    "laboral": ("fondo-laboral", "wine", "50% 50%"),
    "publico": ("fondo-publico", "navy", "50% 40%"),
    "penal": ("fondo-penal", "navy", "50% 50%"),
    "extincion": ("fondo-extincion-de-dominio", "navy", "50% 50%"),
    "crear": ("fondo-crear-empresa", "navy", "50% 50%"),
}

def photo_section(key, id_=""):
    """Opening tag of a section with a background photo, colour overlay and parallax (main.js)."""
    name, overlay, pos, *shade = SECTION_PHOTOS[key]
    style = f' style="--shade:{shade[0]}"' if shade else ""
    srcset = ", ".join(f"/img/fondos/{name}-{w}.webp {w}w" for w in (1000, 1600, 2400))
    idattr = f' id="{id_}"' if id_ else ""
    return (f'<section class="section section-alt section-photo overlay-{overlay} on-dark"{idattr}{style}>\n'
            f'      <img class="section-bg" src="/img/fondos/{name}-1600.webp" srcset="{srcset}" sizes="100vw" '
            f'width="2400" height="1350" alt="" loading="lazy" decoding="async" style="object-position:{pos}">')

def hero_rating(href):
    ext = ' target="_blank" rel="noopener"' if href.startswith("http") else ""
    return f'<p class="hero-rating"><a href="{href}"{ext}>{STARS} <strong>{G_RATING}</strong> · {G_COUNT} reseñas en Google</a></p>'

def hero(eyebrow, h1, sub_html, ctas_html, trail=None, aside="", cls="hero", image=None, rating=None):
    """rating: "#resenas" on Home; on service pages the Google profile (no reviews section there)."""
    bc = breadcrumb_html(trail) if trail else ""
    rt = ("\n          " + hero_rating(rating)) if rating else ""
    img = ""
    if image:
        extra, img = hero_img(image)
        cls = "hero" + extra
        img = "\n      " + img
    if aside:
        return f'''    <section class="{cls}">{img}
      <div class="container hero-grid">
        <div>
          {bc}
          <p class="eyebrow">{eyebrow}</p>
          <h1>{h1}</h1>
          {sub_html}
          <div class="actions">{ctas_html}</div>{rt}
        </div>
        {aside}
      </div>
    </section>'''
    wrap = '<div class="container"><div class="hero-text">' if image else '<div class="container narrow">'
    close = "</div></div>" if image else "</div>"
    return f'''    <section class="{cls}">{img}
      {wrap}
        {bc}
        <p class="eyebrow">{eyebrow}</p>
        <h1>{h1}</h1>
        {sub_html}
        <div class="actions">{ctas_html}</div>{rt}
      {close}
    </section>'''

def btn(text, href, kind="primary", ext=False):
    t = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a href="{href}" class="btn btn-{kind} btn-lg"{t}>{text}</a>'

def free_consult_card(points):
    lis = "".join(f"<li>{p}</li>" for p in points)
    return f'''<aside class="hero-card reveal" aria-label="Primera consulta sin costo">
          <h2>Primera asesoría sin costo</h2>
          <ul>{lis}</ul>
          <a href="/inicio/contacto/#formulario" class="btn btn-primary" style="width:100%">Agendar consulta</a>
        </aside>'''

def case_block(title, figures, text, alt=True):
    figs = "".join(f"<div><strong>{n}</strong><span>{l}</span></div>" for n, l in figures)
    return f'''    <section class="section{" section-alt" if alt else ""}">
      <div class="container">
        <article class="case reveal">
          <div class="case-figures">{figs}</div>
          <div>
            <span class="badge">Caso de éxito</span>
            <h2>{title}</h2>
            <p>{text}</p>
          </div>
        </article>
      </div>
    </section>'''

def related(keys):
    links = "".join(f'<a href="{SERVICES[k][0]}">{SERVICES[k][1]}</a>' for k in keys)
    return f'<div class="related">{links}</div>'

def svc_trail(key, name=None):
    return [("Inicio", "/"), ("Servicios", HUB), (name or SERVICES[key][1], SERVICES[key][0])]

pages = []

# ================================================================ 4.1 INICIO
# Home practice areas: (key, title, full text, short line). On phones (<600 px) the card turns into a
# compact row that shows the short line; the full text stays in the HTML (wave 2 §2.4).
areas_home = [
    ("comercial", "Derecho Comercial y Societario", "Contratos, sociedades, propiedad intelectual y litigios comerciales. Protegemos sus negocios desde su estructuración hasta su defensa.", "Contratos, sociedades y litigios comerciales."),
    ("estatal", "Contratación Estatal", "Acompañamos a contratistas del Estado en licitaciones, ejecución, reclamaciones por desequilibrio económico y liquidación de contratos.", "Licitaciones, ejecución y liquidación de contratos."),
    ("tributario", "Derecho Tributario", "Planeación tributaria, defensa ante la DIAN y Secretarías de Hacienda, acuerdos de pago y cobro coactivo.", "Planeación tributaria y defensa ante la DIAN."),
    ("laboral", "Derecho Laboral", "Contratos, despidos, negociación sindical, seguridad social y litigio laboral para empresas.", "Contratos, despidos y litigio laboral."),
    ("publico", "Derecho Público y Administrativo", "Defensa en procesos disciplinarios y sancionatorios, demandas contra el Estado y acciones constitucionales.", "Procesos disciplinarios y demandas contra el Estado."),
    ("empresa", "Crear su Empresa", "Constituimos su sociedad, la registramos ante la DIAN y la SIC, y preparamos sus contratos y políticas básicas.", "Constitución, registros y contratos básicos."),
]
area_cards = "".join(
    f'<a class="card reveal" href="{SERVICES[k][0]}">{icon(k)}<h3>{h}</h3><p><span class="long">{t}</span><span class="short">{sh}</span></p><span class="more">Ver servicio →</span></a>'
    for k, h, t, sh in areas_home)

SECTORS = [
    ("infra", "Infraestructura", "Contratos de obra, suministro e interventoría; controversias con entidades públicas y contratistas."),
    ("licores", "Licores", "Acompañamiento contractual y regulatorio en producción, distribución y comercialización."),
    ("tecnologia", "Tecnología", "Contratos de desarrollo, licenciamiento y servicios tecnológicos; protección de intangibles."),
    ("manufactura", "Manufactura", "Suministro, distribución y colaboración empresarial; riesgos en la cadena productiva."),
]
# One line per sector for the carousel in the trust band (wave 2 §2.1); the full text is on /sectores/
SECTOR_LINES = {
    "infra": "Contratos de obra, suministro e interventoría.",
    "licores": "Producción, distribución y comercialización.",
    "tecnologia": "Desarrollo, licenciamiento y protección de intangibles.",
    "manufactura": "Suministro, distribución y cadena productiva.",
}
METHOD_SHORT = [
    ("Diagnóstico", "Evaluamos la situación legal de su empresa."),
    ("Inmersión en su negocio", "Entendemos su modelo, su mercado y su contexto."),
    ("Estrategia a la medida", "Diseñamos un plan y los instrumentos jurídicos adecuados."),
    ("Implementación", "Ejecutamos cada acción con tiempos y responsables definidos."),
    ("Seguimiento y optimización", "Evaluamos resultados y ajustamos la estrategia."),
]
# Same 4 steps on Comercial, Laboral and Público (wave 2 §2.6.4)
METHOD_SERVICE = [("Diagnóstico", "Revisamos su situación y sus documentos."), ("Estrategia", "Le proponemos el camino y los instrumentos adecuados."), ("Ejecución", "Redactamos, negociamos, tramitamos o litigamos."), ("Seguimiento", "Le mantenemos informado y ajustamos cuando es necesario.")]

# Wave 2 §2.2 order: hero + rating, trust band + sectors, areas, reviews, team, why + method, call to action
home_body = f'''{hero("Consultores Jurídicos · Bogotá y Estados Unidos",
    "Abogados: comercial, tributario, laboral y público",
    '<p class="tagline">Anticipar el riesgo cuesta menos que resolver el conflicto.</p><p class="lead">Acompañamos a empresas y empresarios desde la estructuración de su negocio hasta su defensa judicial, en Colombia y Estados Unidos.</p>',
    btn("Agende su primera consulta sin costo", "/inicio/contacto/#formulario") + btn("Escríbanos por WhatsApp", wa_link("Hola, quiero información sobre los servicios de G&M Consultores Jurídicos."), "secondary", True),
    image="inicio", rating="#resenas")}
{trust_bar(sectors=True)}

    {photo_section("inicio", "servicios")}
      <div class="container">
        {section_head("Servicios", "Áreas de práctica", "Asesoría preventiva, acompañamiento y defensa en los asuntos legales que más impactan a su empresa.")}
        <div class="grid grid-3 area-list">{area_cards}</div>
        <p class="note center">¿Tiene una deuda, un embargo o un proceso con la DIAN? <a href="/abogado-tributario-dian/">Vea cómo le ayudamos</a>.<br>¿Un proceso penal o de extinción de dominio? Conozca nuestra <a href="/abogado-penal/">defensa penal</a> y en <a href="/abogado-extincion-de-dominio/">extinción de dominio</a>.</p>
      </div>
    </section>

{reviews_section()}
{team_section(TEAM_ORDER, "Nuestro equipo", alt=True, intro="Abogados magísteres y especialistas. Cada caso cuenta con un abogado responsable y el respaldo de todo el equipo.")}

    <section class="section" id="metodo">
      <div class="container">
        {section_head("Cómo trabajamos", "Por qué G&amp;M")}
        {why_method(WHY_HOME, METHOD_SHORT, "Razones para elegirnos", "Nuestro método", why_hl="h3", label_tag="p")}
      </div>
    </section>

{blog_module("home", alt=True)}
{cta_band("¿Tiene una decisión con impacto legal o fiscal?", "Hablemos antes de que se convierta en un conflicto.", wa_msg="Hola, quiero agendar una consulta con G&M Consultores Jurídicos.")}
'''
pages.append(page("/", "Firma de Abogados para Empresas en Bogotá | G&amp;M Consultores",
    "Abogados en derecho comercial, tributario, laboral y público. Prevenimos riesgos y defendemos a su empresa en Colombia y EE. UU. Primera consulta gratis.",
    "/", home_body,
    [legal_service_schema(),
     {"@type": "WebSite", "@id": DOMAIN + "/#web", "url": DOMAIN + "/", "name": "G&M Consultores Jurídicos", "inLanguage": "es-CO", "publisher": {"@id": ORG_ID}}],
    "Hola, quiero información sobre los servicios de G&M Consultores Jurídicos."))

# ================================================================ SERVICIOS (hub, doc "1st index SEO" §2.1)
trail = [("Inicio", "/"), ("Servicios", HUB)]
hub_items = [
    ("comercial", "Derecho Comercial y Societario", "Contratos, sociedades, propiedad intelectual y litigios comerciales. Protegemos sus negocios desde su estructuración hasta su defensa."),
    ("estatal", "Contratación Estatal", "Acompañamos a contratistas del Estado en licitaciones, ejecución, reclamaciones por desequilibrio económico y liquidación de contratos."),
    ("tributario", "Derecho Tributario", "Planeación tributaria, defensa ante la DIAN y Secretarías de Hacienda, acuerdos de pago y cobro coactivo."),
    ("dian", "Defensa y acuerdos con la DIAN", "Acuerdos de pago, defensa en cobro coactivo y embargos, y acompañamiento en situaciones penales tributarias."),
    ("laboral", "Derecho Laboral", "Contratos, despidos, negociación sindical, seguridad social y litigio laboral para empresas."),
    ("publico", "Derecho Público y Administrativo", "Defensa en procesos disciplinarios y sancionatorios, demandas contra el Estado y acciones constitucionales."),
    ("penal", "Derecho Penal", "Defensa penal desde la citación de la Fiscalía hasta el juicio, delitos tributarios y económicos, y representación de víctimas."),
    ("extincion", "Extinción de Dominio", "Defensa de sus bienes y su empresa en procesos de extinción de dominio, medidas cautelares y terceros de buena fe."),
    ("empresa", "Crear su Empresa", "Constituimos su sociedad, la registramos ante la DIAN y la SIC, y preparamos sus contratos y políticas básicas."),
]
hub_cards = "".join(
    f'<a class="card reveal" href="{SERVICES[k][0]}">{icon("shield" if k == "dian" else k)}<h3>{h}</h3><p>{t}</p><span class="more">Ver servicio →</span></a>'
    for k, h, t in hub_items)
hub_body = f'''{hero("Servicios", "Servicios legales en Bogotá para empresas y comercios",
    '<p class="lead">Somos una firma de abogados con sede en Bogotá que asesora, acompaña y defiende a empresas y empresarios en Colombia y Estados Unidos. Conozca nuestras áreas de práctica y agende una primera consulta sin costo.</p>',
    btn("Agende su primera consulta sin costo", CONTACT + "#formulario") + btn("Escríbanos por WhatsApp", wa_link("Hola, quiero información sobre los servicios de G&M Consultores Jurídicos."), "secondary", True), trail)}

    <section class="section">
      <div class="container">
        {section_head("Áreas de práctica", "Nuestros servicios legales", "Asesoría preventiva, acompañamiento y defensa en los asuntos legales que más impactan a su empresa.")}
        <div class="grid grid-3">{hub_cards}</div>
      </div>
    </section>

    <section class="section section-alt" style="padding:2.5rem 0">
      <div class="container">
        {reviews_strip()}
      </div>
    </section>

{blog_module("hub", alt=False)}
{cta_band("¿No sabe qué servicio necesita?", "Cuéntenos su caso y le orientamos en una primera consulta sin costo.", wa_msg="Hola, quiero información sobre los servicios de G&M Consultores Jurídicos.")}
'''
pages.append(page(HUB, "Servicios Legales en Bogotá | Abogados G&amp;M Consultores",
    "Servicios legales en Bogotá: comercial, tributario, laboral, público, penal, extinción de dominio y contratación estatal. Primera consulta sin costo.",
    HUB, hub_body,
    [legal_service_schema(), breadcrumb_schema(trail),
     {"@type": "CollectionPage", "url": DOMAIN + HUB, "name": "Servicios legales en Bogotá", "about": {"@id": ORG_ID},
      "hasPart": [{"@type": "WebPage", "url": DOMAIN + SERVICES[k][0], "name": h} for k, h, _ in hub_items]}],
    "Hola, quiero información sobre los servicios de G&M Consultores Jurídicos."))

# ================================================================ 4.2 NOSOTROS
METHOD_FULL = [
    ("Diagnóstico", "Evaluamos el estado legal de su empresa en lo comercial, tributario, laboral y en su relación con la administración pública."),
    ("Inmersión en el negocio", "Entendemos su modelo, su mercado y su contexto para proponer soluciones alineadas con sus objetivos."),
    ("Planificación estratégica", "Diseñamos un plan y los instrumentos jurídicos que optimizan su posición legal y fiscal."),
    ("Implementación", "Ejecutamos cada acción de la estrategia con tiempos y responsables definidos."),
    ("Optimización", "Evaluamos resultados y ajustamos para asegurar que la estrategia cumpla su objetivo."),
]
trail = [("Inicio", "/"), ("Quiénes somos", "/nosotros/")]
nos_body = f'''{hero("Nosotros", "Quiénes somos: G&amp;M Consultores Jurídicos",
    '<p class="lead">Firma de abogados con visión corporativa que orienta y acompaña a las empresas en sus asuntos comerciales, tributarios, laborales y frente a la administración pública, con un enfoque preventivo e innovador del derecho en el contexto de los negocios.</p>',
    btn("Agendar consulta", "/inicio/contacto/#formulario") + btn("Conozca al equipo", "/equipo/", "secondary"), trail)}

    <section class="section">
      <div class="container split">
        <div class="reveal">
          <p class="eyebrow">La firma</p>
          <h2>Aliados legales de su negocio</h2>
          <p>Somos una firma de consultoría jurídica con sede en Bogotá y presencia en Estados Unidos. Acompañamos a empresas y empresarios en las decisiones con impacto legal y fiscal, desde la estructuración de un negocio hasta su defensa judicial.</p>
          <p>Nuestra promesa se resume en tres palabras: <strong>confianza, seguridad y tranquilidad</strong>.</p>
        </div>
        <div class="grid grid-2">
          <article class="card reveal">{icon("target")}<h3>Misión</h3><p>Brindar confianza, seguridad y tranquilidad legal a empresas y emprendedores, con servicios jurídicos del más alto nivel profesional que protejan y impulsen el crecimiento de su negocio.</p></article>
          <article class="card reveal">{icon("globe")}<h3>Visión</h3><p>Ser la primera opción de las empresas y emprendedores que buscan soluciones legales con resultados sostenibles en el largo plazo.</p></article>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Valores", "Nuestros valores")}
        <div class="grid grid-3">
          <article class="card reveal">{icon("shield")}<h3>Confianza</h3><p>Actuamos con transparencia y ética profesional en cada asunto que nos confían.</p></article>
          <article class="card reveal">{icon("scale")}<h3>Seguridad</h3><p>Construimos soluciones jurídicas sólidas que protegen a su empresa y su patrimonio.</p></article>
          <article class="card reveal">{icon("clock")}<h3>Tranquilidad</h3><p>Le mantenemos informado para que se concentre en su negocio mientras cuidamos lo legal.</p></article>
          <article class="card reveal">{icon("target")}<h3>Excelencia</h3><p>Trabajamos con rigor técnico y actualización permanente en cada área del derecho.</p></article>
          <article class="card reveal">{icon("comercial")}<h3>Visión de negocio</h3><p>Entendemos el contexto empresarial y proponemos soluciones prácticas, no solo jurídicas.</p></article>
        </div>
      </div>
    </section>

    <section class="section" id="metodo">
      <div class="container">
        {section_head("Cómo trabajamos", "Nuestro método")}
        {steps(METHOD_FULL)}
        <p class="center lead" style="margin-top:2rem"><em>No solo somos asesores legales: somos aliados estratégicos de su negocio.</em></p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Presencia", "Presencia en Colombia y Estados Unidos")}
        <div class="grid grid-2">
          <article class="card reveal">{icon("comercial")}<h3>Colombia: oficina Bogotá</h3><p>{ADDRESS_1}, {ADDRESS_2}.<br>Tel. / WhatsApp: <a href="tel:{PHONE_TEL}">{PHONE_TXT}</a><br>{HOURS}<br>Atención presencial en Bogotá y remota en todo el país.</p></article>
          <article class="card reveal">{icon("globe")}<h3>Estados Unidos: Hollywood, Florida</h3><p>A través de G&amp;M Consulting BPO acompañamos a empresas e inversionistas con negocios entre Estados Unidos y Colombia.<br>Tel. / WhatsApp: <a href="tel:{US_PHONE_TEL}">{US_PHONE_TXT}</a><br><a href="mailto:{US_EMAIL}">{US_EMAIL}</a></p></article>
        </div>
      </div>
    </section>

{trust_bar()}

{cta_band("Hablemos de su empresa", "Agende una primera consulta sin costo con nuestro equipo.", wa_msg="Hola, quiero agendar una consulta con G&M Consultores Jurídicos.")}
'''
pages.append(page("/nosotros/", "Quiénes Somos | G&amp;M Consultores Jurídicos",
    "Firma de abogados con visión corporativa, sede en Bogotá y presencia en EE. UU. Conozca nuestra misión, método y el equipo que acompaña a su empresa.",
    "/nosotros/", nos_body,
    [legal_service_schema(), breadcrumb_schema(trail),
     {"@type": "AboutPage", "url": DOMAIN + "/nosotros/", "about": {"@id": ORG_ID}}],
    "Hola, quiero información sobre G&M Consultores Jurídicos."))

# ================================================================ 4.3 EQUIPO
trail = [("Inicio", "/"), ("Equipo", "/equipo/")]
person_schema = []
for k in TEAM_ORDER:
    m = TEAM[k]
    p = {"@type": "Person", "name": m["name"], "jobTitle": "Abogado" if not m["name"].startswith(("Gloria", "Leidy", "María")) else "Abogada",
         "description": html.unescape(m["bio"].replace("<em>", "").replace("</em>", "")),
         "worksFor": {"@id": ORG_ID}}
    if m["photo"]:
        p["image"] = f"{DOMAIN}/img/equipo/{m['photo']}"
    if m.get("alumni") and k == "rodriguez":
        p["alumniOf"] = {"@type": "CollegeOrUniversity", "name": m["alumni"]}
    person_schema.append(p)
eq_cards = "\n          ".join(member_card(k, anchor=True) for k in TEAM_ORDER)
eq_body = f'''{hero("Equipo", "Nuestro equipo de abogados",
    '<p class="lead">Somos un equipo de abogados magísteres y especialistas que combina experiencia en litigio, contratación pública, derecho tributario, laboral y penal. Cada caso cuenta con un abogado responsable y el respaldo de todo el equipo.</p>',
    btn("Agendar consulta", "/inicio/contacto/#formulario"), trail)}

    <section class="section">
      <div class="container">
        <div class="team-grid">
          {eq_cards}
        </div>
      </div>
    </section>

{cta_band("¿Quiere hablar con uno de nuestros abogados?", "Cuéntenos su caso y le pondremos en contacto con el abogado del área.", wa_msg="Hola, quiero hablar con un abogado de G&M Consultores Jurídicos.")}
'''
pages.append(page("/equipo/", "Nuestro Equipo de Abogados | G&amp;M Consultores Jurídicos",
    "Conozca a los abogados de G&amp;M: magísteres y especialistas en derecho público, tributario, laboral, penal y comercial, con más de 20 años de experiencia.",
    "/equipo/", eq_body, [legal_service_schema(), breadcrumb_schema(trail)] + person_schema,
    "Hola, quiero hablar con un abogado de G&M Consultores Jurídicos."))

# ================================================================ 4.4 COMERCIAL
trail = svc_trail("comercial", "Derecho Comercial")
faq_com = [
    ("¿Qué es el derecho comercial?", "Es la rama del derecho que regula los actos de comercio, los comerciantes, las sociedades y los contratos mercantiles. En Colombia se rige principalmente por el Código de Comercio."),
    ("¿Qué tipo de sociedad me conviene crear?", "Depende del número de socios, el capital y los planes de crecimiento. La SAS es la más usada por su flexibilidad, pero conviene analizar cada caso."),
    ("¿Cuándo necesito un abogado para un contrato?", "Siempre que el contrato comprometa sumas importantes, relaciones de largo plazo, exclusividad o propiedad intelectual. Revisarlo antes de firmar cuesta mucho menos que un litigio."),
    ("¿Cuánto tarda registrar una marca en Colombia?", "El trámite ante la SIC suele tardar varios meses si no hay oposiciones. Le orientamos desde la búsqueda de antecedentes hasta el certificado."),
    ("¿Atienden empresas fuera de Bogotá?", "Sí. Atendemos empresas en todo el país de forma remota y presencial cuando el caso lo requiere."),
]
# Wave 2 §2.6: hero + rating, trust band + sectors, services, case, team, why (merged), FAQ, form + related
com_body = f'''{hero("Derecho Comercial y Societario", "Abogados especialistas en derecho comercial en Colombia",
    '<p class="lead">Agende <strong>gratis</strong> una primera asesoría para entender su necesidad y las acciones a seguir, nos contrate o no.</p>',
    btn("Solicitar información", "#formulario"), trail,
    aside=free_consult_card(["Contratos y sociedades", "Marcas y propiedad intelectual", "Litigios comerciales y arbitraje", "Bogotá y todo el país"]), image="comercial", rating="#resenas")}
{trust_bar(sectors=True, title="G&amp;M en cifras: derecho comercial colombiano",
    area="Especialistas y magísteres en derecho comercial y societario · Oficina en Bogotá y cobertura en todo el país")}

    {photo_section("comercial")}
      <div class="container">
        {section_head("Servicios", "¿En qué asuntos de derecho comercial podemos apoyarle?")}
        {cards([
            ("Constitución y registro de empresas", "Le ayudamos a elegir el tipo de sociedad adecuado (SAS, Ltda., S.A.) y cumplimos todos los requisitos para su registro."),
            ("Contratos comerciales", "Redactamos, revisamos y negociamos contratos de compraventa, suministro, distribución, agencia, arrendamiento, licenciamiento y colaboración empresarial."),
            ("Propiedad intelectual", "Registramos y protegemos sus marcas, derechos de autor y demás activos intangibles ante la SIC."),
            ("Litigios comerciales", "Lo representamos en conflictos con clientes, proveedores, socios u otras empresas: incumplimientos contractuales, conflictos societarios, arbitraje y procesos judiciales."),
            ("Cumplimiento normativo", "Diseñamos políticas internas y programas de cumplimiento en consumidor, competencia y protección de datos."),
            ("Reorganización societaria", "Acompañamos fusiones, escisiones, adquisiciones, disolución y liquidación de sociedades."),
        ], 3, "comercial", "compact-list")}
        <p class="note center">¿Contrata con el Estado? Conozca nuestro servicio de <a href="/abogado-contratacion-estatal/">Contratación Estatal</a>.</p>
      </div>
    </section>
{case_block("Caso de éxito: expansión nacional de una empresa familiar de café",
    [("6", "trámites contractuales"), ("6 meses", "para su formalización legal completa")],
    "Una empresa familiar colombiana de café artesanal contrató a G&amp;M para su expansión nacional. Realizamos el análisis normativo regional, registramos su marca a nivel nacional, redactamos los contratos con nuevos distribuidores y minoristas, y ajustamos su estructura societaria para crecer con seguridad jurídica.", alt=False)}
{reviews_section(alt=True)}
{team_section(["garcia", "leidy", "gloria"], "Sus abogados comerciales")}
{service_why("¿Por qué necesita un abogado en derecho comercial?", [
    ("Evite sanciones y litigios", "Verificamos que su empresa cumpla las normas comerciales aplicables en Colombia y así prevenimos sanciones y litigios costosos.", "shield"),
    ("Tome decisiones informadas", "Le damos asesoría estratégica antes de firmar, invertir o reorganizarse, para que decida con claridad sobre los riesgos.", "target"),
    ("Haga negocios seguros", "Protegemos los intereses de su empresa en cada transacción, contrato y negociación, cuidando sus derechos y sus activos.", "doc"),
    ("Gestione sus conflictos", "Si surge una disputa, la manejamos con estrategia, por negociación, conciliación, arbitraje o vía judicial, para minimizar su impacto.", "scale"),
], "derecho comercial", METHOD_SERVICE, alt=True)}
{faq_section("Preguntas frecuentes sobre derecho comercial", faq_com)}
{(bm := blog_module("comercial", alt=True))}
{form("Derecho Comercial y Societario", "Contacte a un abogado comercial en Bogotá o en todo el país",
    "¿Necesita un abogado comercial en Bogotá? Hablemos: le explicamos sus opciones en una primera asesoría sin costo. Llene el formulario y le contactaremos a la brevedad.",
    "Solicitar información ahora", alt=not bm, preselect="Derecho Comercial y Societario", related_keys=["estatal", "tributario", "empresa", "laboral"])}
'''
pages.append(page("/abogado-derecho-comercial/", "Abogado Comercial en Colombia | Derecho Comercial | G&amp;M",
    "Abogados especialistas en derecho comercial y societario en Bogotá y toda Colombia. Contratos, sociedades, marcas y litigios. Primera asesoría gratis.",
    "/abogado-derecho-comercial/", com_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_com)],
    "Hola, quiero información sobre Derecho Comercial."))

# ================================================================ 4.5 CONTRATACIÓN ESTATAL
trail = svc_trail("estatal")
# BORRADOR (wave 2 §2.6.6): the 4 benefits and the FAQ answers are new text written by Claude Code.
# A lawyer of the firm must validate them (deadlines and legal references) before publishing.
faq_est = [
    ("¿Qué es un contrato público o estatal?", "Es el acuerdo que celebra una entidad pública con un particular para cumplir los fines del Estado, regido principalmente por el Estatuto General de Contratación de la Administración Pública (Ley 80 de 1993, modificada, entre otras, por la Ley 1150 de 2007). Incluye, por ejemplo, contratos de obra, consultoría, prestación de servicios, suministro y concesión. Algunas entidades tienen un régimen especial y contratan con reglas propias."),
    ("¿Qué es el desequilibrio económico y cuándo se puede reclamar?", "Ocurre cuando, por causas que no le son imputables al contratista, se rompe la igualdad entre las prestaciones pactadas al celebrar el contrato: por ejemplo, por actos de la entidad, por decisiones del Estado o por hechos imprevisibles que hacen más costosa la ejecución. La Ley 80 de 1993 obliga a restablecer esa ecuación. Conviene reclamarlo durante la ejecución y dejar las salvedades en las modificaciones y en el acta de liquidación, porque si no se hace puede perderse la posibilidad de reclamarlo después."),
    ("¿Qué hacer si la entidad me impone una multa?", "Antes de imponerla, la entidad debe citarle a una audiencia en la que usted puede presentar descargos y pruebas (artículo 86 de la Ley 1474 de 2011). Asista con su defensa preparada, controvierta los hechos y el cálculo de la multa, e interponga el recurso de reposición contra la decisión. Si la multa se mantiene, puede demandarla ante la jurisdicción de lo contencioso administrativo."),
    ("¿Cuánto tiempo hay para liquidar un contrato estatal?", "La liquidación de mutuo acuerdo se hace en el plazo fijado en los pliegos o en el contrato y, si no se fijó, dentro de los cuatro meses siguientes a su terminación. Si no hay acuerdo, la entidad puede liquidarlo de forma unilateral en los dos meses siguientes. Si tampoco lo hace, todavía puede liquidarse, de mutuo acuerdo o de forma unilateral, dentro de los dos años siguientes (artículo 11 de la Ley 1150 de 2007)."),
    ("¿Puedo demandar a la entidad si no me paga?", "Sí. Puede presentar una demanda de controversias contractuales ante la jurisdicción de lo contencioso administrativo, o acudir a un tribunal de arbitramento si el contrato tiene cláusula compromisoria. Si cuenta con un documento que preste mérito ejecutivo, como un acta de liquidación con saldo a su favor, puede iniciar un proceso ejecutivo. Tenga en cuenta los plazos de caducidad y que, en muchos casos, antes de demandar debe intentarse la conciliación extrajudicial ante la Procuraduría."),
]
est_body = f'''{hero("Contratación Estatal", "Abogados expertos en contratación estatal",
    '<p class="lead">Acompañamos a contratistas y empresas en cada etapa de su relación con el Estado: desde la licitación hasta la liquidación del contrato y la defensa de sus derechos.</p>',
    btn("Agende su consulta sin costo", "#formulario"), trail,
    aside=free_consult_card(["Licitaciones y procesos de selección", "Desequilibrio económico", "Multas, sanciones y liquidación", "Controversias contractuales"]), image="estatal", rating=G_REVIEWS_URL)}
{trust_bar(sectors=True, sector_label="Experiencia en sectores estratégicos", title="Respaldo y experiencia",
    area="Magísteres en Derecho del Estado, con experiencia en litigios con el sector público y en contratación pública y comercial · Defensa de contratistas ante entidades del Estado, en sede administrativa, judicial y arbitral")}

    {photo_section("estatal")}
      <div class="container">
        {section_head("Servicios", "¿En qué podemos apoyarle en contratación pública?", "Contratos de obra, suministro e interventoría, y acompañamiento a empresas que contratan con entidades públicas.")}
        {cards([
            ("Procesos de selección y licitaciones", "Estructuramos y revisamos su participación en licitaciones, concursos y procesos de selección, y presentamos observaciones a los pliegos."),
            ("Ejecución y gestión del contrato", "Le asesoramos durante la ejecución: modificaciones, adiciones, prórrogas y relación con la interventoría."),
            ("Desequilibrio económico", "Reclamamos el restablecimiento del equilibrio económico del contrato cuando circunstancias imprevistas afectan su ejecución."),
            ("Multas, sanciones e incumplimientos", "Lo defendemos frente a multas, cláusulas penales y declaratorias de incumplimiento o caducidad."),
            ("Liquidación de contratos", "Acompañamos la liquidación bilateral, unilateral o judicial, protegiendo los saldos a su favor."),
            ("Controversias contractuales", "Lo representamos en demandas contractuales ante la jurisdicción contencioso administrativa y en tribunales de arbitramento."),
        ], 3, "estatal", "compact-list")}
      </div>
    </section>
{team_section(["garcia", "leidy"], "Sus abogados en contratación estatal")}
{service_why("¿Por qué necesita un abogado en contratación estatal?", [
    ("Participe en licitaciones sin errores", "Revisamos pliegos, requisitos y documentos para que su oferta cumpla y no sea rechazada por un detalle formal.", "doc"),
    ("Proteja el equilibrio económico de su contrato", "Documentamos los hechos imprevistos y reclamamos a tiempo el restablecimiento de la ecuación económica del contrato.", "money"),
    ("Defiéndase de multas y sanciones", "Le acompañamos desde la citación de la entidad para controvertir multas, cláusulas penales e incumplimientos.", "shield"),
    ("Liquide su contrato sin perder saldos", "Revisamos el acta de liquidación y dejamos las salvedades necesarias para conservar sus reclamaciones.", "target"),
], "contratación estatal", METHOD_SERVICE, alt=True)}
{faq_section("Preguntas frecuentes sobre contratación estatal", faq_est, draft=True)}
{(bm := blog_module("estatal", alt=True))}
{form("Contratación Estatal", "Hable con un abogado en contratación estatal", "Cuéntenos en qué etapa está su contrato o proceso y le contactaremos a la brevedad.", "Solicitar consulta", alt=not bm, preselect="Contratación Estatal", related_keys=["publico", "comercial", "tributario"])}
'''
pages.append(page("/abogado-contratacion-estatal/", "Abogado Contratación Estatal | Licitaciones y Reclamos",
    "Abogados en contratación estatal: licitaciones, ejecución, desequilibrio económico, liquidación y defensa ante multas. Primera consulta gratis.",
    "/abogado-contratacion-estatal/", est_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_est)],
    "Hola, quiero información sobre Contratación Estatal."))

# ================================================================ 4.6 TRIBUTARIO
trail = svc_trail("tributario")
faq_trib = [
    ("¿El abogado tributario reemplaza al contador?", "No, se complementan. El contador lleva la contabilidad y presenta las declaraciones; el abogado tributario planea, interpreta la norma y le defiende ante las autoridades."),
]
# Wave 2 §2.6: the DIAN banner moves below the services ("and if your problem is urgent…")
trib_body = f'''{hero("Derecho Tributario", "Abogados especialistas en derecho tributario",
    '<p class="lead">Optimizamos la carga fiscal de su empresa y la defendemos ante la DIAN y las Secretarías de Hacienda. Abogados con especializaciones y maestrías en tributación.</p>',
    btn("Agende su consulta", "#formulario"), trail,
    aside=free_consult_card(["Planeación y cumplimiento", "Defensa ante la DIAN y Hacienda", "Acuerdos de pago y cobro coactivo", "Defensa penal tributaria"]), image="tributario", rating="#resenas")}
{trust_bar(area="Especialistas en derecho tributario y aduanero · Defensa ante la DIAN y Secretarías de Hacienda")}

    {photo_section("tributario")}
      <div class="container">
        {section_head("Servicios", "¿En qué podemos apoyarle en materia tributaria?")}
        <div class="grid grid-3 compact-list">
          <article class="card reveal">{icon("target")}<h3>Planeación y cumplimiento</h3><ul><li>Consultoría tributaria preventiva y estratégica</li><li>Optimización de obligaciones fiscales</li><li>Revisión de declaraciones y liquidaciones</li><li>Escenarios para decisiones con impacto fiscal</li></ul></article>
          <article class="card reveal">{icon("shield")}<h3>Defensa ante las autoridades</h3><ul><li>Respuesta a requerimientos y emplazamientos de la DIAN y Secretarías de Hacienda</li><li>Fiscalización y procesos sancionatorios</li><li>Recursos y litigio contencioso administrativo</li></ul></article>
          <article class="card reveal">{icon("money")}<h3>Normalización de obligaciones</h3><ul><li>Saneamiento de deudas y acuerdos de pago</li><li>Gestión frente a embargos y cobro coactivo</li><li>Prevención de contingencias tributarias</li></ul></article>
        </div>
      </div>
    </section>

    <section class="section section-banner">
      <div class="container">
        <div class="accent-banner reveal">
          <p><strong>¿Tiene una deuda o un cobro de la DIAN?</strong> Le ayudamos con acuerdos de pago, embargos y cobro coactivo.</p>
          <a href="/abogado-tributario-dian/" class="btn btn-primary btn-sm">Vea cómo le ayudamos</a>
        </div>
      </div>
    </section>
{reviews_section(alt=True)}
{team_section(["martinez", "jaramillo"], "Sus abogados tributarios")}
{service_why("¿Por qué necesita un abogado tributario?", [
    ("Pague lo justo", "Planeamos sus obligaciones para que su empresa pague lo que corresponde según la ley, ni más ni menos.", "money"),
    ("Responda a tiempo a la DIAN", "Atendemos requerimientos y emplazamientos dentro de los plazos legales y con la estrategia adecuada.", "clock"),
    ("Evite sanciones e intereses", "Detectamos contingencias antes de que generen sanciones, intereses o procesos de cobro.", "shield"),
    ("Decida con claridad fiscal", "Le mostramos el impacto tributario de cada decisión antes de tomarla.", "target"),
], "derecho tributario", [("Revisión", "Analizamos su situación tributaria y sus documentos."), ("Estrategia", "Definimos el plan de cumplimiento o de defensa."), ("Gestión ante la autoridad", "Actuamos ante la DIAN o la Secretaría de Hacienda."), ("Seguimiento", "Acompañamos el proceso hasta su cierre.")], alt=True)}
{faq_section("Preguntas frecuentes tributarias", faq_trib)}
{(bm := blog_module("tributario", alt=True))}
{form("Derecho Tributario", "Hable con un abogado tributario", "Cuéntenos su situación y le contactaremos a la brevedad.", "Solicitar consulta", alt=not bm, preselect="Derecho Tributario", related_keys=["dian", "comercial", "empresa"])}
'''
pages.append(page("/inicio/derecho-tributario/", "Abogado Tributario en Bogotá | Planeación y Defensa | G&amp;M",
    "Abogados especialistas en derecho tributario: planeación fiscal, revisión de declaraciones y defensa ante la DIAN y Secretarías de Hacienda.",
    "/inicio/derecho-tributario/", trib_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_trib)],
    "Hola, quiero información sobre Derecho Tributario."))

# ================================================================ 4.7 DIAN
trail = [("Inicio", "/"), ("Servicios", HUB), ("Derecho Tributario", "/inicio/derecho-tributario/"), ("Acuerdos con la DIAN", "/abogado-tributario-dian/")]
faq_dian = [
    ("¿Qué pasa si no pago mis impuestos atrasados a la DIAN?", "La DIAN puede iniciar un proceso de cobro coactivo, embargar sus cuentas o bienes y, en algunos casos, presentar una denuncia penal."),
    ("¿La DIAN puede denunciarme penalmente por impuestos?", "Sí. La ley penal colombiana contempla delitos como la omisión del agente retenedor o recaudador y la defraudación o evasión fiscal. Un abogado puede orientarle sobre su situación y su defensa."),
    ("¿Cómo funciona un acuerdo de pago con la DIAN?", "Es una facilidad que le permite pagar sus obligaciones en cuotas, normalmente con garantías. Con asesoría puede negociar plazos y condiciones más favorables."),
    ("¿Necesito un abogado para negociar con la DIAN?", "No es obligatorio, pero sí recomendable: la DIAN busca asegurar el pago completo y un abogado busca proteger su patrimonio y reducir sus riesgos legales."),
    ("¿Existen alivios tributarios o condonación de deudas con la DIAN?", "Periódicamente la ley crea beneficios de reducción de intereses o sanciones. Le indicamos si alguno aplica a su caso."),
    ("¿Pueden levantar un embargo de la DIAN?", "En muchos casos sí, mediante un acuerdo de pago, el ofrecimiento de garantías o la demostración de bienes inembargables. Analizamos su caso."),
]
dian_wa = "Hola, necesito ayuda con una deuda o un proceso con la DIAN."
dian_body = f'''{hero("Defensa tributaria · DIAN", "Abogado tributario en Colombia: defensa y acuerdos con la DIAN",
    '<p class="lead">¿La DIAN lo está presionando por deudas de impuestos o procesos legales? Le asesoramos para lograr acuerdos de pago, lo defendemos en procesos de cobro coactivo y le acompañamos en situaciones penales relacionadas con sus obligaciones tributarias.</p>',
    btn("Hable con un abogado ahora", wa_link(dian_wa), "primary", True) + btn("Llamar " + PHONE_TXT, "tel:" + PHONE_TEL, "secondary"),
    trail, image="dian", rating=G_REVIEWS_URL)}
{trust_bar()}

    {photo_section("dian")}
      <div class="container split">
        <div class="reveal">
          <span class="badge">Atención</span>
          <h2>¿La DIAN lo denunció o tiene deudas de impuestos?</h2>
          <p>Si es empresario o persona natural y tiene impuestos atrasados, puede estar en riesgo de:</p>
          <ul class="checklist risk-list">
            <li>Procesos de cobro coactivo y embargos de cuentas o bienes.</li>
            <li>Denuncias penales ante la Fiscalía.</li>
            <li>Intereses y sanciones que aumentan cada mes.</li>
            <li>Afectación de su patrimonio por falta de una defensa oportuna.</li>
          </ul>
        </div>
        <div class="reveal">
          <h2>Lo defendemos y negociamos con la DIAN a su favor</h2>
          <ul class="checklist">
            <li>Acuerdos de pago adaptados a su capacidad financiera.</li>
            <li>Defensa legal en procesos de cobro coactivo y penales.</li>
            <li>Reducción de sanciones e intereses, cuando la ley lo permita.</li>
            <li>Acompañamiento especializado para empresarios y pymes.</li>
          </ul>
          <div class="actions"><a href="#formulario" class="btn btn-primary btn-lg">Agende su consulta legal ahora</a></div>
        </div>
      </div>
    </section>

    <section class="section" id="por-que">
      <div class="container">
        {section_head("Proceso", "¿Cómo funciona nuestra asesoría tributaria?", "En una sola consulta conocerá sus derechos y las opciones legales disponibles.")}
        {why_method(why_items("derecho tributario"), [("Revisión de su caso", "Revisamos su caso y el estado de sus deudas con la DIAN."), ("Estrategia legal", "Le presentamos alternativas de negociación y defensa."), ("Gestión directa con la DIAN", "Gestionamos el acuerdo de pago y buscamos evitar consecuencias mayores.")], "¿Por qué contratar a G&amp;M?", "Paso a paso")}
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Experiencia", "Experiencia en derecho tributario y defensa empresarial", "Hemos representado a empresarios y profesionales frente a la DIAN en procesos tributarios, acuerdos de pago y defensa penal. Nuestro equipo combina abogados especialistas en derecho tributario y aduanero con abogados penalistas con más de 20 años de experiencia litigando.")}
        {team_carousel(["martinez", "jaramillo"])}
      </div>
    </section>

{faq_section("Preguntas frecuentes sobre deudas y procesos con la DIAN", faq_dian)}
{(bm := blog_module("dian", alt=True))}
{form("Deudas o procesos con la DIAN", "Cuéntenos su situación con la DIAN",
    "<strong>No deje que la DIAN lo presione: tiene opciones legales.</strong> Un abogado especialista en deudas tributarias puede lograr acuerdos favorables y evitar sanciones graves. Déjenos sus datos y le contactaremos a la brevedad. También puede escribirnos directamente por WhatsApp.",
    "Enviar por WhatsApp", alt=not bm, short=True,
    related_note='¿Busca planeación o asesoría tributaria preventiva? <a href="/inicio/derecho-tributario/"><strong>Conozca nuestro servicio de Derecho Tributario</strong></a>.')}
'''
pages.append(page("/abogado-tributario-dian/", "Abogado Tributario en Colombia | Acuerdos con la DIAN",
    "Defienda su empresa frente a la DIAN. Abogado tributario en Colombia para acuerdos de pago, cobro coactivo y defensa legal en impuestos atrasados.",
    "/abogado-tributario-dian/", dian_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_dian)], dian_wa))

# ================================================================ 4.8 LABORAL
trail = svc_trail("laboral")
# BORRADOR (wave 2 §2.6.4): new FAQ answers written by Claude Code. A lawyer of the firm must validate them
# (deadlines, figures and legal references) before publishing. The page carries an HTML comment saying so.
faq_lab = [
    ("¿Qué es un contrato laboral y qué tipos existen en Colombia?", "Es el acuerdo por el cual una persona se obliga a prestar un servicio personal a otra, natural o jurídica, bajo su subordinación y a cambio de un salario (artículos 22 y 23 del Código Sustantivo del Trabajo). Según su duración, puede ser a término indefinido, a término fijo, por la duración de la obra o labor contratada, u ocasional o transitorio. La reforma laboral de 2025 (Ley 2466) estableció el contrato a término indefinido como regla general y ajustó las condiciones de los demás. Le ayudamos a elegir el adecuado para cada cargo."),
    ("¿Cómo se calcula la liquidación laboral?", "Al terminar el contrato, el empleador debe pagar los salarios pendientes y las prestaciones sociales causadas: cesantías (un mes de salario por cada año trabajado, o la proporción), intereses sobre las cesantías (12 % anual), prima de servicios (un mes de salario por año, pagado por semestres) y las vacaciones no disfrutadas (15 días hábiles de salario por año). Para quienes ganan hasta dos salarios mínimos, el auxilio de transporte se incluye en la base de las cesantías y de la prima. Si el despido fue sin justa causa, se suma la indemnización."),
    ("¿Cuándo hay lugar a indemnización por despido sin justa causa?", "Cuando el empleador termina el contrato sin una de las justas causas del artículo 62 del Código Sustantivo del Trabajo, o cuando el trabajador renuncia por una justa causa atribuible al empleador. En el contrato a término indefinido equivale a 30 días de salario por el primer año y 20 días por cada año adicional, si el salario es inferior a diez salarios mínimos (20 y 15 días si es igual o superior). En el contrato a término fijo, equivale a los salarios del tiempo que falte para terminar el plazo. En los casos de estabilidad laboral reforzada (por ejemplo, embarazo, fuero sindical o condiciones de salud) puede proceder además el reintegro."),
    ("¿Qué dice la ley de desconexión laboral?", "La Ley 2191 de 2022 reconoce el derecho de los trabajadores a no ser contactados por asuntos de trabajo, por ningún medio, fuera de su jornada, en vacaciones o en sus descansos. Las empresas deben adoptar una política interna de desconexión laboral. La ley exceptúa a los trabajadores de dirección, confianza y manejo, a quienes por la naturaleza de su cargo deben estar disponibles, y las situaciones de fuerza mayor o caso fortuito. Le ayudamos a redactar e implementar esa política."),
    ("¿Qué hacer ante una visita del Ministerio del Trabajo o una fiscalización de la UGPP?", "Atienda la diligencia y no deje vencer los plazos. Tenga a mano los contratos, la nómina, las planillas de pago de seguridad social (PILA), el reglamento interno y la documentación del Sistema de Gestión de Seguridad y Salud en el Trabajo. Ante la UGPP, responda el requerimiento de información o el requerimiento para declarar o corregir dentro del término que este indique, porque las sanciones aumentan con el tiempo. Le recomendamos contar con un abogado desde el primer requerimiento."),
]
faq_lab_ids = dict(zip([q for q, _ in faq_lab], ["contratos-laborales", "liquidacion-laboral", "indemnizacion-despido", "desconexion-laboral", "visita-ministerio-ugpp"]))
lab_body = f'''{hero("Derecho Laboral", "Abogados laborales expertos en Colombia",
    '<p class="lead">Agende <strong>gratis</strong> una primera asesoría para entender su caso y las acciones a seguir, nos contrate o no.</p>',
    btn("Solicitar información", "#formulario"), trail,
    aside=free_consult_card(["Contratos y despidos", "Negociación sindical", "Seguridad social y UGPP", "Litigio laboral"]), image="laboral", rating="#resenas")}
{trust_bar(title="Datos de G&amp;M en derecho laboral colombiano",
    area="Especialistas en derecho laboral individual y colectivo · Acompañamos a pymes y grandes empresas en sus relaciones laborales · Oficina en Bogotá y atención remota en Medellín, Cali y todo el país")}

    {photo_section("laboral")}
      <div class="container">
        {section_head("Servicios", "¿En qué asuntos de derecho laboral podemos apoyarle?")}
        {cards([
            ("Derecho laboral individual", "Contratos de trabajo, reglamento interno, procesos disciplinarios, terminación de contratos y defensa en reclamaciones individuales."),
            ("Derecho laboral colectivo", "Negociación colectiva, convenciones y pactos colectivos, y manejo de conflictos con sindicatos."),
            ("Litigio laboral", "Representación en procesos laborales ordinarios y especiales ante los jueces del trabajo."),
            ("Inspección y cumplimiento", "Acompañamiento en visitas e investigaciones del Ministerio del Trabajo y auditorías de cumplimiento laboral."),
            ("Seguridad social", "Pensiones, salud, riesgos laborales (ARL), fiscalizaciones de la UGPP y aportes al sistema."),
        ], 3, "laboral", "compact-list")}
      </div>
    </section>
{case_block("Caso de éxito: reestructuración laboral en la industria textil",
    [("16", "negociaciones laborales y contractuales"), ("7", "proyectos de cumplimiento legal implementados")],
    "Asesoramos a una empresa textil colombiana en su reestructuración laboral: negociación con sindicatos, cumplimiento normativo y gestión de retiros. Con auditorías de contratos y programas de reubicación, la empresa redujo costos laborales, preservó empleos y mantuvo relaciones laborales estables, mejorando su competitividad.", alt=False)}
{reviews_section(alt=True)}
{team_section(["rodriguez", "moncayo", "leidy"], "Sus abogados laborales")}
{service_why("¿Por qué necesita un abogado en derecho laboral?", [
    ("Evite sanciones y demandas laborales", "Verificamos que su empresa cumpla la legislación laboral colombiana y prevenimos sanciones del Ministerio del Trabajo y demandas costosas.", "shield"),
    ("Contratos laborales seguros", "Redactamos y revisamos contratos e instrumentos laborales que protegen los intereses de la empresa y respetan los derechos de los trabajadores.", "doc"),
    ("Gestione sus conflictos laborales", "Manejamos con estrategia los conflictos con trabajadores o sindicatos, buscando la solución más favorable y menos costosa.", "people"),
    # §7.3: each topic links to its blog article once published; until then to the FAQ answer or plain text
    ("Asesoría en todos los temas laborales", f'{topic_link("Liquidación laboral", "liquidación laboral", "#liquidacion-laboral")}, {topic_link("indemnización por despido", "indemnización por despido", "#indemnizacion-despido")}, {topic_link("tipos de contratos", "qué es un contrato laboral", "#contratos-laborales")}, {topic_link("jornada laboral y horas extra", "jornada laboral")}, {topic_link("desconexión laboral", "ley de desconexión laboral", "#desconexion-laboral")} y {topic_link("accidentes de trabajo", "accidente laboral")}.', "scale"),
], "derecho laboral", METHOD_SERVICE, alt=True)}
{faq_section("Preguntas frecuentes sobre derecho laboral", faq_lab, draft=True, ids=faq_lab_ids)}
{(bm := blog_module("laboral", alt=True))}
{form("Derecho Laboral", "Contacte a un abogado laboral: consulta gratis", "Cuéntenos su caso y le explicamos sus opciones. Llene el formulario y le contactaremos a la brevedad.", "Asesoría laboral gratis ahora", alt=not bm, preselect="Derecho Laboral", related_keys=["publico", "comercial", "empresa"])}
'''
pages.append(page("/abogado-laboral/", "Abogados Laborales en Colombia | Consulta Gratis | G&amp;M",
    "Abogados laboralistas para empresas y trabajadores: contratos, despidos, liquidaciones, sindicatos y seguridad social. Asesoría laboral gratis.",
    "/abogado-laboral/", lab_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_lab)],
    "Hola, quiero información sobre Derecho Laboral."))

# ================================================================ 4.9 PÚBLICO
trail = svc_trail("publico")
# BORRADOR (wave 2 §2.6.4): the FAQ answers and the 4 benefits are new text written by Claude Code.
# A lawyer of the firm must validate them (deadlines and legal references) before publishing.
faq_pub = [
    ("¿Qué es el derecho administrativo?", "Es la rama del derecho público que regula la organización y el funcionamiento de las entidades del Estado y sus relaciones con las personas y las empresas: actos administrativos, procedimientos, contratos estatales y responsabilidad del Estado. En Colombia se rige principalmente por el Código de Procedimiento Administrativo y de lo Contencioso Administrativo (Ley 1437 de 2011), y sus controversias las resuelve la jurisdicción de lo contencioso administrativo."),
    ("¿Cuánto tiempo tengo para demandar al Estado?", "Depende de la acción. Como regla general, la demanda de nulidad y restablecimiento del derecho debe presentarse dentro de los cuatro meses siguientes a la notificación, comunicación o publicación del acto; la de reparación directa, dentro de los dos años siguientes al hecho que causó el daño o a la fecha en que usted lo conoció; y las controversias contractuales, por lo general, dentro de los dos años siguientes a los hechos que les dan origen. Son plazos de caducidad: si se vencen, se pierde la posibilidad de demandar. Consulte a tiempo."),
    ("¿Qué hacer si me abren un proceso disciplinario?", "No lo ignore. Revise la notificación, pida copia del expediente y anote los plazos. Usted tiene derecho a ser oído, a presentar descargos, a pedir y controvertir pruebas, a interponer recursos y a contar con un abogado defensor desde el inicio. El proceso se rige por el Código General Disciplinario (Ley 1952 de 2019, modificada por la Ley 2094 de 2021). Una defensa temprana puede evitar sanciones como la suspensión, la inhabilidad o la destitución."),
    ("¿Qué diferencia hay entre una tutela y una acción popular?", "La tutela (artículo 86 de la Constitución) protege los derechos fundamentales de una persona determinada, como la salud, el debido proceso o el derecho de petición, cuando una autoridad o un particular los vulnera o amenaza; el juez debe decidirla en diez días. La acción popular (artículo 88 de la Constitución y Ley 472 de 1998) protege derechos e intereses colectivos, como el ambiente sano, el espacio público o la moralidad administrativa, y cualquier persona puede presentarla."),
]
pub_body = f'''{hero("Derecho Público y Administrativo", "Abogado en derecho público y derecho administrativo",
    '<p class="lead">Expertos en derecho público y administrativo que le acompañan en cada etapa: asesoría, representación y defensa frente a las entidades del Estado.</p>',
    btn("Obtener primera consulta gratis", "#formulario"), trail,
    aside=free_consult_card(["Defensa disciplinaria", "Demandas contra el Estado", "Acciones constitucionales", "Contratación pública"]), image="publico", rating="#resenas")}
{trust_bar(title="Algunos datos de G&amp;M en derecho público y administrativo",
    area="Magísteres en Derecho del Estado y en Derechos Humanos · Más de 15 años de experiencia en litigios y acciones colectivas · Oficina en Bogotá y cobertura remota en todo el país")}

    {photo_section("publico")}
      <div class="container">
        {section_head("Servicios", "¿En qué conflictos de derecho público y administrativo podemos apoyarle?")}
        <div class="grid grid-3 compact-list">
          <article class="card reveal">{icon("people")}<h3>Defensa de servidores públicos</h3><p>Defensa en procesos disciplinarios ante la Procuraduría y las oficinas de control interno, y en casos de retiro injustificado.</p></article>
          <a class="card reveal" href="/abogado-contratacion-estatal/">{icon("estatal")}<h3>Contratación pública</h3><p>Licitaciones, incumplimientos y controversias contractuales.</p><span class="more">Ver Contratación Estatal →</span></a>
          <article class="card reveal">{icon("publico")}<h3>Controversias con entidades del Estado</h3><p>Reclamaciones administrativas, nulidad y restablecimiento del derecho.</p></article>
          <article class="card reveal">{icon("shield")}<h3>Responsabilidad del Estado</h3><p>Reparación directa por daños causados por entidades públicas.</p></article>
          <article class="card reveal">{icon("doc")}<h3>Acciones constitucionales</h3><p>Acciones de tutela, populares, de grupo y de inconstitucionalidad.</p></article>
        </div>
        <h3 class="sub-head reveal">Nuestros servicios</h3>
        {features([
            ("Asesoría legal integral", "Orientación en todos los aspectos del derecho público y administrativo.", "scale"),
            ("Representación en actuaciones administrativas", "Defensa en procesos disciplinarios, sancionatorios y contencioso administrativos.", "shield"),
            ("Elaboración de documentos legales", "Demandas, contestaciones, recursos, derechos de petición y demás escritos.", "doc"),
            ("Negociación y conciliación", "Resolución de conflictos con entidades mediante conciliación extrajudicial y negociación.", "chat"),
            ("Asesoría en políticas públicas", "Consultoría para la formulación e implementación de políticas públicas.", "target"),
        ], 5, "h4")}
      </div>
    </section>
{reviews_section()}
{team_section(["garcia", "gloria", "rodriguez", "moncayo", "leidy"], "Sus abogados en derecho público", alt=True)}
{service_why("¿Por qué necesita un abogado en derecho administrativo?", [
    ("Defienda sus derechos frente al Estado", "Le representamos ante las entidades públicas para que sus derechos se respeten en cada actuación administrativa.", "shield"),
    ("Cumpla los términos legales", "Las acciones contra el Estado tienen plazos cortos: actuamos a tiempo para que no pierda la oportunidad de reclamar.", "clock"),
    ("Reclame lo que le corresponde", "Buscamos el restablecimiento de sus derechos y la reparación de los daños causados por entidades públicas.", "money"),
    ("Decida con asesoría experta", "Le explicamos sus opciones, sus riesgos y el camino más conveniente antes de iniciar cualquier proceso.", "target"),
], "derecho público y administrativo", METHOD_SERVICE)}
{faq_section("Preguntas frecuentes sobre derecho administrativo", faq_pub, alt=True, draft=True)}
{(bm := blog_module("publico", alt=False))}
{form("Derecho Público y Administrativo", "Asesoría con abogado de derecho público y administrativo", "G&amp;M Consultores Jurídicos: defendemos sus derechos frente al Estado con profesionalismo y dedicación.", "Solicitar consulta", alt=bool(bm), preselect="Derecho Público y Administrativo", related_keys=["estatal", "laboral", "comercial"])}
'''
pages.append(page("/inicio/abogado-publico/", "Abogado en Derecho Administrativo y Público | G&amp;M Bogotá",
    "Abogados en derecho público y administrativo: defensa disciplinaria, demandas contra el Estado, contratación pública y acciones constitucionales.",
    "/inicio/abogado-publico/", pub_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_pub)],
    "Hola, quiero información sobre Derecho Público y Administrativo."))

# ================================================================ 4.9b PENAL (added Dec 2026)
# BORRADOR: texts written by Claude Code from Wilson García Jaramillo's profile and the firm summary
# (penal as a supporting area: tax-related criminal defense and extinción de dominio).
# The lawyer must validate the services, the FAQ answers and the legal references.
trail = svc_trail("penal")
faq_pen = [
    ("¿Qué hago si la Fiscalía me cita?", "No ignore la citación. Revise para qué le citan (entrevista, interrogatorio o audiencia) y hable con un abogado antes de asistir. Usted tiene derecho a guardar silencio, a no declarar contra sí mismo ni contra su cónyuge, compañero permanente o parientes cercanos (artículo 33 de la Constitución), y a estar acompañado por un abogado defensor."),
    ("¿Cuáles son las etapas del proceso penal en Colombia?", "En el sistema penal acusatorio (Ley 906 de 2004) la Fiscalía primero indaga los hechos. Si encuentra mérito, formula imputación ante un juez de control de garantías y empieza la investigación. Después presenta el escrito de acusación, y el juicio oral ante el juez de conocimiento termina con la sentencia. En cada etapa hay audiencias en las que su defensa puede actuar."),
    ("¿Una empresa puede tener problemas penales?", "En Colombia la responsabilidad penal es de las personas: responden quienes tomaron o ejecutaron las decisiones, como representantes legales, administradores, revisores fiscales o contadores. La empresa puede sufrir otras consecuencias, como sanciones administrativas, medidas sobre sus bienes o un proceso de extinción de dominio."),
    ("¿Qué es un preacuerdo con la Fiscalía?", "Es un acuerdo en el que el procesado acepta su responsabilidad a cambio de un beneficio en la pena o en la forma de la imputación. Debe aprobarlo un juez. Antes de aceptarlo, revise con su abogado las pruebas del caso y si de verdad le conviene."),
]
pen_body = f'''{hero("Derecho Penal", "Abogado penalista en Bogotá: defensa penal",
    '<p class="lead">Le defendemos desde la primera citación de la Fiscalía hasta el juicio. Agende <strong>gratis</strong> una primera asesoría para entender su caso y las acciones a seguir, nos contrate o no.</p>',
    btn("Solicitar información", "#formulario"), trail,
    aside=free_consult_card(["Defensa penal", "Delitos tributarios y económicos", "Representación de víctimas", "Extinción de dominio"]), rating=G_REVIEWS_URL)}
{trust_bar(title="Datos de G&amp;M en derecho penal",
    area="Magíster en Derecho Penal y especialista en Derecho Procesal Penal · Más de 20 años de experiencia en litigio penal · Oficina en Bogotá y cobertura en todo el país")}

    {photo_section("penal")}
      <div class="container">
        {section_head("Servicios", "¿En qué asuntos penales podemos apoyarle?")}
        <div class="grid grid-3 compact-list">
          <article class="card reveal">{icon("penal")}<h3>Defensa penal</h3><p>Le representamos ante la Fiscalía y los jueces en todas las etapas: indagación, imputación, acusación y juicio.</p></article>
          <article class="card reveal">{icon("tributario")}<h3>Delitos tributarios y económicos</h3><p>Defensa en denuncias por omisión del agente retenedor, evasión fiscal y otros delitos relacionados con impuestos y negocios.</p></article>
          <article class="card reveal">{icon("people")}<h3>Representación de víctimas</h3><p>Presentamos su denuncia y le representamos como víctima para que se conozca la verdad y se repare el daño.</p></article>
          <article class="card reveal">{icon("shield")}<h3>Asesoría preventiva</h3><p>Le orientamos sobre los riesgos penales de las decisiones de su empresa y de sus directivos.</p></article>
          <a class="card reveal" href="/abogado-extincion-de-dominio/">{icon("extincion")}<h3>Extinción de dominio</h3><p>Defensa de sus bienes y de su empresa en procesos de extinción de dominio.</p><span class="more">Ver Extinción de Dominio →</span></a>
        </div>
      </div>
    </section>
{team_section(["jaramillo"], "Wilson García Jaramillo, su abogado penalista")}
{service_why("¿Por qué necesita un abogado penalista?", [
    ("Actúe desde el primer momento", "Una defensa desde la denuncia o la primera citación protege sus derechos y le da más opciones.", "clock"),
    ("Proteja su patrimonio y su empresa", "Cuidamos que el proceso penal afecte lo menos posible sus bienes, sus cuentas y la operación de su negocio.", "shield"),
    ("Entienda cada etapa", "Le explicamos con claridad qué puede pasar en cada audiencia y qué decisiones debe tomar.", "doc"),
    ("Una estrategia para su caso", "Analizamos las pruebas y definimos el mejor camino: preacuerdo, principio de oportunidad o juicio.", "target"),
], "derecho penal", METHOD_SERVICE, alt=True, eyebrow="Defensa")}
{faq_section("Preguntas frecuentes sobre derecho penal", faq_pen, draft=True)}
{(bm := blog_module("penal", alt=True))}
{form("Derecho Penal", "Hable con un abogado penalista", "Cuéntenos su caso con confianza: la consulta es confidencial. Le contactaremos a la brevedad.", "Solicitar consulta", alt=not bm, preselect="Derecho Penal", related_keys=["extincion", "dian", "tributario"])}
'''
pages.append(page("/abogado-penal/", "Abogado Penalista en Bogotá | Defensa Penal | G&amp;M",
    "Abogados penalistas en Bogotá: defensa ante la Fiscalía y los jueces, delitos tributarios y económicos, y representación de víctimas. Consulta gratis.",
    "/abogado-penal/", pen_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_pen)],
    "Hola, quiero información sobre Derecho Penal."))

# ================================================================ 4.9c EXTINCIÓN DE DOMINIO (added Dec 2026)
# BORRADOR: same as Penal; the lawyer must validate texts and legal references (Ley 1708 de 2014).
trail = svc_trail("extincion")
faq_ext = [
    ("¿Qué es la extinción de dominio?", "Es la declaración de un juez por la que una persona pierde la propiedad de un bien a favor del Estado, sin compensación, cuando el bien proviene de actividades ilícitas o se usó para cometerlas. La regula el Código de Extinción de Dominio (Ley 1708 de 2014)."),
    ("¿Pueden quitarme un bien si no he sido condenado penalmente?", "Sí. La extinción de dominio es independiente del proceso penal: se dirige contra el bien, no contra la persona, y puede avanzar aunque no haya una condena. Por eso es clave demostrar el origen lícito del bien o la buena fe de quien lo adquirió."),
    ("¿Qué hago si embargan o secuestran mi bien?", "Revise la decisión de la Fiscalía y busque un abogado de inmediato. Puede pedir al juez de extinción de dominio un control de legalidad de las medidas cautelares, y preparar las pruebas para oponerse en el proceso."),
    ("¿Qué es un tercero de buena fe exenta de culpa?", "Es quien adquirió un bien actuando con honestidad y con el cuidado debido, sin poder saber que tenía un origen o un uso ilícito. Si lo demuestra en el proceso, el juez puede proteger su derecho sobre el bien."),
]
ext_body = f'''{hero("Extinción de Dominio", "Abogado en extinción de dominio en Colombia",
    '<p class="lead">Defendemos sus bienes y su empresa cuando la Fiscalía inicia un proceso de extinción de dominio. Agende <strong>gratis</strong> una primera asesoría para entender su caso, nos contrate o no.</p>',
    btn("Solicitar información", "#formulario"), trail,
    aside=free_consult_card(["Defensa de bienes y empresas", "Embargos, secuestros y suspensión del poder dispositivo", "Terceros de buena fe", "Fase ante la Fiscalía y juicio"]), rating=G_REVIEWS_URL)}
{trust_bar(title="Datos de G&amp;M en extinción de dominio",
    area="10 años de experiencia en extinción de dominio · Magíster en Derecho Penal · Oficina en Bogotá y cobertura en todo el país")}

    {photo_section("extincion")}
      <div class="container">
        {section_head("Servicios", "¿Cómo le ayudamos en un proceso de extinción de dominio?")}
        <div class="grid grid-3 compact-list">
          <article class="card reveal">{icon("extincion")}<h3>Defensa en el proceso</h3><p>Le representamos en la fase inicial ante la Fiscalía y en el juicio ante el juez de extinción de dominio.</p></article>
          <article class="card reveal">{icon("shield")}<h3>Medidas cautelares</h3><p>Pedimos el control de legalidad de embargos, secuestros y suspensión del poder dispositivo sobre sus bienes.</p></article>
          <article class="card reveal">{icon("people")}<h3>Terceros de buena fe</h3><p>Defendemos a compradores, acreedores y socios que adquirieron un bien de buena fe y sin culpa.</p></article>
          <article class="card reveal">{icon("comercial")}<h3>Empresas y sociedades</h3><p>Protegemos la operación de su empresa cuando sus bienes, cuentas o acciones quedan vinculados a un proceso.</p></article>
          <article class="card reveal">{icon("doc")}<h3>Revisión antes de comprar</h3><p>Revisamos la historia de un inmueble o de un negocio antes de comprarlo, para reducir el riesgo.</p></article>
          <a class="card reveal" href="/abogado-penal/">{icon("penal")}<h3>Derecho penal</h3><p>Defensa penal ante la Fiscalía y los jueces, cuando el caso también tiene un proceso penal.</p><span class="more">Ver Derecho Penal →</span></a>
        </div>
      </div>
    </section>
{team_section(["jaramillo"], "Wilson García Jaramillo, su abogado en extinción de dominio")}
{service_why("¿Por qué necesita un abogado en extinción de dominio?", [
    ("Actúe a tiempo", "El proceso tiene etapas y plazos para pedir pruebas y oponerse. Una defensa temprana protege mejor sus bienes.", "clock"),
    ("Demuestre el origen lícito", "Reunimos y presentamos las pruebas que sustentan la procedencia legal de su patrimonio.", "doc"),
    ("Recupere el uso de sus bienes", "Buscamos levantar o limitar las medidas cautelares sobre su casa, su empresa o sus cuentas.", "shield"),
    ("Un proceso distinto al penal", "La extinción de dominio avanza aunque no haya una condena penal: necesita una defensa especializada.", "scale"),
], "extinción de dominio", METHOD_SERVICE, alt=True, eyebrow="Defensa")}
{faq_section("Preguntas frecuentes sobre extinción de dominio", faq_ext, draft=True)}
{(bm := blog_module("extincion", alt=True))}
{form("Extinción de Dominio", "Hable con un abogado en extinción de dominio", "Cuéntenos su caso con confianza: la consulta es confidencial. Le contactaremos a la brevedad.", "Solicitar consulta", alt=not bm, preselect="Extinción de Dominio", related_keys=["penal", "comercial", "dian"])}
'''
pages.append(page("/abogado-extincion-de-dominio/", "Abogado en Extinción de Dominio en Colombia | G&amp;M",
    "Defendemos sus bienes y su empresa en procesos de extinción de dominio: medidas cautelares, terceros de buena fe y juicio. Primera consulta sin costo.",
    "/abogado-extincion-de-dominio/", ext_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_ext)],
    "Hola, quiero información sobre Extinción de Dominio."))

# ================================================================ 4.10 EMPRESA
trail = svc_trail("empresa", "Crear su empresa")
# BORRADOR (wave 2 §2.6.6): the FAQ answers are new text written by Claude Code and must be validated by a
# lawyer of the firm. The cost answer gives no prices on purpose: it explains what the cost depends on.
faq_emp = [
    ("¿Cuánto cuesta crear una SAS en Colombia?", "Depende del capital de la sociedad, del número de socios y de los trámites que necesite. Los costos principales son los derechos e impuesto de registro que se pagan al inscribir la sociedad en la Cámara de Comercio, que se calculan sobre el capital, la matrícula mercantil y nuestros honorarios por el acompañamiento. Cuéntenos su proyecto y le enviamos una cotización clara, sin costos sorpresa."),
    ("¿Cuánto tiempo tarda?", "Con los documentos completos, la inscripción de una SAS en la Cámara de Comercio suele tomar pocos días hábiles, y a continuación se tramita el RUT. El plazo total depende sobre todo de que los socios definan a tiempo la estructura, el capital y los estatutos. Desde la primera reunión le indicamos un cronograma."),
    ("¿Qué es un contrato de vesting y por qué lo necesito?", "Es un acuerdo por el cual un socio o colaborador clave adquiere su participación en la empresa de forma gradual, a medida que permanece y cumple metas. Protege a la sociedad y a los demás socios si alguien se retira al poco tiempo, porque evita que se lleve una parte de la empresa que todavía no ha ganado. Es especialmente útil en emprendimientos con varios fundadores o que buscan inversión."),
    ("¿Necesito registrar mi marca desde el inicio?", "Es muy recomendable. Inscribir la sociedad en la Cámara de Comercio no le da derechos sobre su marca: en Colombia, esos derechos se adquieren con el registro ante la Superintendencia de Industria y Comercio (SIC). Registrarla temprano evita que otro lo haga primero y le obligue a cambiar de nombre cuando su negocio ya es conocido."),
]
emp_body = f'''{hero("Emprendedores", "Cree su empresa en Colombia",
    '<p class="lead">¿Tiene un proyecto o una idea? Nos encargamos de todo lo legal para que arranque ya: constitución, registros, contratos y presencia digital.</p>',
    btn("Quiero crear mi empresa", "#formulario") + btn("Escríbanos por WhatsApp", wa_link("Hola, quiero crear mi empresa."), "secondary", True), trail, rating=G_REVIEWS_URL)}
{trust_bar()}

    {photo_section("crear")}
      <div class="container narrow">
        {section_head("Todo incluido", "Todo lo que necesita para arrancar")}
        <ul class="checklist two reveal">
          <li>Constitución y registro de su sociedad (SAS u otra)</li>
          <li>Registro tributario (RUT) ante la DIAN</li>
          <li>Registro de su marca ante la SIC</li>
          <li>Contratos de prestación de servicios</li>
          <li>Contratos laborales para vincular a su equipo</li>
          <li>Política de privacidad y tratamiento de datos personales</li>
          <li>Acuerdo de socios y contrato de <em>vesting</em></li>
          <li>Apoyo de nuestros aliados en dominio, hosting, página web y correos corporativos</li>
          <li>Apoyo de nuestros aliados en su primera estrategia de mercadeo</li>
        </ul>
      </div>
    </section>
{team_section(["garcia", "leidy", "martinez"], "Sus abogados para crear su empresa")}

    <section class="section section-alt" id="por-que">
      <div class="container">
        {section_head("Por qué elegirnos", "¿Por qué contratar a G&amp;M?")}
        {why_method(why_items("derecho comercial y societario"), [("Conversamos sobre su idea", "Entendemos su proyecto, sus socios y sus planes."), ("Definimos la estructura", "Elegimos el tipo de sociedad y los documentos que necesita."), ("Tramitamos y redactamos", "Registros, contratos y políticas, sin que usted pierda tiempo."), ("Su empresa lista para operar", "Arranca con sus papeles en regla y respaldo legal.")], "Razones para elegirnos", "Cómo funciona", why_hl="h3", label_tag="p")}
      </div>
    </section>
{faq_section("Preguntas frecuentes sobre crear empresa en Colombia", faq_emp, draft=True)}
{(bm := blog_module("empresa", alt=True))}
{form("Crear mi empresa", "Cuéntenos sobre su proyecto", "Contáctenos sin compromiso: haga de sus ideas una realidad.", "Quiero crear mi empresa", alt=not bm, preselect="Crear mi empresa", related_keys=["comercial", "tributario", "laboral"])}
'''
pages.append(page("/crear-empresa-colombia/", "Crear Empresa en Colombia | Constituya su SAS | G&amp;M",
    "Constituimos su empresa, la registramos ante la DIAN y la SIC, y preparamos sus contratos y políticas. Todo para que su emprendimiento arranque seguro.",
    "/crear-empresa-colombia/", emp_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_emp)], "Hola, quiero crear mi empresa."))

# ================================================================ 4.11 SECTORES
trail = [("Inicio", "/"), ("Sectores", "/sectores/")]
SECTOR_HELP = {
    "infra": (["Contratos de obra, suministro e interventoría", "Reclamaciones por desequilibrio económico", "Controversias con entidades públicas y contratistas", "Liquidación de contratos"], ["estatal", "publico"]),
    "licores": (["Contratos de distribución y comercialización", "Cumplimiento regulatorio del sector", "Registro y protección de marcas", "Asuntos tributarios del sector"], ["comercial", "tributario"]),
    "tecnologia": (["Contratos de desarrollo y licenciamiento de software", "Contratos de servicios tecnológicos", "Protección de intangibles y propiedad intelectual", "Protección de datos personales"], ["comercial", "empresa"]),
    "manufactura": (["Contratos de suministro y distribución", "Colaboración empresarial", "Gestión de riesgos en la cadena productiva", "Relaciones laborales y cumplimiento"], ["comercial", "laboral"]),
}
sec_blocks = ""
for i, (k, h, t) in enumerate(SECTORS):
    helps, rel = SECTOR_HELP[k]
    lis = "".join(f"<li>{x}</li>" for x in helps)
    sec_blocks += f'''
    <section class="section{" section-alt" if i % 2 == 0 else ""}">
      <div class="container split">
        <div class="reveal">{icon(k)}<h2>{h}</h2><p class="lead">{t}</p>{related(rel)}</div>
        <div class="reveal"><h3>Cómo le ayudamos</h3><ul class="checklist">{lis}</ul></div>
      </div>
    </section>'''
sec_body = f'''{hero("Sectores", "Experiencia legal por sector",
    '<p class="lead">Conocemos los riesgos y la regulación de los sectores en los que trabajan nuestros clientes. Así proponemos soluciones jurídicas prácticas para cada industria.</p>',
    btn("Agendar consulta", "/inicio/contacto/#formulario"), trail)}
{sec_blocks}

{blog_module("sectores", alt=True)}
{cta_band("¿Su empresa está en uno de estos sectores?", "Hablemos de los riesgos legales de su industria y cómo anticiparlos.", wa_msg="Hola, quiero información sobre asesoría legal para mi sector.")}
'''
pages.append(page("/sectores/", "Abogados por Sector: Infraestructura y más | G&amp;M",
    "Experiencia legal en infraestructura, licores, tecnología y manufactura: contratos, regulación, contratación estatal y defensa de su empresa en Colombia.",
    "/sectores/", sec_body, [legal_service_schema(), breadcrumb_schema(trail)],
    "Hola, quiero información sobre asesoría legal para mi sector."))

# ================================================================ 4.14 CONTACTO
trail = [("Inicio", "/"), ("Contacto", "/inicio/contacto/")]
FORM_N[0] += 0
cont_form = form("Consulta general", "Escríbanos", "Le contactaremos a la brevedad.", "Enviar por WhatsApp", alt=False, preselect=None)
cont_body = f'''{hero("Contacto", "Contáctenos",
    '<p class="lead">Agende su primera consulta sin costo. Escríbanos por WhatsApp, llámenos o complete el formulario.</p>',
    btn("Escríbanos por WhatsApp", wa_link("Hola, quiero agendar una consulta con G&M Consultores Jurídicos."), "primary", True) + btn("Llamar " + PHONE_TXT, "tel:" + PHONE_TEL, "secondary"), trail)}

    <section class="section">
      <div class="container contact-grid">
        <div class="reveal">
          <div class="office">
            <h2>Oficina Bogotá</h2>
            <address>
              <p>{ADDRESS_1}</p>
              <p>{ADDRESS_2}</p>
              <p><span class="label">Tel. / WhatsApp:</span> <a href="tel:{PHONE_TEL}">{PHONE_TXT}</a></p>
              <p><a href="mailto:{EMAIL}">{EMAIL}</a></p>
              <p><span class="label">Horario:</span> lunes a sábado, 8:00 a. m. – 5:00 p. m.</p>
            </address>
            <p style="margin-top:1rem"><a href="{MAP_LINK}" target="_blank" rel="noopener" class="btn btn-secondary btn-sm">Cómo llegar</a></p>
          </div>
          <div class="office">
            <h2>Estados Unidos</h2>
            <p><span class="label">Tel. / WhatsApp:</span> <a href="tel:{US_PHONE_TEL}">{US_PHONE_TXT}</a></p>
            <p><a href="mailto:{US_EMAIL}">{US_EMAIL}</a></p>
          </div>
          <div class="office">
            <h2>Redes sociales</h2>
            <p><a href="{IG}" target="_blank" rel="noopener">Instagram @gymconsultoresjuridicos</a></p>
            <p><a href="{LI}" target="_blank" rel="noopener">LinkedIn: G&amp;M Consultores Jurídicos</a></p>
          </div>
        </div>
        <div id="formulario">
{cont_form.replace('<section class="section" id="formulario">', '<div>').replace('<div class="container narrow">', '<div>', 1).rsplit('</section>', 1)[0] + '</div>'}
        </div>
      </div>
      <div class="container">
        <div class="map-box reveal">
          <div>
            <p><strong>Mapa de la oficina en Bogotá</strong><br>{ADDRESS_1}</p>
            <button type="button" class="btn btn-primary" data-map-src="{html.escape(MAP_EMBED)}">Ver mapa</button>
            <p class="form-note">Al cargar el mapa se conectará con Google Maps.</p>
          </div>
        </div>
      </div>
    </section>
'''
pages.append(page("/inicio/contacto/", "Contacto | G&amp;M Consultores Jurídicos Bogotá",
    "Contacte a G&amp;M Consultores Jurídicos: Calle 93A # 13-24, Piso 5, Edificio QBO, Bogotá. Tel. y WhatsApp (+57) 323 309 7429. Primera consulta sin costo.",
    "/inicio/contacto/", cont_body,
    [legal_service_schema(), breadcrumb_schema(trail), {"@type": "ContactPage", "url": DOMAIN + "/inicio/contacto/", "about": {"@id": ORG_ID}}],
    "Hola, quiero agendar una consulta con G&M Consultores Jurídicos."))

# ================================================================ 4.15 LEGAL
trail = [("Inicio", "/"), ("Política de Tratamiento de Datos", "/politica-de-tratamiento-de-datos/")]
priv_body = f'''{hero("Legal", "Política de Tratamiento de Datos Personales",
    '<p class="lead">En cumplimiento de la Ley 1581 de 2012 y sus decretos reglamentarios.</p>', "", trail)}
    <section class="section">
      <div class="container narrow prose">
        <h2>1. Responsable del tratamiento</h2>
        <p><strong>G&amp;M Consultores Jurídicos</strong>, con domicilio en {ADDRESS_1}, {ADDRESS_2}. Correo electrónico: <a href="mailto:{EMAIL}">{EMAIL}</a>. Teléfono: {PHONE_TXT}.</p>

        <h2>2. Datos que recolectamos</h2>
        <p>Recolectamos los datos que usted nos suministra voluntariamente a través de este sitio web, WhatsApp, correo electrónico o teléfono: nombre, número de celular, correo electrónico, empresa, área de interés y la información que decida compartir sobre su consulta.</p>

        <h2>3. Finalidades</h2>
        <ul>
          <li>Atender y responder sus solicitudes de información y de consulta.</li>
          <li>Agendar reuniones y prestar los servicios jurídicos contratados.</li>
          <li>Enviar propuestas de servicios y comunicaciones relacionadas con su solicitud.</li>
          <li>Cumplir obligaciones legales y contractuales.</li>
        </ul>

        <h2>4. Derechos del titular</h2>
        <p>Como titular de los datos, usted tiene derecho a conocer, actualizar y rectificar sus datos; solicitar prueba de la autorización otorgada; ser informado sobre el uso dado a sus datos; presentar quejas ante la Superintendencia de Industria y Comercio; revocar la autorización y solicitar la supresión de sus datos cuando no exista un deber legal o contractual de conservarlos; y acceder en forma gratuita a sus datos personales.</p>

        <h2>5. Procedimiento para consultas y reclamos</h2>
        <p>Puede ejercer sus derechos escribiendo a <a href="mailto:{EMAIL}">{EMAIL}</a>, indicando su nombre, documento de identidad, la descripción de su solicitud y un medio de contacto. Las consultas se atenderán dentro de los diez (10) días hábiles siguientes a su recibo y los reclamos dentro de los quince (15) días hábiles siguientes, en los términos de la Ley 1581 de 2012.</p>

        <h2>6. Seguridad y confidencialidad</h2>
        <p>Adoptamos medidas técnicas, humanas y administrativas para proteger sus datos contra pérdida, consulta, uso o acceso no autorizado. La información que nos comparte sobre su caso está además protegida por el secreto profesional.</p>

        <h2>7. Transferencia y transmisión</h2>
        <p>No vendemos ni cedemos sus datos. Solo podrán ser transmitidos a proveedores que nos prestan servicios (por ejemplo, de correo o almacenamiento) bajo deber de confidencialidad, o cuando lo exija una autoridad competente.</p>

        <h2>8. Servicios de terceros en este sitio web</h2>
        <p>Para mostrar algunos contenidos, este sitio utiliza servicios de terceros: SociableKIT, para mostrar las reseñas que nuestros clientes publican en Google; Google Maps, para el mapa de nuestra oficina (solo se carga si usted lo solicita); Google Fonts, para las tipografías; y WhatsApp, cuando usted decide escribirnos por ese medio. Al cargarse, estos servicios pueden recibir datos técnicos de su navegador, como su dirección IP, y usar sus propias cookies, conforme a sus respectivas políticas de privacidad. G&amp;M Consultores Jurídicos no recibe esa información ni la usa para otras finalidades.</p>

        <h2>9. Vigencia</h2>
        <p>Esta política rige desde su publicación. Los datos se conservarán durante el tiempo necesario para cumplir las finalidades descritas y las obligaciones legales aplicables.</p>
      </div>
    </section>
'''
pages.append(page("/politica-de-tratamiento-de-datos/", "Política de Tratamiento de Datos | G&amp;M Consultores Jurídicos",
    "Política de tratamiento de datos personales de G&amp;M Consultores Jurídicos, conforme a la Ley 1581 de 2012: finalidades, derechos del titular y procedimientos.",
    "", priv_body, [legal_service_schema(), breadcrumb_schema(trail)],
    "Hola, tengo una consulta sobre el tratamiento de mis datos personales."))

trail = [("Inicio", "/"), ("Aviso legal", "/aviso-legal/")]
aviso_body = f'''{hero("Legal", "Aviso legal y términos de uso", "", "", trail)}
    <section class="section">
      <div class="container narrow prose">
        <h2>Titular del sitio</h2>
        <p>Este sitio web pertenece a <strong>G&amp;M Consultores Jurídicos</strong>, con domicilio en {ADDRESS_1}, {ADDRESS_2}. Contacto: <a href="mailto:{EMAIL}">{EMAIL}</a> · {PHONE_TXT}.</p>

        <h2>Carácter informativo</h2>
        <p>La información publicada en este sitio es de carácter general y no constituye asesoría legal para un caso concreto. El envío de un mensaje a través del sitio no crea por sí mismo una relación abogado-cliente. Para recibir asesoría sobre su situación, contáctenos y agende una consulta.</p>

        <h2>Propiedad intelectual</h2>
        <p>Los textos, el logotipo, el diseño y los demás contenidos de este sitio son propiedad de G&amp;M Consultores Jurídicos o se usan con autorización. No pueden reproducirse sin permiso previo y por escrito.</p>

        <h2>Enlaces externos</h2>
        <p>El sitio puede contener enlaces a sitios de terceros (por ejemplo, WhatsApp, Google Maps, Instagram o LinkedIn). G&amp;M Consultores Jurídicos no es responsable del contenido ni de las políticas de esos sitios.</p>

        <h2>Datos personales</h2>
        <p>El tratamiento de los datos que usted nos suministra se rige por nuestra <a href="/politica-de-tratamiento-de-datos/">Política de Tratamiento de Datos Personales</a>.</p>

        <h2>Ley aplicable</h2>
        <p>Estos términos se rigen por las leyes de la República de Colombia.</p>
      </div>
    </section>
'''
pages.append(page("/aviso-legal/", "Aviso Legal | G&amp;M Consultores Jurídicos",
    "Aviso legal y términos de uso del sitio web de G&amp;M Consultores Jurídicos, firma de abogados con sede en Bogotá, Colombia.",
    "", aviso_body, [legal_service_schema(), breadcrumb_schema(trail)],
    "Hola, quiero información sobre G&M Consultores Jurídicos."))

# ================================================================ 404
nf_body = f'''{hero("Error 404", "No encontramos esta página",
    '<p class="lead">Es posible que la dirección haya cambiado. Estos enlaces pueden ayudarle:</p>' + related(["comercial", "estatal", "tributario", "laboral", "publico", "empresa"]),
    btn("Ir al inicio", "/") + btn("Contacto", "/inicio/contacto/", "secondary"))}
{blog_module("404")}
'''
page("/404.html", "Página no encontrada | G&amp;M Consultores Jurídicos",
    "La página que busca no existe. Visite el inicio de G&amp;M Consultores Jurídicos.", "", nf_body, [legal_service_schema()],
    "Hola, quiero información sobre G&M Consultores Jurídicos.", noindex=True)

# ================================================================ BLOG ("GyM_website_blogs.md" §4–§6)
LASTMOD = {}  # sitemap date of the blog pages (the article's "updated")
PER_PAGE = 12
BLOG_WA = "Hola, leí un artículo del blog de G&M Consultores Jurídicos y quiero hacer una consulta."
RSS_LINK = '\n  <link rel="alternate" type="application/rss+xml" title="Blog de G&amp;M Consultores Jurídicos" href="/blog/feed.xml">'
SERVICE_ANCHOR = {"comercial": "abogados comerciales", "estatal": "abogados en contratación estatal", "tributario": "abogados tributarios",
                  "dian": "abogados tributarios", "laboral": "abogados laborales", "publico": "abogados en derecho público",
                  "empresa": "abogados para crear empresa", "penal": "abogados penalistas",
                  "extincion": "abogados en extinción de dominio"}

shutil.rmtree(os.path.join(ROOT, "blog"), ignore_errors=True)  # generated folder: rebuilt from content/blog/

def blog_hero(trail, h1, sub="", extra=""):
    return f'''    <section class="hero hero-blog">
      <div class="container narrow">
        {breadcrumb_html(trail)}{extra}
        <h1>{h1}</h1>
        {sub}
      </div>
    </section>'''

def chip_bar(active):
    """§4.2: real links to the category pages (Google follows them); a category with no article has no chip."""
    def chip(href, text, on):
        return f'<a href="{href}"{" aria-current=\"page\"" if on else ""}>{text}</a>'
    chips = [chip("/blog/", "Todos", active is None)]
    chips += [chip(f"/blog/{c}/", B.CATEGORIES[c]["name"], active == c) for c in B.CATEGORIES if CAT_ARTS[c]]
    return f'<nav class="chip-bar" aria-label="Categorías del blog">{"".join(chips)}</nav>'

def pagination(base, n, cur):
    if n < 2:
        return ""
    url = lambda i: base if i == 1 else f"{base}pagina/{i}/"
    prev = f'<a href="{url(cur - 1)}" rel="prev">← Anteriores</a>' if cur > 1 else ""
    nxt = f'<a href="{url(cur + 1)}" rel="next">Siguientes →</a>' if cur < n else ""
    nums = "".join(f'<a href="{url(i)}"{" aria-current=\"page\"" if i == cur else ""}>{i}</a>' for i in range(1, n + 1))
    return f'<nav class="pagination" aria-label="Páginas">{prev}{nums}{nxt}</nav>'

def post_grid(arts):
    return f'<div class="post-grid">{"".join(post_card(a) for a in arts)}</div>'

def avatar(key, size):
    m = TEAM[key]
    if m["photo"]:
        return f'<img class="avatar" src="/img/equipo/{m["photo"]}" alt="" width="{size}" height="{size}" loading="lazy">'
    return f'<span class="avatar avatar-initials" aria-hidden="true">{m["initials"]}</span>'

def chunk(lst, n):
    return [lst[i:i + n] for i in range(0, len(lst), n)] or [[]]

def newest(arts):
    return max(a["updated"] for a in arts)

if BLOG_ON:
    # ---------------------------------------------------------------- /blog/ and /blog/pagina/N/
    featured = next((a for a in ARTICLES if a["featured"]), ARTICLES[0])
    rest = [a for a in ARTICLES if a is not featured]
    groups = chunk(rest, PER_PAGE)
    for i, grp in enumerate(groups, 1):
        path = "/blog/" if i == 1 else f"/blog/pagina/{i}/"
        trail = [("Inicio", "/"), ("Blog", "/blog/")] + ([(f"Página {i}", path)] if i > 1 else [])
        feat = ""
        if i == 1:
            fa = featured
            feat = f'''
        <article class="post-featured">
          <img src="/img/blog/{esc(fa["image"])}" alt="" width="1200" height="675" fetchpriority="high" decoding="async">
          <div class="post-card-body">
            <p class="post-tag">{B.CATEGORIES[fa["category"]]["name"]}</p>
            <h2><a href="{fa["url"]}">{esc(fa["title"])}</a></h2>
            <p class="post-excerpt">{esc(fa["summary"])}</p>
            <p class="post-meta">Por {TEAM[fa["author"]]["name"]} · <time datetime="{fa["published"].isoformat()}">{B.date_short(fa["published"])}</time> · {fa["minutes"]} min de lectura</p>
          </div>
        </article>'''
        recent = f'''
        <h2 class="post-list-title">Artículos recientes</h2>
        {post_grid(grp)}''' if grp else ""
        body = f'''{blog_hero(trail, "Blog jurídico: guías de derecho para empresas en Colombia" + (f" (página {i})" if i > 1 else ""),
            '<p class="lead">Respuestas claras a las preguntas legales y tributarias de su empresa, escritas y revisadas por nuestros abogados.</p>')}

    <section class="section">
      <div class="container">
        {chip_bar(None)}{feat}{recent}
        {pagination("/blog/", len(groups), i)}
      </div>
    </section>

{cta_band("¿Su caso necesita más que una guía?", "Hable con un abogado: la primera asesoría es sin costo.", wa_msg=BLOG_WA)}
'''
        title = "Blog Jurídico para Empresas en Colombia | G&amp;M" if i == 1 else f"Blog Jurídico para Empresas – Página {i} | G&amp;M"
        pages.append(page(path, title,
            "Guías prácticas de derecho comercial, tributario, laboral y público para empresas en Colombia, escritas por los abogados de G&amp;M Consultores Jurídicos.",
            "/blog/", body,
            [legal_service_schema(), breadcrumb_schema(trail),
             {"@type": "Blog", "@id": DOMAIN + "/blog/#blog", "name": "Blog de G&M Consultores Jurídicos", "url": DOMAIN + "/blog/",
              "inLanguage": "es-CO", "publisher": {"@id": ORG_ID}}],
            BLOG_WA, head_extra=RSS_LINK))
        LASTMOD[path] = newest(ARTICLES)

    # ---------------------------------------------------------------- /blog/<category>/ (§5)
    for c, cat in B.CATEGORIES.items():
        arts = CAT_ARTS[c]
        if not arts:
            continue  # no article: no page and no chip
        thin = len(arts) < 3  # §5: noindex until the category has 3 articles
        groups = chunk(arts, PER_PAGE)
        pillar = SERVICES[cat["services"][0]][0]
        for i, grp in enumerate(groups, 1):
            base = f"/blog/{c}/"
            path = base if i == 1 else f"{base}pagina/{i}/"
            trail = [("Inicio", "/"), ("Blog", "/blog/"), (cat["name"], base)] + ([(f"Página {i}", path)] if i > 1 else [])
            body = f'''{blog_hero(trail, cat["h1"] + (f" (página {i})" if i > 1 else ""), f'<p class="lead">{cat["intro"]}</p>')}

    <section class="section">
      <div class="container">
        {chip_bar(c)}
        {post_grid(grp)}
        {pagination(base, len(groups), i)}
        <aside class="category-cta">
          <h2>{cat["cta"]}</h2>
          <p>La primera asesoría es sin costo: le explicamos su situación y las acciones a seguir.</p>
          <div class="actions">{btn("Ver el servicio", pillar, "secondary")}{btn("Agendar consulta", pillar + "#formulario")}</div>
        </aside>
      </div>
    </section>
'''
            title = cat["title"] if i == 1 else cat["title"].replace(" | ", f" – Página {i} | ", 1)
            pages_path = page(path, title, cat["desc"], "/blog/", body,
                [legal_service_schema(), breadcrumb_schema(trail),
                 {"@type": "CollectionPage", "@id": DOMAIN + path, "url": DOMAIN + path, "name": html.unescape(cat["h1"]),
                  "inLanguage": "es-CO", "isPartOf": {"@id": DOMAIN + "/blog/#blog"}}],
                BLOG_WA, noindex=thin, head_extra=RSS_LINK)
            if not thin:
                pages.append(pages_path)
                LASTMOD[path] = newest(grp)

    # ---------------------------------------------------------------- articles (§6)
    def short(t, n=42):
        return t if len(t) <= n else t[:n].rsplit(" ", 1)[0] + "…"

    for a in ARTICLES:
        cat = B.CATEGORIES[a["category"]]
        m = TEAM[a["author"]]
        svc_url = SERVICES[a["service"]][0]
        trail = [("Inicio", "/"), ("Blog", "/blog/"), (cat["name"], f"/blog/{a['category']}/"), (esc(short(a["title"])), a["url"])]
        updated = f' · Actualizado <time datetime="{a["updated"].isoformat()}">{B.date_long(a["updated"])}</time>' if a["updated"] != a["published"] else ""
        draft_note = '\n        <p class="draft-note">BORRADOR · vista previa local: este artículo no está publicado.</p>' if a["draft"] else ""
        meta = f'''
        <div class="article-meta">
          {avatar(a["author"], 40)}
          <p>Por <a href="/equipo/#{m["slug"]}"><strong>{m["name"]}</strong></a>, {m["title"]}<br>
          Publicado <time datetime="{a["published"].isoformat()}">{B.date_long(a["published"])}</time>{updated} · {a["minutes"]} min de lectura</p>
        </div>'''
        # in-text call to action after the second H2 section (§6, block 8)
        cta = f'''<aside class="article-cta">
            <p><strong>¿Necesita ayuda con su caso?</strong> Nuestros <a href="{svc_url}">{SERVICE_ANCHOR[a["service"]]}</a> lo revisan sin costo en una primera asesoría.</p>
            <a href="{svc_url}#formulario" class="btn btn-primary">Agendar consulta</a>
          </aside>'''
        parts = a["html"].split("<h2")
        if len(parts) > 3:
            body_html = "<h2".join(parts[:3]) + cta + "\n<h2" + "<h2".join(parts[3:])
        else:
            body_html = a["html"] + cta
        toc_items = list(a["toc"]) + ([("preguntas-frecuentes", "Preguntas frecuentes")] if a["faqs"] else [])
        toc = ""
        if len(toc_items) >= 2:
            lis = "".join(f'<li><a href="#{i}">{t}</a></li>' for i, t in toc_items)
            toc = f'''
          <details class="toc"><summary>Contenido del artículo</summary><ol>{lis}</ol></details>'''
        faq = ""
        if a["faqs"]:
            items = "".join(f'''
            <details><summary><h3>{esc(q)}</h3></summary><div class="answer"><p>{esc(ans)}</p></div></details>''' for q, ans in a["faqs"])
            faq = f'''
          <h2 id="preguntas-frecuentes">Preguntas frecuentes</h2>
          <div class="faq">{items}
          </div>'''
        from urllib.parse import quote
        full = DOMAIN + a["url"]
        share = f'''
          <div class="share"><span>Compartir:</span>
            <a href="https://www.linkedin.com/sharing/share-offsite/?url={quote(full, safe="")}" target="_blank" rel="noopener">LinkedIn</a>
            <a href="https://wa.me/?text={quote(a["title"] + " " + full, safe="")}" target="_blank" rel="noopener">WhatsApp</a>
            <button type="button" class="copy-link" data-copy="{full}">Copiar enlace</button>
          </div>'''
        related_posts = pick_posts([a["category"]], exclude={a["url"]})
        related_html = f'''
    <section class="section section-alt">
      <div class="container">
        {section_head("Blog", "Artículos relacionados")}
        <div class="post-grid post-row">{"".join(post_card(r) for r in related_posts)}</div>
      </div>
    </section>''' if related_posts else ""
        body = f'''{blog_hero(trail, esc(a["title"]), meta + draft_note, f'\n        <p class="post-tag"><a href="/blog/{a["category"]}/">{cat["name"]}</a></p>')}

    <section class="section article-section">
      <div class="container article">
        <div class="answer-box"><p class="answer-label">En resumen</p><p>{esc(a["summary"])}</p></div>
        <figure class="article-figure"><img src="/img/blog/{esc(a["image"])}" alt="{esc(a["image_alt"])}" width="1200" height="675" fetchpriority="high" decoding="async"></figure>{toc}
        <div class="article-body">
          {body_html}{faq}
        </div>
        <aside class="author-box">
          {avatar(a["author"], 72)}
          <div>
            <p class="author-label">Sobre el autor</p>
            <p class="author-name"><a href="/equipo/#{m["slug"]}">{m["name"]}</a></p>
            <p class="author-role">{m["title"]} · {m["cred"]}</p>
          </div>
        </aside>
        <p class="article-notice">Este artículo es informativo y refleja la normativa vigente a la fecha de su actualización. No constituye asesoría legal para un caso particular.</p>{share}
      </div>
    </section>
{related_html}
{cta_band(f"Hable con un abogado {cat['area']}", "La primera asesoría es sin costo: le explicamos su situación y las acciones a seguir.", (f"Agendar consulta", svc_url + "#formulario"), wa_msg=BLOG_WA)}
'''
        schema = [legal_service_schema(), breadcrumb_schema(trail[:-1] + [(a["title"], a["url"])]),
                  {"@type": "BlogPosting", "@id": full + "#articulo", "headline": a["title"], "description": a["description"],
                   "image": f"{DOMAIN}/img/blog/{a['image']}", "datePublished": a["published"].isoformat(),
                   "dateModified": a["updated"].isoformat(),
                   "author": {"@type": "Person", "name": m["name"], "jobTitle": m["title"], "url": f"{DOMAIN}/equipo/#{m['slug']}"},
                   "publisher": {"@id": ORG_ID}, "mainEntityOfPage": full, "articleSection": cat["name"],
                   "keywords": a["keyword"], "inLanguage": "es-CO", "isPartOf": {"@id": DOMAIN + "/blog/#blog"}}]
        if a["faqs"]:
            schema.append(faq_schema(a["faqs"]))
        head = RSS_LINK + f'''
  <meta property="article:published_time" content="{a["published"].isoformat()}">
  <meta property="article:modified_time" content="{a["updated"].isoformat()}">'''
        p = page(a["url"], esc(a["meta_title"]), esc(a["description"]), "/blog/", body, schema, BLOG_WA,
                 noindex=a["draft"], og_type="article", og_title=esc(a["title"]),
                 og_image=(f"{DOMAIN}/img/blog/{esc(a['image'])}", 1200, 675, esc(a["image_alt"])), head_extra=head)
        if not a["draft"]:
            pages.append(p)
            LASTMOD[p] = a["updated"]

    # ---------------------------------------------------------------- /blog/feed.xml (RSS 2.0, latest 20)
    from email.utils import format_datetime
    import datetime as _dt
    def rfc822(d):
        return format_datetime(_dt.datetime(d.year, d.month, d.day, 8, 0, tzinfo=_dt.timezone(_dt.timedelta(hours=-5))))
    items = "".join(f'''
    <item>
      <title>{esc(a["title"])}</title>
      <link>{DOMAIN}{a["url"]}</link>
      <guid isPermaLink="true">{DOMAIN}{a["url"]}</guid>
      <description>{esc(a["description"])}</description>
      <category>{B.CATEGORIES[a["category"]]["name"]}</category>
      <pubDate>{rfc822(a["published"])}</pubDate>
    </item>''' for a in ARTICLES[:20] if not a["draft"])
    with open(os.path.join(ROOT, "blog", "feed.xml"), "w", encoding="utf-8", newline="\n") as f:
        f.write(f'''<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>Blog de G&amp;M Consultores Jurídicos</title>
    <link>{DOMAIN}/blog/</link>
    <atom:link href="{DOMAIN}/blog/feed.xml" rel="self" type="application/rss+xml"/>
    <description>Guías prácticas de derecho para empresas en Colombia, escritas por los abogados de G&amp;M Consultores Jurídicos.</description>
    <language>es-co</language>{items}
  </channel>
</rss>
''')

# An article names an FAQ question that does not exist on any service page (§7.3)
_missing = [f"faq_link '{q}' (en {u}) no coincide con ninguna pregunta frecuente de una página de servicio. Copie la pregunta exacta"
            for q, u in GUIDES.items() if q not in GUIDES_USED]
B.report(_missing, [])

# ================================================================ sitemap
urls = "".join(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>{LASTMOD.get(p, '2026-12-12')}</lastmod></url>\n" for p in pages)
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
# ================================================================ /admin/ panel (Sveltia CMS, §13)
# CMS_AUTH_URL: address of the sign-in service on Cloudflare (admin/CONFIGURACION.md, step 1). Until it is set,
# "Iniciar sesión con GitHub" cannot work.
CMS_REPO = "filowil116/WebSite_GyM"
CMS_AUTH_URL = "https://sveltia-cms-auth.crimson-recipe-401d.workers.dev"
os.makedirs(os.path.join(ROOT, "admin"), exist_ok=True)
with open(os.path.join(ROOT, "admin", "config.yml"), "w", encoding="utf-8", newline="\n") as f:
    f.write(B.cms_config(TEAM, TEAM_ORDER, SERVICES, CMS_REPO, CMS_AUTH_URL, DOMAIN))
print("\n".join(pages))
