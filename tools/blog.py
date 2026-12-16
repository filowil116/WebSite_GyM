# -*- coding: utf-8 -*-
"""Blog articles: read content/blog/<category>/<slug>.md, check them and turn the Markdown into HTML.

Used by tools/build_site.py, which builds the pages (see "GyM_website_blogs.md" §10).
Every article is one Markdown file with YAML front matter. The same files are written by the /admin/
panel (Sveltia CMS), by Claude, or by hand in VS Code.

The build STOPS (exit code 1, clear message) when a published article breaks a rule, so a bad article
never reaches the site. A draft (draft: true) with problems only prints a warning.
"""
import math, os, re, sys, unicodedata, datetime

import markdown, yaml
from markdown.extensions.toc import TocExtension

# key = folder in content/blog/ = URL segment in /blog/<key>/
# name, H1, meta title, meta description, intro (HTML), service keys (pillar first), CTA question, related categories
CATEGORIES = {
    "comercial": dict(
        name="Comercial",
        h1="Derecho comercial en Colombia: guías y artículos",
        title="Artículos de Derecho Comercial en Colombia | Blog G&amp;M",
        desc="Contratos, sociedades, marcas y negocios internacionales: guías prácticas de derecho comercial colombiano para empresas, de los abogados de G&amp;M.",
        intro="Guías sobre contratos comerciales, tipos de sociedad, marcas y negocios internacionales, escritas para empresarios que quieren decidir con información clara. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/abogado-derecho-comercial/\">abogado comercial</a>.",
        services=["comercial"], cta="¿Necesita un abogado comercial?", area="comercial",
        related=["emprendimiento", "tributario"]),
    "contratacion-estatal": dict(
        name="Contratación Estatal",
        h1="Contratación estatal: guías y artículos",
        title="Contratación Estatal en Colombia: Artículos | Blog G&amp;M",
        desc="Licitaciones, ejecución, desequilibrio económico y liquidación de contratos estatales: guías prácticas para contratistas del Estado en Colombia.",
        intro="Guías para contratistas del Estado: cómo funcionan los procesos de selección, qué hacer durante la ejecución y cómo reclamar o liquidar un contrato. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/abogado-contratacion-estatal/\">abogado en contratación estatal</a>.",
        services=["estatal"], cta="¿Necesita un abogado en contratación estatal?", area="en contratación estatal",
        related=["publico", "comercial"]),
    "tributario": dict(
        name="Tributario",
        h1="Derecho tributario y DIAN: guías y artículos",
        title="Artículos de Derecho Tributario y DIAN | Blog G&amp;M",
        desc="Calendario tributario, requerimientos, cobro coactivo y procesos con la DIAN: guías prácticas de derecho tributario para empresas en Colombia.",
        intro="Guías sobre obligaciones tributarias, requerimientos y procesos de la DIAN, cobro coactivo y planeación tributaria para empresas. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/inicio/derecho-tributario/\">abogado tributario</a> o nuestra <a href=\"/abogado-tributario-dian/\">defensa ante la DIAN</a>.",
        services=["tributario", "dian"], cta="¿Necesita un abogado tributario?", area="tributario",
        related=["comercial", "emprendimiento"]),
    "laboral": dict(
        name="Laboral",
        h1="Derecho laboral en Colombia: guías y artículos",
        title="Artículos de Derecho Laboral en Colombia | Blog G&amp;M",
        desc="Liquidación, contratos, despidos, jornada y seguridad social: guías prácticas de derecho laboral colombiano para empresas, de los abogados de G&amp;M.",
        intro="Guías sobre contratos de trabajo, liquidaciones, despidos, jornada laboral y seguridad social, para empresas que quieren cumplir la ley y evitar demandas. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/abogado-laboral/\">abogado laboral</a>.",
        services=["laboral"], cta="¿Necesita un abogado laboral?", area="laboral",
        related=["publico"]),
    "publico": dict(
        name="Público",
        h1="Derecho público y administrativo: guías y artículos",
        title="Derecho Público y Administrativo: Artículos | Blog G&amp;M",
        desc="Procesos disciplinarios, demandas contra el Estado y acciones constitucionales: guías prácticas de derecho público y administrativo en Colombia.",
        intro="Guías sobre procesos disciplinarios y sancionatorios, demandas contra el Estado y acciones constitucionales, explicadas en lenguaje claro. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/inicio/abogado-publico/\">abogado en derecho público y administrativo</a>.",
        services=["publico"], cta="¿Necesita un abogado en derecho público?", area="en derecho público",
        related=["contratacion-estatal", "laboral"]),
    "emprendimiento": dict(
        name="Emprendimiento",
        h1="Crear y formalizar su empresa: guías y artículos",
        title="Guías para Crear Empresa en Colombia | Blog G&amp;M",
        desc="Cómo crear una SAS, registrar su empresa y su marca, y formalizar su negocio en Colombia: guías prácticas para emprendedores, de los abogados de G&amp;M.",
        intro="Guías para emprendedores: qué tipo de sociedad elegir, cómo constituir su empresa, qué registros necesita y cómo proteger su marca. Si quiere que le acompañemos, conozca nuestro servicio para <a href=\"/crear-empresa-colombia/\">crear empresa en Colombia</a>.",
        services=["empresa"], cta="¿Quiere crear su empresa con respaldo legal?", area="para crear su empresa",
        related=["comercial", "tributario"]),
    "penal": dict(
        name="Penal",
        h1="Derecho penal en Colombia: guías y artículos",
        title="Artículos de Derecho Penal en Colombia | Blog G&amp;M",
        desc="Citaciones de la Fiscalía, etapas del proceso penal, preacuerdos y delitos económicos: guías prácticas de derecho penal colombiano, de los abogados de G&amp;M.",
        intro="Guías sobre el proceso penal colombiano: qué hacer ante una citación de la Fiscalía, cómo avanza un proceso y qué derechos tiene, escritas en lenguaje claro. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/abogado-penal/\">abogado penalista</a>.",
        services=["penal"], cta="¿Necesita un abogado penalista?", area="penal",
        related=["extincion-de-dominio"]),
    "extincion-de-dominio": dict(
        name="Extinción de Dominio",
        h1="Extinción de dominio en Colombia: guías y artículos",
        title="Extinción de Dominio en Colombia: Artículos | Blog G&amp;M",
        desc="Qué es la extinción de dominio, cómo avanza el proceso, medidas cautelares y terceros de buena fe: guías prácticas para propietarios y empresas en Colombia.",
        intro="Guías para propietarios y empresas: qué es la extinción de dominio, cómo avanza el proceso, qué hacer ante un embargo o un secuestro y cómo proteger un bien que compró de buena fe. Si necesita apoyo con un caso concreto, conozca nuestro servicio de <a href=\"/abogado-extincion-de-dominio/\">abogado en extinción de dominio</a>.",
        services=["extincion"], cta="¿Necesita un abogado en extinción de dominio?", area="en extinción de dominio",
        related=["penal"]),
}

# §3: commercial searches that belong to the service pages. No article may target them.
RESERVED_KEYWORDS = [
    "abogado laboral", "abogados laborales", "abogado laboralista", "abogado comercial", "abogado derecho comercial",
    "abogado tributario", "abogados tributarios", "abogado tributario dian", "acuerdo de pago dian",
    "abogado cobro coactivo dian", "abogado contratacion estatal", "abogados contratacion estatal",
    "abogado derecho administrativo", "abogado derecho publico", "crear empresa en colombia", "crear empresa colombia",
    "abogado penal", "abogado penalista", "abogados penalistas", "abogado extincion de dominio", "abogados extincion de dominio",
]

REQUIRED = ["title", "meta_title", "description", "keyword", "author", "service", "published", "updated",
            "image", "image_alt", "summary", "excerpt"]
SLUG_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
WORDS_PER_MIN = 200


def plain(s):
    """Lowercase, no accents, single spaces: to compare keywords."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]", " ", s)).strip()


def slugify(s, sep="-"):
    return re.sub(r"-+", "-", plain(s).replace(" ", "-")).strip("-")


def as_date(v):
    if isinstance(v, datetime.datetime):
        return v.date()
    if isinstance(v, datetime.date):
        return v
    return datetime.date.fromisoformat(str(v).strip()[:10])


def split_front_matter(text):
    text = text.lstrip("﻿")
    m = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)(.*)$", text, re.S)
    if not m:
        raise ValueError("falta el bloque de datos (front matter) entre dos líneas '---' al inicio del archivo")
    data = yaml.safe_load(m.group(1)) or {}
    if not isinstance(data, dict):
        raise ValueError("el bloque de datos (front matter) no es válido")
    return data, m.group(2)


def render_markdown(body):
    """Markdown -> HTML. H2 get an id (for the contents list). Returns (html, [(id, text) of each H2])."""
    md = markdown.Markdown(extensions=["tables", "sane_lists", "attr_list", "footnotes",
                                       TocExtension(slugify=lambda v, sep: slugify(v), toc_depth="2-2")])
    out = md.convert(body)
    toc = [(t["id"], t["name"]) for t in md.toc_tokens if t.get("level") == 2]
    # images in the text: lazy, responsive
    out = out.replace("<img ", '<img loading="lazy" decoding="async" ')
    # tables: let wide tables scroll on phones
    out = out.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return out, toc


def word_count(s):
    return len(re.findall(r"\w+", re.sub(r"<[^>]+>|[#*_>|`\[\]()-]", " ", s)))


def load_articles(root, team, services, include_drafts=False):
    """Read every article. Returns (published list, errors, warnings). Articles are sorted newest first."""
    base = os.path.join(root, "content", "blog")
    arts, errors, warnings = [], [], []
    if not os.path.isdir(base):
        return arts, errors, warnings
    for cat in sorted(os.listdir(base)):
        folder = os.path.join(base, cat)
        if not os.path.isdir(folder):
            continue
        if cat not in CATEGORIES:
            errors.append(f"content/blog/{cat}/: esta categoría no existe. Use una de: {', '.join(CATEGORIES)}")
            continue
        for fn in sorted(os.listdir(folder)):
            if not fn.endswith(".md"):
                continue
            rel = f"content/blog/{cat}/{fn}"
            probs = []
            try:
                with open(os.path.join(folder, fn), encoding="utf-8") as f:
                    data, body = split_front_matter(f.read())
            except Exception as e:  # noqa: BLE001 - report any reading problem as a build error
                errors.append(f"{rel}: no se pudo leer ({e})")
                continue
            a = dict(data)
            a["file"], a["category"], a["slug"] = rel, cat, fn[:-3]
            a["draft"] = bool(a.get("draft", False))
            a["reviewed"] = bool(a.get("reviewed", False))
            a["featured"] = bool(a.get("featured", False))
            a["tags"] = [str(t).strip().lower() for t in (a.get("tags") or [])]
            if data.get("category") and str(data["category"]) != cat:
                probs.append(f"'category: {data['category']}' no coincide con la carpeta '{cat}'. "
                             "Un artículo publicado no cambia de categoría (si debe hacerlo, pida un redireccionamiento 301)")
            # --- required fields and lengths (§10.2, §13.2)
            for k in REQUIRED:
                if a.get(k) in (None, "", []):
                    probs.append(f"falta el campo obligatorio '{k}'")
            if not SLUG_RE.match(a["slug"]) or a["slug"] == "pagina":
                probs.append(f"la dirección (URL) '{a['slug']}' no es válida: use solo minúsculas sin tildes, números y guiones")
            for k, lo, hi, label in [("title", 1, 70, "El título (H1)"), ("meta_title", 1, 60, "El título para Google"),
                                     ("description", 1, 155, "La descripción para Google")]:
                v = str(a.get(k) or "")
                if v and len(v) > hi:
                    probs.append(f"{label} tiene {len(v)} caracteres (máximo {hi})")
            if a.get("author") and a["author"] not in team:
                probs.append(f"el autor '{a['author']}' no existe. Use una de estas claves: {', '.join(team)}")
            if a.get("service") and a["service"] not in services:
                probs.append(f"el servicio '{a['service']}' no existe. Use uno de: {', '.join(services)}")
            for k in ("published", "updated"):
                if a.get(k) not in (None, ""):
                    try:
                        a[k] = as_date(a[k])
                    except ValueError:
                        probs.append(f"la fecha '{k}' no es válida (formato AAAA-MM-DD)")
                        a[k] = None
            if isinstance(a.get("published"), datetime.date) and isinstance(a.get("updated"), datetime.date) \
                    and a["updated"] < a["published"]:
                probs.append("la fecha de actualización es anterior a la de publicación")
            if a.get("keyword") and plain(a["keyword"]) in {plain(k) for k in RESERVED_KEYWORDS}:
                probs.append(f"la palabra clave '{a['keyword']}' pertenece a una página de servicio (regla §3). "
                             "Elija una búsqueda informativa: qué es, cómo, cuánto, requisitos, plazos…")
            # image (img/blog/<file>)
            img = str(a.get("image") or "").strip()
            img = img.split("/img/blog/")[-1].lstrip("/")
            a["image"] = img
            if img:
                p = os.path.join(root, "img", "blog", img)
                if not os.path.isfile(p):
                    probs.append(f"no existe la imagen img/blog/{img}")
                elif os.path.getsize(p) > 150 * 1024:
                    warnings.append(f"{rel}: la imagen img/blog/{img} pesa {os.path.getsize(p) // 1024} KB (recomendado: menos de 150 KB)")
            # body
            if re.search(r"^#\s", body, re.M):
                probs.append("el contenido tiene un título de nivel 1 (#). El H1 es el título del artículo: empiece en H2 (##)")
            if word_count(body) < 50:
                probs.append("el contenido está vacío o es demasiado corto")
            n = word_count(str(a.get("summary") or ""))
            if a.get("summary") and not 30 <= n <= 80:
                warnings.append(f"{rel}: 'En resumen' tiene {n} palabras (recomendado: 40–60)")
            faqs = a.get("faqs") or []
            if not isinstance(faqs, list) or any(not isinstance(x, dict) or not x.get("q") or not x.get("a") for x in faqs):
                probs.append("las preguntas frecuentes deben tener pregunta (q) y respuesta (a)")
                faqs = []
            if len(faqs) > 5:
                probs.append(f"hay {len(faqs)} preguntas frecuentes (máximo 5)")
            a["faqs"] = [(str(x["q"]).strip(), str(x["a"]).strip()) for x in faqs]
            # Ley 1123 de 2007 (§9): no promises of results
            for w in ("garantizamos", "ganamos siempre", "100 % de éxito", "100% de éxito", "éxito garantizado"):
                if w in (body + " " + str(a.get("summary") or "")).lower():
                    probs.append(f"el texto dice '{w}': la publicidad de abogados no puede prometer resultados (Ley 1123 de 2007)")
            # Drafts written by Claude mark every figure and legal reference to check: they can never go live as is
            alltext = " ".join([body, str(a.get("title") or ""), str(a.get("summary") or ""), str(a.get("excerpt") or ""),
                                str(a.get("image_alt") or "")] + [f"{x[0]} {x[1]}" for x in a["faqs"]])
            for mark in ("[VERIFICAR", "BORRADOR"):
                n = alltext.count(mark)
                if n and not a["draft"]:
                    probs.append(f"el texto todavía contiene {n} marca(s) «{mark}»: el abogado autor debe verificar esos puntos y borrar las marcas")
            # §13.2: a lawyer must have reviewed it before it goes live
            if not a["draft"] and not a["reviewed"]:
                probs.append("para publicar, marque 'Revisado por el abogado autor' (reviewed: true), o deje el artículo como borrador")
            # Articles drafted by the weekly Claude agent also need the name of the lawyer who reviewed them
            a["generated_by"] = str(a.get("generated_by") or "").strip()
            a["reviewed_by"] = str(a.get("reviewed_by") or "").strip()
            if a["reviewed_by"] and a["reviewed_by"] not in team:
                probs.append(f"'Revisado por' = '{a['reviewed_by']}' no es un abogado del equipo. Use una de estas claves: {', '.join(team)}")
            if a["generated_by"] and not a["draft"] and not a["reviewed_by"]:
                probs.append("este artículo lo redactó Claude: para publicarlo, elija en 'Revisado por' el abogado que verificó "
                             "las cifras, plazos y normas")
            if probs:
                if a["draft"]:
                    warnings.extend(f"{rel} (borrador): {p}" for p in probs)
                    continue
                errors.extend(f"{rel}: {p}" for p in probs)
                continue
            if a["draft"] and not include_drafts:
                continue
            a["html"], a["toc"] = render_markdown(body)
            a["minutes"] = max(1, math.ceil(word_count(body + " " + str(a["summary"])) / WORDS_PER_MIN))
            a["url"] = f"/blog/{cat}/{a['slug']}/"
            arts.append(a)
    # one keyword per article (§3), one URL per article
    seen = {}
    for a in arts:
        k = plain(a["keyword"])
        if k in seen:
            errors.append(f"{a['file']}: la palabra clave '{a['keyword']}' ya la usa {seen[k]} (una palabra clave por artículo, §3)")
        seen[k] = a["file"]
    arts.sort(key=lambda a: (a["published"], a["updated"], a["slug"]), reverse=True)
    return arts, errors, warnings


CALENDAR_FILE = "content/blog/calendario.yml"
CALENDAR_STATES = ["propuesto", "pendiente", "borrador", "publicado", "pausado"]


def load_calendar(root, team, services):
    """content/blog/calendario.yml: topics for the weekly Claude agent, in order of priority.

    Returns (topics, warnings). Problems are only warnings: the calendar does not change the site.
    """
    p = os.path.join(root, CALENDAR_FILE)
    if not os.path.isfile(p):
        return [], []
    try:
        with open(p, encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except Exception as e:  # noqa: BLE001
        return [], [f"{CALENDAR_FILE}: no se pudo leer ({e})"]
    topics, warns, seen = data.get("temas") or [], [], set()
    reserved = {plain(k) for k in RESERVED_KEYWORDS}
    for i, t in enumerate(topics, 1):
        where = f"{CALENDAR_FILE}, tema {i} ({(t or {}).get('titulo', '?')})"
        if not isinstance(t, dict):
            warns.append(f"{CALENDAR_FILE}, tema {i}: formato no válido")
            continue
        for k in ("titulo", "categoria", "palabra_clave", "url", "autor", "servicio", "estado"):
            if not t.get(k):
                warns.append(f"{where}: falta '{k}'")
        if t.get("categoria") and t["categoria"] not in CATEGORIES:
            warns.append(f"{where}: la categoría '{t['categoria']}' no existe")
        if t.get("autor") and t["autor"] not in team:
            warns.append(f"{where}: el autor '{t['autor']}' no existe")
        if t.get("servicio") and t["servicio"] not in services:
            warns.append(f"{where}: el servicio '{t['servicio']}' no existe")
        if t.get("estado") and t["estado"] not in CALENDAR_STATES:
            warns.append(f"{where}: el estado '{t['estado']}' no es válido ({', '.join(CALENDAR_STATES)})")
        if t.get("url") and not SLUG_RE.match(str(t["url"])):
            warns.append(f"{where}: la dirección '{t['url']}' no es válida")
        k = plain(t.get("palabra_clave") or "")
        if k in reserved:
            warns.append(f"{where}: la palabra clave pertenece a una página de servicio (§3)")
        if k and k in seen:
            warns.append(f"{where}: la palabra clave se repite en el calendario")
        seen.add(k)
    return topics, warns


def report(errors, warnings):
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")  # accents on the Windows console
    for w in warnings:
        print("AVISO: " + w, file=sys.stderr)
    if errors:
        print("\nEL SITIO NO SE ACTUALIZÓ. Corrija lo siguiente y vuelva a publicar:", file=sys.stderr)
        for e in errors:
            print("  - " + e, file=sys.stderr)
        sys.exit(1)


MONTHS = ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sep.", "oct.", "nov.", "dic."]
MONTHS_LONG = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
               "noviembre", "diciembre"]


def date_short(d):
    return f"{d.day} {MONTHS[d.month - 1]} {d.year}"


def date_long(d):
    return f"{d.day} de {MONTHS_LONG[d.month - 1]} de {d.year}"


# ---------------------------------------------------------------- /admin/ panel (Sveltia CMS, §13)
def cms_config(team, team_order, services, repo, auth_url, site):
    """admin/config.yml, generated so the authors, services and categories always match the site."""
    authors = [{"label": team[k]["name"], "value": k} for k in team_order]
    svc = [{"label": services[k][1], "value": k} for k in services]

    def fields(cat):
        c = CATEGORIES[cat]
        f = [
            {"name": "title", "label": "Título (H1)", "widget": "string", "maxlength": 70,
             "hint": "La pregunta o el tema del artículo, con la palabra clave al inicio. Máximo 70 caracteres."},
            {"name": "meta_title", "label": "Título para Google", "widget": "string", "minlength": 40, "maxlength": 60,
             "hint": "Entre 50 y 60 caracteres. Termine con «| G&M». Ejemplo: Liquidación Laboral en Colombia: Cómo se Calcula | G&M"},
            {"name": "description", "label": "Descripción para Google", "widget": "text", "minlength": 120, "maxlength": 155,
             "hint": "Entre 140 y 155 caracteres. Resuma lo que el lector encontrará."},
            {"name": "category", "label": "Categoría", "widget": "hidden", "default": cat},
        ]
        if cat == "tributario":
            f.append({"name": "tags", "label": "Etiquetas", "widget": "select", "multiple": True, "required": False,
                      "options": [{"label": "DIAN (se muestra primero en la página de la DIAN)", "value": "dian"}]})
        f += [
            {"name": "keyword", "label": "Palabra clave", "widget": "string",
             "hint": "Una búsqueda informativa (qué es, cómo, cuánto, requisitos, plazos). No puede repetir la de otro artículo ni la de una página de servicio."},
            {"name": "author", "label": "Autor", "widget": "select", "options": authors,
             "hint": "El abogado que escribe o revisa y firma el artículo."},
            {"name": "published", "label": "Fecha de publicación", "widget": "datetime", "type": "date", "default": "{{now}}"},
            {"name": "updated", "label": "Fecha de actualización", "widget": "datetime", "type": "date", "default": "{{now}}",
             "hint": "Cámbiela cada vez que corrija el contenido (no por un error de tipeo)."},
            {"name": "image", "label": "Imagen de portada", "widget": "image",
             "hint": "Horizontal, 1200 × 675 px. Se convierte a WebP al subirla. Fotos propias o con licencia; nunca documentos ni rostros de clientes."},
            {"name": "image_alt", "label": "Texto alternativo de la imagen", "widget": "string", "maxlength": 125,
             "hint": "Describa lo que se ve en la imagen."},
            {"name": "summary", "label": "En resumen", "widget": "text", "maxlength": 450,
             "hint": "De 40 a 60 palabras que respondan directamente la pregunta del título. Es el texto que Google suele mostrar."},
            {"name": "excerpt", "label": "Extracto para las tarjetas", "widget": "string", "maxlength": 110,
             "hint": "Una línea corta."},
            {"name": "service", "label": "Servicio relacionado", "widget": "select", "options": svc, "default": c["services"][0],
             "hint": "La página de servicio a la que enlaza el artículo."},
            {"name": "faq_link", "label": "Pregunta de la página de servicio a enlazar", "widget": "string", "required": False,
             "hint": "Opcional. Copie exactamente una pregunta frecuente de la página de servicio: su respuesta terminará con «Lea la guía completa →»."},
            {"name": "featured", "label": "Artículo destacado", "widget": "boolean", "default": False, "required": False},
            {"name": "draft", "label": "Borrador", "widget": "boolean", "default": True,
             "hint": "Activado: se guarda pero no aparece en el sitio. Desactívelo para publicar."},
            {"name": "reviewed", "label": "Revisado por el abogado autor", "widget": "boolean", "default": False,
             "hint": "Obligatorio para publicar: confirma que el abogado validó el contenido (Ley 1123 de 2007)."},
            {"name": "reviewed_by", "label": "Revisado por", "widget": "select", "options": authors, "required": False,
             "hint": "El abogado que verificó cifras, plazos y normas. Obligatorio para publicar un artículo redactado por Claude."},
            {"name": "generated_by", "label": "Redactado por", "widget": "hidden", "required": False},
            {"name": "review_notes", "label": "Notas de Claude para el abogado", "widget": "text", "required": False,
             "hint": "Solo para la revisión: no aparece en el sitio. Claude anota aquí los datos que conviene confirmar."},
            {"name": "faqs", "label": "Preguntas frecuentes", "label_singular": "pregunta", "widget": "list", "required": False,
             "max": 5, "summary": "{{fields.q}}",
             "fields": [{"name": "q", "label": "Pregunta", "widget": "string"},
                        {"name": "a", "label": "Respuesta", "widget": "text"}]},
            {"name": "body", "label": "Contenido", "widget": "markdown",
             "buttons": ["bold", "italic", "link", "heading-two", "heading-three", "bulleted-list", "numbered-list", "quote"],
             "editor_components": ["image", "table"], "modes": ["rich_text", "raw"],
             "hint": "Empiece en «Título 2» (H2): el H1 es el título del artículo. Párrafos cortos."},
        ]
        return f

    collections = []
    for cat, c in CATEGORIES.items():
        collections.append({
            "name": cat.replace("-", "_"), "label": f"Artículos – {c['name']}", "label_singular": "artículo",
            "folder": f"content/blog/{cat}", "create": True, "extension": "md", "format": "yaml-frontmatter",
            "slug": {"template": "{{slug}}", "editable": ["create"],
                     "pattern": [r"^[a-z0-9]+(-[a-z0-9]+)*$", "Solo minúsculas sin tildes, números y guiones"],
                     "hint": "Acórtela a la palabra clave antes de guardar (ejemplo: liquidacion-laboral). No se puede cambiar después de crear el artículo."},
            "summary": "{{title}}", "preview_path": f"blog/{cat}/{{{{slug}}}}/",
            "fields": fields(cat),
        })
    cat_opts = [{"label": c["name"], "value": k} for k, c in CATEGORIES.items()]
    collections.append({
        "name": "calendario", "label": "Calendario de artículos (Claude)", "label_singular": "calendario",
        "files": [{
            "name": "calendario", "label": "Temas para Claude", "file": CALENDAR_FILE,
            "fields": [{
                "name": "temas", "label": "Temas", "label_singular": "tema", "widget": "list",
                "summary": "{{fields.estado}} · {{fields.titulo}}",
                "hint": "Claude redacta los lunes, miércoles y viernes el primer tema «Pendiente» de esta lista, como borrador. "
                        "Arrastre los temas para cambiar el orden. «Pausado» lo salta. Los temas «Propuesto» los sugiere "
                        "Claude: cámbielos a «Pendiente» para aprobarlos, o bórrelos.",
                "fields": [
                    {"name": "titulo", "label": "Título propuesto (H1)", "widget": "string", "maxlength": 70},
                    {"name": "categoria", "label": "Categoría", "widget": "select", "options": cat_opts},
                    {"name": "palabra_clave", "label": "Palabra clave", "widget": "string",
                     "hint": "Búsqueda informativa (qué es, cómo, cuánto, requisitos, plazos). No la de una página de servicio."},
                    {"name": "url", "label": "Dirección (URL)", "widget": "string",
                     "pattern": [r"^[a-z0-9]+(-[a-z0-9]+)*$", "Solo minúsculas sin tildes, números y guiones"]},
                    {"name": "autor", "label": "Autor sugerido", "widget": "select", "options": authors},
                    {"name": "servicio", "label": "Servicio relacionado", "widget": "select", "options": svc},
                    {"name": "etiquetas", "label": "Etiquetas", "widget": "select", "multiple": True, "required": False,
                     "options": [{"label": "DIAN", "value": "dian"}]},
                    {"name": "notas", "label": "Indicaciones para Claude", "widget": "text", "required": False,
                     "hint": "Opcional: enfoque, preguntas que debe responder, fuentes, qué evitar."},
                    {"name": "estado", "label": "Estado", "widget": "select", "default": "pendiente",
                     "options": [{"label": "Propuesto por Claude (cámbielo a Pendiente para aprobarlo)", "value": "propuesto"},
                                 {"label": "Pendiente", "value": "pendiente"},
                                 {"label": "Borrador (Claude ya lo escribió)", "value": "borrador"},
                                 {"label": "Publicado", "value": "publicado"},
                                 {"label": "Pausado", "value": "pausado"}]},
                ],
            }],
        }],
    })
    cfg = {
        "backend": {"name": "github", "repo": repo, "branch": "main", "base_url": auth_url},
        "site_url": site, "display_url": site,
        "media_folder": "img/blog", "public_folder": "/img/blog",
        "media_libraries": {"default": {"config": {
            "slugify_filename": True,
            "transformations": {"raster_image": {"format": "webp", "quality": 80, "width": 1200, "height": 675}}}}},
        "slug": {"encoding": "ascii", "clean_accents": True, "lowercase": True},
        "collections": collections,
    }
    head = ("# yaml-language-server: $schema=https://unpkg.com/@sveltia/cms/schema/sveltia-cms.json\n"
            "# GENERADO por tools/build_site.py a partir del equipo, los servicios y las categorías del blog.\n"
            "# No lo edite a mano: cambie tools/blog.py (cms_config) o tools/build_site.py y vuelva a construir.\n")
    return head + yaml.safe_dump(cfg, allow_unicode=True, sort_keys=False, width=200)
