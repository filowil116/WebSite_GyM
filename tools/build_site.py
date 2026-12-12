# -*- coding: utf-8 -*-
"""Generates every page of the G&M site, plus sitemap.xml, from the content in this file.

Usage (from the repository root):
    python tools/build_site.py

The HTML it writes is plain static files that Nginx serves directly; there is no build step on the server.
Edit content HERE, then run the script: hand edits to the generated index.html files are overwritten.
Only the HTML pages and sitemap.xml are generated; css/, js/ and img/ are edited directly.
"""
import json, os, sys, html

ROOT = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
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
}
def icon(name):
    return f'<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'

WA_SVG = '<svg viewBox="0 0 32 32" aria-hidden="true"><path fill="currentColor" d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3Zm0 23.6a10.6 10.6 0 0 1-5.4-1.5l-.4-.2-3.9 1 1-3.8-.2-.4A10.6 10.6 0 1 1 16 26.6Zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.7 3.7 0 0 0-1.1 2.7 6.4 6.4 0 0 0 1.3 3.4 14.7 14.7 0 0 0 5.7 5c2.1.9 2.9 1 4 .8a3.4 3.4 0 0 0 2.2-1.6 2.8 2.8 0 0 0 .2-1.6c-.1-.2-.3-.3-.6-.4Z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 7.2A4.8 4.8 0 1 0 12 16.8 4.8 4.8 0 0 0 12 7.2Zm0 7.9a3.1 3.1 0 1 1 0-6.2 3.1 3.1 0 0 1 0 6.2Zm6.1-8.1a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0ZM21.4 8c-.1-1.6-.4-3-1.6-4.2S17.6 2.3 16 2.2c-1.6-.1-6.4-.1-8 0-1.6.1-3 .4-4.2 1.6S2.3 6.4 2.2 8c-.1 1.6-.1 6.4 0 8 .1 1.6.4 3 1.6 4.2s2.6 1.5 4.2 1.6c1.6.1 6.4.1 8 0 1.6-.1 3-.4 4.2-1.6s1.5-2.6 1.6-4.2c.1-1.6.1-6.4 0-8Zm-2.1 9.9a3.2 3.2 0 0 1-1.8 1.8c-1.3.5-4.3.4-5.6.4s-4.4.1-5.6-.4a3.2 3.2 0 0 1-1.8-1.8c-.5-1.3-.4-4.3-.4-5.6s-.1-4.4.4-5.6a3.2 3.2 0 0 1 1.8-1.8C7.6 4.4 10.7 4.5 12 4.5s4.4-.1 5.6.4a3.2 3.2 0 0 1 1.8 1.8c.5 1.3.4 4.3.4 5.6s.1 4.4-.4 5.6Z"/></svg>'
LI_SVG = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.9 21H2.8V8.9h4.1V21ZM4.8 7.2a2.4 2.4 0 1 1 0-4.8 2.4 2.4 0 0 1 0 4.8ZM21.2 21h-4.1v-5.9c0-1.4 0-3.2-2-3.2s-2.2 1.5-2.2 3.1v6H8.8V8.9h3.9v1.7h.1a4.3 4.3 0 0 1 3.9-2.1c4.1 0 4.9 2.7 4.9 6.3V21Z"/></svg>'

# ---------------------------------------------------------------- team data
TEAM = {
    "garcia": dict(name="Wilson E. García V.", initials="WG", title="Derecho Público, Contratación y Comercial",
        bio="Abogado, magíster en Derecho del Estado con énfasis en Derecho Público. Cuenta con más de 7 años de experiencia en litigios con el sector público, contratación pública y comercial, y como consultor en asuntos comerciales y societarios.",
        photo="wilson-e-garcia-abogado-gm-consultores-juridicos.webp",
        alt="Wilson E. García V., abogado en derecho público y comercial de G&M Consultores Jurídicos",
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
    "jaramillo": dict(name="Wilson Jaramillo", initials="WJ", title="Derecho Penal",
        bio="Abogado, magíster en Derecho Penal y especialista en Derecho Penal, Derecho Procesal Penal y Derechos Humanos. Más de 20 años de experiencia en litigio penal y 10 años en extinción de dominio.",
        photo=None, alt="", areas=["dian", "tributario"]),
    "leidy": dict(name="Leidy A. Valderrama", initials="LV", title="Comercial, Laboral y Público",
        bio="Abogada con experiencia en derecho comercial, laboral y público.",
        photo="leidy-a-valderrama-abogada-gm-consultores-juridicos.webp",
        alt="Leidy A. Valderrama, abogada de G&M Consultores Jurídicos",
        areas=["comercial", "laboral", "publico"]),
    "moncayo": dict(name="María F. Moncayo", initials="MM", title="Derecho Laboral y Función Pública",
        bio="Abogada especialista en derecho procesal, con experiencia en derecho laboral y función pública.",
        photo=None, alt="", areas=["laboral", "publico"]),
}
TEAM_ORDER = ["garcia", "martinez", "gloria", "jaramillo", "rodriguez", "leidy", "moncayo"]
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
G_REVIEW_WRITE = "https://g.page/r/CRMy_UWk8UCREAE/review"
G_REVIEWS_URL = "https://maps.app.goo.gl/NQSsiNi3HCQr26oF7"  # Google Business Profile (doc §7.4)
REVIEWS = [  # verbatim; order 1 → 3 → 2 → 4 → 5 → 6 (doc §7.3)
    ("Julian C.", "Se mostraron dispuestos a ayudar desde el primer instante, se involucran de forma atenta y profesional con el caso, escuchando y atendiendo las preocupaciones del cliente, recomendados"),
    ("Jefferson Camilo T.", "Excelente servicio, profesionalismo y atención personalizada. Me explicaron todo con claridad y lograron resolver mi caso de manera favorable. Altamente recomendados."),
    ("Luz Elena T.", "Me acompañaron en todo mi proceso. Me asesoraron bastante, viendo todas las posibilidades, escuchándome, aconsejándome. Favoreciendo mis intereses y tomándose el tiempo que fuera necesario. Los recomiendo ampliamente."),
    ("Mariana", "Desde el primer momento me brindaron una excelente atención profesional y de alta calidad. Su equipo de abogados es atento y comprometido, me proporcionaron soluciones eficientes en el caso. Lo recomiendo, muy buen trabajo."),
    ("Viviana B.", "Excelente servicio, todo el tiempo nos sentimos acompañados con nuestro caso. Siempre estuvieron atentos. Muchísimas gracias!"),
    ("Luna M.", "Han sido los mejores, asesorías muy buenas y entendibles la atención del doctor me facilitó la comprensión de muchas cosas"),
]
G_SVG = '<svg class="g-logo" viewBox="0 0 48 48" aria-hidden="true"><path fill="#EA4335" d="M24 9.5c3.54 0 6.71 1.22 9.21 3.6l6.85-6.85C35.9 2.38 30.47 0 24 0 14.62 0 6.51 5.38 2.56 13.22l7.98 6.19C12.43 13.72 17.74 9.5 24 9.5z"/><path fill="#4285F4" d="M46.98 24.55c0-1.57-.15-3.09-.38-4.55H24v9.02h12.94c-.58 2.96-2.26 5.48-4.78 7.18l7.73 6c4.51-4.18 7.09-10.36 7.09-17.65z"/><path fill="#FBBC05" d="M10.53 28.59c-.48-1.45-.76-2.99-.76-4.59s.27-3.14.76-4.59l-7.98-6.19C.92 16.46 0 20.12 0 24c0 3.88.92 7.54 2.56 10.78l7.97-6.19z"/><path fill="#34A853" d="M24 48c6.48 0 11.93-2.13 15.89-5.81l-7.73-6c-2.15 1.45-4.92 2.3-8.16 2.3-6.26 0-11.57-4.22-13.47-9.91l-7.98 6.19C6.51 42.62 14.62 48 24 48z"/></svg>'
STARS = '<span class="stars" aria-hidden="true">★★★★★</span>'

SERVICES = {
    "comercial": ("/abogado-derecho-comercial/", "Derecho Comercial y Societario", "Derecho Comercial"),
    "estatal": ("/abogado-contratacion-estatal/", "Contratación Estatal", "Contratación Estatal"),
    "tributario": ("/inicio/derecho-tributario/", "Derecho Tributario", "Derecho Tributario"),
    "dian": ("/abogado-tributario-dian/", "Defensa y acuerdos con la DIAN", "DIAN"),
    "laboral": ("/abogado-laboral/", "Derecho Laboral", "Derecho Laboral"),
    "publico": ("/inicio/abogado-publico/", "Derecho Público y Administrativo", "Derecho Público"),
    "empresa": ("/crear-empresa-colombia/", "Crear su empresa", "Crear su empresa"),
}
AREA_OPTIONS = ["Derecho Comercial y Societario", "Contratación Estatal", "Derecho Tributario",
                "Deudas o procesos con la DIAN", "Derecho Laboral", "Derecho Público y Administrativo",
                "Crear mi empresa", "Otro asunto"]

# ---------------------------------------------------------------- shared blocks
def menu(active):
    def a(href, text):
        cur = ' aria-current="page"' if href == active else ""
        return f'<a href="{href}"{cur}>{text}</a>'
    svc = "".join(
        f'<li{" class=\"indent\"" if k == "dian" else ""}>{a(SERVICES[k][0], SERVICES[k][1])}</li>'
        for k in ["comercial", "estatal", "tributario", "dian", "laboral", "publico", "empresa"])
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
          <li>{a("/sectores/", "Sectores")}</li>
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

def footer(wa_msg):
    svc = "".join(f'<li><a href="{SERVICES[k][0]}">{SERVICES[k][1]}</a></li>'
                  for k in ["comercial", "estatal", "tributario", "laboral", "publico", "empresa"])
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
          <li><a href="/sectores/">Sectores</a></li>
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
      </ul>
    </div>
  </footer>

  <a class="wa-float" href="{wa_link(wa_msg)}" target="_blank" rel="noopener" aria-label="Escríbanos por WhatsApp">{WA_SVG}</a>'''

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

def page(path, title, desc, h_active, body, schema_items, wa_msg, og_title=None, noindex=False):
    url = DOMAIN + path
    graph = {"@context": "https://schema.org", "@graph": schema_items}
    robots = '\n  <meta name="robots" content="noindex">' if noindex else ""
    doc = f'''<!DOCTYPE html>
<html lang="es-CO">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title}</title>
  <meta name="description" content="{desc}">{robots}
  <link rel="canonical" href="{url}">
  <meta name="theme-color" content="#223042">
  <meta property="og:type" content="website">
  <meta property="og:locale" content="es_CO">
  <meta property="og:site_name" content="G&amp;M Consultores Jurídicos">
  <meta property="og:title" content="{og_title or title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{DOMAIN}/img/og-image.jpg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Logotipo de G&amp;M Consultores Jurídicos">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/img/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700&amp;family=Lora:wght@500;600&amp;display=swap">
  <link rel="stylesheet" href="/css/style.css">
  <script type="application/ld+json">{json.dumps(graph, ensure_ascii=False)}</script>
  <script>document.documentElement.classList.add('js');</script>
  <script src="/js/main.js" defer></script>
</head>
<body>
  {header(h_active)}

  <main id="contenido">
{body}
  </main>

  {footer(wa_msg)}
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

def trust_bar(reviews=False):
    # TODO [CONFIRM]: "+25 años" pendiente de decisión (ver documento, sección 1.5)
    strip = f"\n        {reviews_strip()}" if reviews else ""
    return f'''    <section class="trust" aria-label="G&amp;M en cifras">
      <div class="container">
        <ul>
          <li><strong>+25</strong><span>años de experiencia de nuestro equipo</span></li>
          <li><strong>+450</strong><span>casos de éxito en causas legales</span></li>
          <li><strong>+80</strong><span>proyectos públicos y privados</span></li>
          <li><strong>2</strong><span>países: Colombia y Estados Unidos</span></li>
        </ul>{strip}
      </div>
    </section>'''

def section_head(eyebrow, h2, intro="", left=False):
    p = f"<p>{intro}</p>" if intro else ""
    eb = f'<p class="eyebrow">{eyebrow}</p>' if eyebrow else ""
    return f'<header class="section-head{" left" if left else ""} reveal">{eb}<h2>{h2}</h2>{p}</header>'

def cards(items, cols=3, icon_name=None):
    out = []
    for it in items:
        h3, text = it[0], it[1]
        ic = icon(it[2]) if len(it) > 2 and it[2] else (icon(icon_name) if icon_name else "")
        out.append(f'<article class="card reveal">{ic}<h3>{h3}</h3><p>{text}</p></article>')
    return f'<div class="grid grid-{cols}">{"".join(out)}</div>'

def steps(items):
    """Timeline (doc §6): an ordered list; CSS draws the line and the numbered circles."""
    lis = "".join(f'<li style="--i:{i}"><span class="step-num" aria-hidden="true">{i + 1}</span><h3>{h}</h3><p>{p}</p></li>'
                  for i, (h, p) in enumerate(items))
    return f'<ol class="timeline reveal" style="--n:{len(items)}">{lis}</ol>'

def why_block(area_phrase, alt=False):
    items = [
        ("Primera consulta sin costo", "Le escuchamos, analizamos su situación y le explicamos las acciones a seguir, nos contrate o no.", "chat"),
        ("Honorarios claros y a la medida", "Le presentamos una propuesta de honorarios clara desde el inicio, ajustada a la complejidad de su caso. Sin costos sorpresa.", "money"),
        ("Comunicación directa y constante", "Usted habla directamente con el abogado a cargo y recibe actualizaciones periódicas sobre el avance de su caso.", "people"),
        ("Especialistas y magísteres", f"Nuestro equipo de {area_phrase} cuenta con abogados especialistas y con maestría, con años de experiencia en casos reales.", "scale"),
        ("Su empresa siempre al día", "Le informamos sobre los cambios normativos que afectan su negocio, antes de que se conviertan en un problema.", "doc"),
        ("Ágiles y adaptables", "Trabajamos con empresas de todos los tamaños, con una metodología organizada y tiempos de respuesta definidos.", "clock"),
    ]
    return f'''    <section class="section{" section-alt" if alt else ""}">
      <div class="container">
        {section_head("Por qué elegirnos", "¿Por qué contratar a G&amp;M?")}
        {cards(items, 3)}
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

def team_section(keys, h2, alt=False, intro=""):
    """Lawyer carousel (doc §5): the area's lawyers first, then the rest of the team."""
    order = list(keys) + [k for k in TEAM_ORDER if k not in keys]
    n = len(order)
    cards_html = "\n          ".join(carousel_card(k, i + 1, n) for i, k in enumerate(order))
    return f'''    <section class="section{" section-alt" if alt else ""}">
      <div class="container">
        {section_head("Equipo", h2, intro)}
        <div class="carousel reveal" role="region" aria-roledescription="carrusel" aria-label="Equipo de abogados">
          <div class="carousel-track" tabindex="0">
          {cards_html}
          </div>
        </div>
        <p class="center" style="margin-top:2rem"><a href="/equipo/" class="btn btn-secondary">Conozca a todo el equipo</a></p>
      </div>
    </section>'''

def reviews_section():
    n = len(REVIEWS)
    cards_html = "\n            ".join(f'''<article class="slide review" role="group" aria-roledescription="diapositiva" aria-label="Reseña {i + 1} de {n}">
              <span class="quote-mark" aria-hidden="true">“</span>
              {STARS}<span class="sr-only">5 de 5 estrellas</span>
              <blockquote><p>{text}</p></blockquote>
              <a class="more read-more" href="{G_REVIEWS_URL}" target="_blank" rel="noopener">Leer más en Google <span aria-hidden="true">→</span></a>
              <p class="reviewer">{name}</p>
              <p class="verified">{G_SVG} Reseña verificada en Google</p>
            </article>''' for i, (name, text) in enumerate(REVIEWS))
    return f'''    <section class="section" id="resenas">
      <div class="container">
        {section_head("Testimonios", "Lo que dicen nuestros clientes")}
        <div class="reviews-grid">
          <aside class="rating-card reveal" aria-label="Calificación en Google">
            {G_SVG}
            <p class="rating-score">{G_RATING}</p>
            {STARS}<span class="sr-only">{G_RATING} de 5 estrellas</span>
            <p>Basado en <strong>{G_COUNT} reseñas</strong> en Google</p>
            <div class="rating-actions">
              <a class="btn btn-primary" href="{G_REVIEW_WRITE}" target="_blank" rel="noopener">Escriba su reseña</a>
              <a class="btn btn-secondary" href="{G_REVIEWS_URL}" target="_blank" rel="noopener">Ver todas en Google</a>
            </div>
          </aside>
          <div class="carousel reveal" role="region" aria-roledescription="carrusel" aria-label="Reseñas de clientes en Google">
            <div class="carousel-track" tabindex="0">
            {cards_html}
            </div>
          </div>
        </div>
      </div>
    </section>'''

def faq_section(h2, faqs, alt=False):
    items = "".join(f'''
          <details class="reveal"><summary><h3>{q}</h3></summary><div class="answer"><p>{a}</p></div></details>''' for q, a in faqs)
    return f'''    <section class="section{" section-alt" if alt else ""}" id="preguntas">
      <div class="container">
        {section_head("Preguntas frecuentes", h2)}
        <div class="faq">{items}
        </div>
      </div>
    </section>'''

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
def form(area_label, h2, intro, button, alt=True, short=False, preselect=None, section_id="formulario"):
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
        </form>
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

def hero(eyebrow, h1, sub_html, ctas_html, trail=None, aside="", cls="hero", image=None):
    bc = breadcrumb_html(trail) if trail else ""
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
          <div class="actions">{ctas_html}</div>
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
        <div class="actions">{ctas_html}</div>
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

def case_block(title, figures, text):
    figs = "".join(f"<div><strong>{n}</strong><span>{l}</span></div>" for n, l in figures)
    return f'''    <section class="section section-alt">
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
skyline = '''<svg class="hero-art reveal" viewBox="0 0 440 400" role="img" aria-label="Ilustración de edificios corporativos de vidrio">
          <rect x="0" y="0" width="440" height="400" rx="12" fill="#fff"/>
          <g fill="none" stroke="#223042" stroke-width="2">
            <path d="M60 360V150l70-30v240"/><path d="M130 360V90l80-40v310"/><path d="M210 360V130l90 30v200"/><path d="M300 360V200l70-20v180"/>
          </g>
          <g stroke="#4296f5" stroke-width="1.5" opacity=".9">
            <path d="M75 180h40M75 210h40M75 240h40M75 270h40M75 300h40M75 330h40"/>
            <path d="M148 110h44M148 140h44M148 170h44M148 200h44M148 230h44M148 260h44M148 290h44M148 320h44"/>
            <path d="M228 170h54M228 200h54M228 230h54M228 260h54M228 290h54M228 320h54"/>
            <path d="M315 225h40M315 255h40M315 285h40M315 315h40"/>
          </g>
          <path d="M30 360h380" stroke="#223042" stroke-width="3"/>
          <path d="M170 50v300" stroke="#e8eff6" stroke-width="2"/>
        </svg>'''

areas_home = [
    ("comercial", "Derecho Comercial y Societario", "Contratos, sociedades, propiedad intelectual y litigios comerciales. Protegemos sus negocios desde su estructuración hasta su defensa."),
    ("estatal", "Contratación Estatal", "Acompañamos a contratistas del Estado en licitaciones, ejecución, reclamaciones por desequilibrio económico y liquidación de contratos."),
    ("tributario", "Derecho Tributario", "Planeación tributaria, defensa ante la DIAN y Secretarías de Hacienda, acuerdos de pago y cobro coactivo."),
    ("laboral", "Derecho Laboral", "Contratos, despidos, negociación sindical, seguridad social y litigio laboral para empresas."),
    ("publico", "Derecho Público y Administrativo", "Defensa en procesos disciplinarios y sancionatorios, demandas contra el Estado y acciones constitucionales."),
    ("empresa", "Crear su Empresa", "Constituimos su sociedad, la registramos ante la DIAN y la SIC, y preparamos sus contratos y políticas básicas."),
]
area_cards = "".join(
    f'<a class="card reveal" href="{SERVICES[k][0]}">{icon(k)}<h3>{h}</h3><p>{t}</p><span class="more">Ver servicio →</span></a>'
    for k, h, t in areas_home)

SECTORS = [
    ("infra", "Infraestructura", "Contratos de obra, suministro e interventoría; controversias con entidades públicas y contratistas."),
    ("licores", "Licores", "Acompañamiento contractual y regulatorio en producción, distribución y comercialización."),
    ("tecnologia", "Tecnología", "Contratos de desarrollo, licenciamiento y servicios tecnológicos; protección de intangibles."),
    ("manufactura", "Manufactura", "Suministro, distribución y colaboración empresarial; riesgos en la cadena productiva."),
]
METHOD_SHORT = [
    ("Diagnóstico", "Evaluamos la situación legal de su empresa."),
    ("Inmersión en su negocio", "Entendemos su modelo, su mercado y su contexto."),
    ("Estrategia a la medida", "Diseñamos un plan y los instrumentos jurídicos adecuados."),
    ("Implementación", "Ejecutamos cada acción con tiempos y responsables definidos."),
    ("Seguimiento y optimización", "Evaluamos resultados y ajustamos la estrategia."),
]

home_body = f'''{hero("Consultores Jurídicos · Bogotá y Estados Unidos",
    "Abogados para empresas: comercial, tributario, laboral y público",
    '<p class="tagline">Anticipar el riesgo cuesta menos que resolver el conflicto.</p><p class="lead">Acompañamos a empresas y empresarios desde la estructuración de su negocio hasta su defensa judicial, en Colombia y Estados Unidos.</p>',
    btn("Agende su primera consulta sin costo", "/inicio/contacto/#formulario") + btn("Escríbanos por WhatsApp", wa_link("Hola, quiero información sobre los servicios de G&M Consultores Jurídicos."), "secondary", True),
    image="inicio")}
{trust_bar()}

    <section class="section section-alt" id="servicios">
      <div class="container">
        {section_head("Servicios", "Áreas de práctica", "Asesoría preventiva, acompañamiento y defensa en los asuntos legales que más impactan a su empresa.")}
        <div class="grid grid-3">{area_cards}</div>
        <p class="note center">¿Tiene una deuda, un embargo o un proceso con la DIAN? <a href="/abogado-tributario-dian/">Vea cómo le ayudamos</a>.</p>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Sectores", "Experiencia en sectores clave")}
        {cards(SECTORS and [(h, t, k) for k, h, t in SECTORS], 4)}
        <p class="center" style="margin-top:2rem"><a href="/sectores/" class="btn btn-secondary">Ver experiencia por sector</a></p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Cómo trabajamos", "Nuestro método")}
        {steps(METHOD_SHORT)}
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Por qué elegirnos", "Por qué G&amp;M")}
        {cards([
            ("Enfoque preventivo", "Anticipamos los riesgos legales y fiscales de su negocio antes de que se conviertan en conflictos.", "shield"),
            ("Especialistas y magísteres", "Abogados con especializaciones y maestrías en derecho público, tributario, laboral, penal y comercial.", "scale"),
            ("Experiencia litigando contra el Estado", "Litigios con el sector público, contratación estatal y defensa frente a entidades y autoridades.", "estatal"),
            ("Presencia en Colombia y EE. UU.", "Sede en Bogotá, cobertura en todo el país y presencia en Hollywood, Florida.", "globe"),
        ], 4)}
      </div>
    </section>

{team_section(TEAM_ORDER, "Nuestro equipo", alt=True, intro="Abogados magísteres y especialistas. Cada caso cuenta con un abogado responsable y el respaldo de todo el equipo.")}
{reviews_section()}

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
    ("empresa", "Crear su Empresa", "Constituimos su sociedad, la registramos ante la DIAN y la SIC, y preparamos sus contratos y políticas básicas."),
]
hub_cards = "".join(
    f'<a class="card reveal" href="{SERVICES[k][0]}">{icon("shield" if k == "dian" else k)}<h3>{h}</h3><p>{t}</p><span class="more">Ver servicio →</span></a>'
    for k, h, t in hub_items)
hub_body = f'''{hero("Servicios", "Servicios legales en Bogotá para empresas y empresarios",
    '<p class="lead">Somos una firma de abogados con sede en Bogotá que asesora, acompaña y defiende a empresas y empresarios en Colombia y Estados Unidos. Conozca nuestras áreas de práctica y agende una primera consulta sin costo.</p>',
    btn("Agende su primera consulta sin costo", CONTACT + "#formulario") + btn("Escríbanos por WhatsApp", wa_link("Hola, quiero información sobre los servicios de G&M Consultores Jurídicos."), "secondary", True), trail)}

    <section class="section">
      <div class="container">
        {section_head("Áreas de práctica", "Nuestros servicios legales", "Asesoría preventiva, acompañamiento y defensa en los asuntos legales que más impactan a su empresa.")}
        <div class="grid grid-4">{hub_cards}</div>
      </div>
    </section>

    <section class="section section-alt" style="padding:2.5rem 0">
      <div class="container">
        {reviews_strip()}
      </div>
    </section>

{cta_band("¿No sabe qué servicio necesita?", "Cuéntenos su caso y le orientamos en una primera consulta sin costo.", wa_msg="Hola, quiero información sobre los servicios de G&M Consultores Jurídicos.")}
'''
pages.append(page(HUB, "Servicios Legales en Bogotá | Abogados G&amp;M Consultores",
    "Servicios legales para empresas en Bogotá: derecho comercial, tributario, laboral, público y contratación estatal. Primera consulta sin costo.",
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
com_body = f'''{hero("Derecho Comercial y Societario", "Abogado comercial: especialistas en derecho comercial en Colombia",
    '<p class="lead">Agende <strong>gratis</strong> una primera asesoría para entender su necesidad y las acciones a seguir, nos contrate o no.</p>',
    btn("Solicitar información", "#formulario"), trail,
    aside=free_consult_card(["Contratos y sociedades", "Marcas y propiedad intelectual", "Litigios comerciales y arbitraje", "Bogotá y todo el país"]), image="comercial")}
{trust_bar(reviews=True)}
{case_block("Caso de éxito: expansión nacional de una empresa familiar de café",
    [("6", "trámites contractuales"), ("6 meses", "para su formalización legal completa")],
    "Una empresa familiar colombiana de café artesanal contrató a G&amp;M para su expansión nacional. Realizamos el análisis normativo regional, registramos su marca a nivel nacional, redactamos los contratos con nuevos distribuidores y minoristas, y ajustamos su estructura societaria para crecer con seguridad jurídica.")}

    <section class="section">
      <div class="container">
        {section_head("Prevención", "¿Por qué necesita un abogado en derecho comercial?")}
        {cards([
            ("Evite sanciones y litigios", "Verificamos que su empresa cumpla las normas comerciales aplicables en Colombia y así prevenimos sanciones y litigios costosos.", "shield"),
            ("Tome decisiones informadas", "Le damos asesoría estratégica antes de firmar, invertir o reorganizarse, para que decida con claridad sobre los riesgos.", "target"),
            ("Haga negocios seguros", "Protegemos los intereses de su empresa en cada transacción, contrato y negociación, cuidando sus derechos y sus activos.", "doc"),
            ("Gestione sus conflictos", "Si surge una disputa, la manejamos con estrategia, por negociación, conciliación, arbitraje o vía judicial, para minimizar su impacto.", "scale"),
        ], 4)}
      </div>
    </section>

{cta_band("¿Necesita un abogado comercial en Bogotá? Hablemos.", "Le explicamos sus opciones en una primera asesoría sin costo.", ("Contáctenos", "#formulario"), "Hola, quiero información sobre Derecho Comercial.")}

    <section class="section">
      <div class="container">
        {section_head("Servicios", "¿En qué asuntos de derecho comercial podemos apoyarle?")}
        {cards([
            ("Constitución y registro de empresas", "Le ayudamos a elegir el tipo de sociedad adecuado (SAS, Ltda., S.A.) y cumplimos todos los requisitos para su registro."),
            ("Contratos comerciales", "Redactamos, revisamos y negociamos contratos de compraventa, suministro, distribución, agencia, arrendamiento, licenciamiento y colaboración empresarial."),
            ("Propiedad intelectual", "Registramos y protegemos sus marcas, derechos de autor y demás activos intangibles ante la SIC."),
            ("Litigios comerciales", "Lo representamos en conflictos con clientes, proveedores, socios u otras empresas: incumplimientos contractuales, conflictos societarios, arbitraje y procesos judiciales."),
            ("Cumplimiento normativo", "Diseñamos políticas internas y programas de cumplimiento en consumidor, competencia y protección de datos."),
            ("Reorganización societaria", "Acompañamos fusiones, escisiones, adquisiciones, disolución y liquidación de sociedades."),
        ], 3, "comercial")}
        <p class="note center">¿Contrata con el Estado? Conozca nuestro servicio de <a href="/abogado-contratacion-estatal/">Contratación Estatal</a>.</p>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Datos", "G&amp;M en cifras: derecho comercial colombiano")}
        {cards([
            ("+25 años", "de experiencia de nuestro equipo.", "clock"),
            ("Especialistas y magísteres", "en derecho comercial y societario.", "scale"),
            ("Bogotá y todo el país", "Oficina en Bogotá y cobertura en todo el país.", "globe"),
        ], 3)}
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Proceso", "Cómo trabajamos")}
        {steps([("Diagnóstico", "Revisamos su situación y sus documentos."), ("Estrategia", "Le proponemos el camino y los instrumentos adecuados."), ("Ejecución", "Redactamos, negociamos, tramitamos o litigamos."), ("Seguimiento", "Le mantenemos informado y ajustamos cuando es necesario.")])}
      </div>
    </section>

{why_block("derecho comercial", alt=True)}
{team_section(["garcia", "leidy", "gloria"], "Sus abogados comerciales")}
{faq_section("Preguntas frecuentes sobre derecho comercial", faq_com, alt=True)}
    <section class="section">
      <div class="container center">
        <h2 class="reveal">Servicios relacionados</h2>
        {related(["estatal", "tributario", "empresa", "laboral"])}
      </div>
    </section>
{form("Derecho Comercial y Societario", "Contacte a un abogado comercial en Bogotá o en todo el país", "Llene el formulario y le contactaremos a la brevedad.", "Solicitar información ahora", preselect="Derecho Comercial y Societario")}
'''
pages.append(page("/abogado-derecho-comercial/", "Abogado Comercial en Colombia | Derecho Comercial | G&amp;M",
    "Abogados especialistas en derecho comercial y societario en Bogotá y toda Colombia. Contratos, sociedades, marcas y litigios. Primera asesoría gratis.",
    "/abogado-derecho-comercial/", com_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_com)],
    "Hola, quiero información sobre Derecho Comercial."))

# ================================================================ 4.5 CONTRATACIÓN ESTATAL
trail = svc_trail("estatal")
est_body = f'''{hero("Contratación Estatal", "Abogados expertos en contratación estatal",
    '<p class="lead">Acompañamos a contratistas y empresas en cada etapa de su relación con el Estado: desde la licitación hasta la liquidación del contrato y la defensa de sus derechos.</p>',
    btn("Agende su consulta sin costo", "#formulario"), trail,
    aside=free_consult_card(["Licitaciones y procesos de selección", "Desequilibrio económico", "Multas, sanciones y liquidación", "Controversias contractuales"]), image="estatal")}
{trust_bar(reviews=True)}

    <section class="section">
      <div class="container">
        {section_head("Sectores", "Experiencia en sectores estratégicos", "Contratos de obra, suministro e interventoría, y acompañamiento a empresas que contratan con entidades públicas.")}
        {cards([(h, t, k) for k, h, t in SECTORS], 4)}
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Servicios", "¿En qué podemos apoyarle en contratación pública?")}
        {cards([
            ("Procesos de selección y licitaciones", "Estructuramos y revisamos su participación en licitaciones, concursos y procesos de selección, y presentamos observaciones a los pliegos."),
            ("Ejecución y gestión del contrato", "Le asesoramos durante la ejecución: modificaciones, adiciones, prórrogas y relación con la interventoría."),
            ("Desequilibrio económico", "Reclamamos el restablecimiento del equilibrio económico del contrato cuando circunstancias imprevistas afectan su ejecución."),
            ("Multas, sanciones e incumplimientos", "Lo defendemos frente a multas, cláusulas penales y declaratorias de incumplimiento o caducidad."),
            ("Liquidación de contratos", "Acompañamos la liquidación bilateral, unilateral o judicial, protegiendo los saldos a su favor."),
            ("Controversias contractuales", "Lo representamos en demandas contractuales ante la jurisdicción contencioso administrativa y en tribunales de arbitramento."),
        ], 3, "estatal")}
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Respaldo", "Respaldo y experiencia")}
        {cards([
            ("Magísteres en Derecho del Estado", "Experiencia en litigios con el sector público y en contratación pública y comercial.", "scale"),
            ("+80 proyectos", "públicos y privados acompañados por nuestro equipo.", "infra"),
            ("Defensa de contratistas", "ante entidades del Estado, en sede administrativa, judicial y arbitral.", "shield"),
        ], 3)}
      </div>
    </section>

{why_block("contratación estatal", alt=True)}
{team_section(["garcia", "leidy"], "Sus abogados en contratación estatal")}
    <section class="section section-alt">
      <div class="container center">
        <h2 class="reveal">Servicios relacionados</h2>
        {related(["publico", "comercial", "tributario"])}
      </div>
    </section>
{form("Contratación Estatal", "Hable con un abogado en contratación estatal", "Cuéntenos en qué etapa está su contrato o proceso y le contactaremos a la brevedad.", "Solicitar consulta", alt=False, preselect="Contratación Estatal")}
'''
pages.append(page("/abogado-contratacion-estatal/", "Abogado Contratación Estatal | Licitaciones y Reclamos",
    "Abogados en contratación estatal: licitaciones, ejecución, desequilibrio económico, liquidación y defensa ante multas. Primera consulta gratis.",
    "/abogado-contratacion-estatal/", est_body,
    [legal_service_schema(), breadcrumb_schema(trail)],
    "Hola, quiero información sobre Contratación Estatal."))

# ================================================================ 4.6 TRIBUTARIO
trail = svc_trail("tributario")
faq_trib = [
    ("¿El abogado tributario reemplaza al contador?", "No, se complementan. El contador lleva la contabilidad y presenta las declaraciones; el abogado tributario planea, interpreta la norma y le defiende ante las autoridades."),
]
trib_body = f'''{hero("Derecho Tributario", "Abogados especialistas en derecho tributario",
    '<p class="lead">Optimizamos la carga fiscal de su empresa y la defendemos ante la DIAN y las Secretarías de Hacienda. Abogados con especializaciones y maestrías en tributación.</p>',
    btn("Agende su consulta", "#formulario"), trail,
    aside=free_consult_card(["Planeación y cumplimiento", "Defensa ante la DIAN y Hacienda", "Acuerdos de pago y cobro coactivo", "Defensa penal tributaria"]), image="tributario")}
    <section class="section section-alt" style="padding:2rem 0">
      <div class="container">
        <div class="accent-banner reveal">
          <p><strong>¿Tiene una deuda o un cobro de la DIAN?</strong> Le ayudamos con acuerdos de pago, embargos y cobro coactivo.</p>
          <a href="/abogado-tributario-dian/" class="btn btn-primary btn-sm">Vea cómo le ayudamos</a>
        </div>
      </div>
    </section>
{trust_bar(reviews=True)}

    <section class="section">
      <div class="container">
        {section_head("Servicios", "¿En qué podemos apoyarle en materia tributaria?")}
        <div class="grid grid-3">
          <article class="card reveal">{icon("target")}<h3>Planeación y cumplimiento</h3><ul><li>Consultoría tributaria preventiva y estratégica</li><li>Optimización de obligaciones fiscales</li><li>Revisión de declaraciones y liquidaciones</li><li>Escenarios para decisiones con impacto fiscal</li></ul></article>
          <article class="card reveal">{icon("shield")}<h3>Defensa ante las autoridades</h3><ul><li>Respuesta a requerimientos y emplazamientos de la DIAN y Secretarías de Hacienda</li><li>Fiscalización y procesos sancionatorios</li><li>Recursos y litigio contencioso administrativo</li></ul></article>
          <article class="card reveal">{icon("money")}<h3>Normalización de obligaciones</h3><ul><li>Saneamiento de deudas y acuerdos de pago</li><li>Gestión frente a embargos y cobro coactivo</li><li>Prevención de contingencias tributarias</li></ul></article>
        </div>
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Prevención", "¿Por qué necesita un abogado tributario?")}
        {cards([
            ("Pague lo justo", "Planeamos sus obligaciones para que su empresa pague lo que corresponde según la ley, ni más ni menos.", "money"),
            ("Responda a tiempo a la DIAN", "Atendemos requerimientos y emplazamientos dentro de los plazos legales y con la estrategia adecuada.", "clock"),
            ("Evite sanciones e intereses", "Detectamos contingencias antes de que generen sanciones, intereses o procesos de cobro.", "shield"),
            ("Decida con claridad fiscal", "Le mostramos el impacto tributario de cada decisión antes de tomarla.", "target"),
        ], 4)}
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Proceso", "Cómo trabajamos")}
        {steps([("Revisión", "Analizamos su situación tributaria y sus documentos."), ("Estrategia", "Definimos el plan de cumplimiento o de defensa."), ("Gestión ante la autoridad", "Actuamos ante la DIAN o la Secretaría de Hacienda."), ("Seguimiento", "Acompañamos el proceso hasta su cierre.")])}
      </div>
    </section>

{why_block("derecho tributario", alt=True)}
{team_section(["martinez", "jaramillo"], "Sus abogados tributarios")}
{faq_section("Preguntas frecuentes tributarias", faq_trib, alt=True)}
    <section class="section">
      <div class="container center">
        <h2 class="reveal">Servicios relacionados</h2>
        {related(["dian", "comercial", "empresa"])}
      </div>
    </section>
{form("Derecho Tributario", "Hable con un abogado tributario", "Cuéntenos su situación y le contactaremos a la brevedad.", "Solicitar consulta", preselect="Derecho Tributario")}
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
    trail, image="dian")}

    <section class="section">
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

    <section class="section section-alt">
      <div class="container">
        {section_head("Proceso", "¿Cómo funciona nuestra asesoría tributaria?", "En una sola consulta conocerá sus derechos y las opciones legales disponibles.")}
        {steps([("Revisión de su caso", "Revisamos su caso y el estado de sus deudas con la DIAN."), ("Estrategia legal", "Le presentamos alternativas de negociación y defensa."), ("Gestión directa con la DIAN", "Gestionamos el acuerdo de pago y buscamos evitar consecuencias mayores.")])}
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Experiencia", "Experiencia en derecho tributario y defensa empresarial", "Hemos representado a empresarios y profesionales frente a la DIAN en procesos tributarios, acuerdos de pago y defensa penal. Nuestro equipo combina abogados especialistas en derecho tributario y aduanero con abogados penalistas con más de 20 años de experiencia litigando.")}
        <div class="team-grid" style="max-width:620px;margin-inline:auto">
          {member_card("martinez")}
          {member_card("jaramillo")}
        </div>
      </div>
    </section>

{faq_section("Preguntas frecuentes sobre deudas y procesos con la DIAN", faq_dian, alt=True)}

    <section class="cta-band cta-wine on-dark">
      <div class="container">
        <h2>No deje que la DIAN lo presione: tiene opciones legales</h2>
        <p>Un abogado especialista en deudas tributarias puede lograr acuerdos favorables y evitar sanciones graves.</p>
        <div class="actions"><a href="{wa_link(dian_wa)}" class="btn btn-secondary btn-lg" target="_blank" rel="noopener">Solicite asesoría inmediata</a></div>
      </div>
    </section>
{form("Deudas o procesos con la DIAN", "Cuéntenos su situación con la DIAN", "Déjenos sus datos y le contactaremos a la brevedad. También puede escribirnos directamente por WhatsApp.", "Enviar por WhatsApp", alt=False, short=True)}
    <section class="section section-alt" style="padding:2.5rem 0">
      <div class="container center">
        <p style="margin:0">¿Busca planeación o asesoría tributaria preventiva? <a href="/inicio/derecho-tributario/"><strong>Conozca nuestro servicio de Derecho Tributario</strong></a>.</p>
      </div>
    </section>
'''
pages.append(page("/abogado-tributario-dian/", "Abogado Tributario en Colombia | Acuerdos con la DIAN",
    "Defienda su empresa frente a la DIAN. Abogado tributario en Colombia para acuerdos de pago, cobro coactivo y defensa legal en impuestos atrasados.",
    "/abogado-tributario-dian/", dian_body,
    [legal_service_schema(), breadcrumb_schema(trail), faq_schema(faq_dian)], dian_wa))

# ================================================================ 4.8 LABORAL
trail = svc_trail("laboral")
lab_body = f'''{hero("Derecho Laboral", "Abogados laborales: expertos laboralistas en Colombia",
    '<p class="lead">Agende <strong>gratis</strong> una primera asesoría para entender su caso y las acciones a seguir, nos contrate o no.</p>',
    btn("Solicitar información", "#formulario"), trail,
    aside=free_consult_card(["Contratos y despidos", "Negociación sindical", "Seguridad social y UGPP", "Litigio laboral"]), image="laboral")}
{trust_bar(reviews=True)}
{case_block("Caso de éxito: reestructuración laboral en la industria textil",
    [("16", "negociaciones laborales y contractuales"), ("7", "proyectos de cumplimiento legal implementados")],
    "Asesoramos a una empresa textil colombiana en su reestructuración laboral: negociación con sindicatos, cumplimiento normativo y gestión de retiros. Con auditorías de contratos y programas de reubicación, la empresa redujo costos laborales, preservó empleos y mantuvo relaciones laborales estables, mejorando su competitividad.")}

    <section class="section">
      <div class="container">
        {section_head("Prevención", "¿Por qué necesita un abogado en derecho laboral?")}
        {cards([
            ("Evite sanciones y demandas laborales", "Verificamos que su empresa cumpla la legislación laboral colombiana y prevenimos sanciones del Ministerio del Trabajo y demandas costosas.", "shield"),
            ("Contratos laborales seguros", "Redactamos y revisamos contratos e instrumentos laborales que protegen los intereses de la empresa y respetan los derechos de los trabajadores.", "doc"),
            ("Gestione sus conflictos laborales", "Manejamos con estrategia los conflictos con trabajadores o sindicatos, buscando la solución más favorable y menos costosa.", "people"),
            ("Asesoría en todos los temas laborales", "Liquidación laboral, indemnización por despido, tipos de contratos, jornada laboral y horas extra, desconexión laboral y accidentes de trabajo.", "scale"),
        ], 4)}
      </div>
    </section>

{cta_band("Abogado laboral: consulta gratis", "Cuéntenos su caso y le explicamos sus opciones.", ("Agendar", "#formulario"), "Hola, quiero información sobre Derecho Laboral.")}

    <section class="section section-alt">
      <div class="container">
        {section_head("Servicios", "¿En qué asuntos de derecho laboral podemos apoyarle?")}
        {cards([
            ("Derecho laboral individual", "Contratos de trabajo, reglamento interno, procesos disciplinarios, terminación de contratos y defensa en reclamaciones individuales."),
            ("Derecho laboral colectivo", "Negociación colectiva, convenciones y pactos colectivos, y manejo de conflictos con sindicatos."),
            ("Litigio laboral", "Representación en procesos laborales ordinarios y especiales ante los jueces del trabajo."),
            ("Inspección y cumplimiento", "Acompañamiento en visitas e investigaciones del Ministerio del Trabajo y auditorías de cumplimiento laboral."),
            ("Seguridad social", "Pensiones, salud, riesgos laborales (ARL), fiscalizaciones de la UGPP y aportes al sistema."),
        ], 3, "laboral")}
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Datos", "Datos de G&amp;M en derecho laboral colombiano")}
        {cards([
            ("Especialistas", "en derecho laboral individual y colectivo.", "scale"),
            ("Empresas de todos los tamaños", "Acompañamos a pymes y grandes empresas en sus relaciones laborales.", "comercial"),
            ("Bogotá y todo el país", "Oficina en Bogotá y atención remota en Medellín, Cali y todo el país.", "globe"),
        ], 3)}
      </div>
    </section>

{why_block("derecho laboral", alt=True)}
{team_section(["rodriguez", "moncayo", "leidy"], "Sus abogados laborales")}
    <section class="section section-alt">
      <div class="container center">
        <h2 class="reveal">Servicios relacionados</h2>
        {related(["publico", "comercial", "empresa"])}
      </div>
    </section>
{form("Derecho Laboral", "Contacte a un abogado laboral gratis", "Llene el formulario y le contactaremos a la brevedad.", "Asesoría laboral gratis ahora", alt=False, preselect="Derecho Laboral")}
'''
pages.append(page("/abogado-laboral/", "Abogados Laborales en Colombia | Consulta Gratis | G&amp;M",
    "Abogados laboralistas para empresas y trabajadores: contratos, despidos, liquidaciones, sindicatos y seguridad social. Asesoría laboral gratis.",
    "/abogado-laboral/", lab_body,
    [legal_service_schema(), breadcrumb_schema(trail)],
    "Hola, quiero información sobre Derecho Laboral."))

# ================================================================ 4.9 PÚBLICO
trail = svc_trail("publico")
pub_body = f'''{hero("Derecho Público y Administrativo", "Abogado en derecho público y derecho administrativo",
    '<p class="lead">Expertos en derecho público y administrativo que le acompañan en cada etapa: asesoría, representación y defensa frente a las entidades del Estado.</p>',
    btn("Obtener primera consulta gratis", "#formulario"), trail,
    aside=free_consult_card(["Defensa disciplinaria", "Demandas contra el Estado", "Acciones constitucionales", "Contratación pública"]), image="publico")}
{trust_bar(reviews=True)}

    <section class="section">
      <div class="container">
        {section_head("Servicios", "Nuestros servicios")}
        {cards([
            ("Asesoría legal integral", "Orientación en todos los aspectos del derecho público y administrativo.", "scale"),
            ("Representación en actuaciones administrativas", "Defensa en procesos disciplinarios, sancionatorios y contencioso administrativos.", "shield"),
            ("Elaboración de documentos legales", "Demandas, contestaciones, recursos, derechos de petición y demás escritos.", "doc"),
            ("Negociación y conciliación", "Resolución de conflictos con entidades mediante conciliación extrajudicial y negociación.", "chat"),
            ("Asesoría en políticas públicas", "Consultoría para la formulación e implementación de políticas públicas.", "target"),
        ], 3)}
      </div>
    </section>

    <section class="section section-alt">
      <div class="container">
        {section_head("Casos", "¿En qué conflictos de derecho público y administrativo podemos apoyarle?")}
        <div class="grid grid-3">
          <article class="card reveal">{icon("people")}<h3>Defensa de servidores públicos</h3><p>Defensa en procesos disciplinarios ante la Procuraduría y las oficinas de control interno, y en casos de retiro injustificado.</p></article>
          <a class="card reveal" href="/abogado-contratacion-estatal/">{icon("estatal")}<h3>Contratación pública</h3><p>Licitaciones, incumplimientos y controversias contractuales.</p><span class="more">Ver Contratación Estatal →</span></a>
          <article class="card reveal">{icon("publico")}<h3>Controversias con entidades del Estado</h3><p>Reclamaciones administrativas, nulidad y restablecimiento del derecho.</p></article>
          <article class="card reveal">{icon("shield")}<h3>Responsabilidad del Estado</h3><p>Reparación directa por daños causados por entidades públicas.</p></article>
          <article class="card reveal">{icon("doc")}<h3>Acciones constitucionales</h3><p>Acciones de tutela, populares, de grupo y de inconstitucionalidad.</p></article>
        </div>
      </div>
    </section>

    <section class="section">
      <div class="container">
        {section_head("Datos", "Algunos datos de G&amp;M en derecho público y administrativo")}
        {cards([
            ("Magísteres", "en Derecho del Estado y en Derechos Humanos.", "scale"),
            ("+15 años", "de experiencia en litigios y acciones colectivas.", "clock"),
            ("+80 proyectos", "públicos y privados.", "infra"),
            ("Bogotá y todo el país", "Oficina en Bogotá y cobertura remota en todo el país.", "globe"),
        ], 4)}
      </div>
    </section>

{why_block("derecho público y administrativo", alt=True)}
{team_section(["garcia", "gloria", "rodriguez", "moncayo", "leidy"], "Sus abogados en derecho público")}
    <section class="section section-alt">
      <div class="container center">
        <h2 class="reveal">Servicios relacionados</h2>
        {related(["estatal", "laboral", "comercial"])}
      </div>
    </section>
{form("Derecho Público y Administrativo", "Asesoría con abogado de derecho público y administrativo", "G&amp;M Consultores Jurídicos: defendemos sus derechos frente al Estado con profesionalismo y dedicación.", "Solicitar consulta", alt=False, preselect="Derecho Público y Administrativo")}
'''
pages.append(page("/inicio/abogado-publico/", "Abogado en Derecho Administrativo y Público | G&amp;M Bogotá",
    "Abogados en derecho público y administrativo: defensa disciplinaria, demandas contra el Estado, contratación pública y acciones constitucionales.",
    "/inicio/abogado-publico/", pub_body,
    [legal_service_schema(), breadcrumb_schema(trail)],
    "Hola, quiero información sobre Derecho Público y Administrativo."))

# ================================================================ 4.10 EMPRESA
trail = svc_trail("empresa", "Crear su empresa")
emp_body = f'''{hero("Emprendedores", "Cree su empresa en Colombia con respaldo legal",
    '<p class="lead">¿Tiene un proyecto o una idea? Nos encargamos de todo lo legal para que arranque ya: constitución, registros, contratos y presencia digital.</p>',
    btn("Quiero crear mi empresa", "#formulario") + btn("Escríbanos por WhatsApp", wa_link("Hola, quiero crear mi empresa."), "secondary", True), trail)}

    <section class="section">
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

    <section class="section section-alt">
      <div class="container">
        {section_head("Proceso", "Cómo funciona")}
        {steps([("Conversamos sobre su idea", "Entendemos su proyecto, sus socios y sus planes."), ("Definimos la estructura", "Elegimos el tipo de sociedad y los documentos que necesita."), ("Tramitamos y redactamos", "Registros, contratos y políticas, sin que usted pierda tiempo."), ("Su empresa lista para operar", "Arranca con sus papeles en regla y respaldo legal.")])}
      </div>
    </section>

{why_block("derecho comercial y societario")}
    <section class="section section-alt">
      <div class="container center">
        <h2 class="reveal">Servicios relacionados</h2>
        {related(["comercial", "tributario", "laboral"])}
      </div>
    </section>
{form("Crear mi empresa", "Cuéntenos sobre su proyecto", "Contáctenos sin compromiso: haga de sus ideas una realidad.", "Quiero crear mi empresa", alt=False, preselect="Crear mi empresa")}
'''
pages.append(page("/crear-empresa-colombia/", "Crear Empresa en Colombia | Constituya su SAS | G&amp;M",
    "Constituimos su empresa, la registramos ante la DIAN y la SIC, y preparamos sus contratos y políticas. Todo para que su emprendimiento arranque seguro.",
    "/crear-empresa-colombia/", emp_body,
    [legal_service_schema(), breadcrumb_schema(trail)], "Hola, quiero crear mi empresa."))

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

        <h2>8. Vigencia</h2>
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
'''
page("/404.html", "Página no encontrada | G&amp;M Consultores Jurídicos",
    "La página que busca no existe. Visite el inicio de G&amp;M Consultores Jurídicos.", "", nf_body, [legal_service_schema()],
    "Hola, quiero información sobre G&M Consultores Jurídicos.", noindex=True)

# ================================================================ sitemap
urls = "".join(f"  <url><loc>{DOMAIN}{p}</loc><lastmod>2026-12-12</lastmod></url>\n" for p in pages)
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "</urlset>\n")
print("\n".join(pages))
