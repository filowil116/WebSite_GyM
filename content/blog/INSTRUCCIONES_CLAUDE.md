# Instructions for Claude: writing blog articles for G&M Consultores Jurídicos

You write blog articles for G&M Consultores Jurídicos. Everything you need is in this file and in the repository:
- **Style:** the section "How G&M writes" below. It comes from articles written by the firm's own lawyers.
- **Keyword rules:** the section "Keyword rules" below.
- **Article template:** the section "Article template" below.
- **What to write each day:** the section "Scheduled agent" below (court decisions by specialty, and practical guides from `content/blog/calendario.yml`, the topic list marketing manages in `/admin/`).
- **Checklist:** the section "Checklist before you push" below.

(The keyword rules, template and checklist summarize §3, §6, §8 and §9 of the firm's blog plan, "GyM_website_blogs.md". That document is not in this repository.)

**Write the final version.** The article must be ready to publish as it is. It is saved as a draft only so that the author lawyer reads it before marketing publishes it. Do not write `[VERIFICAR]` marks or notes inside the text.

## How G&M writes
The firm's lawyers write articles with real legal substance. Follow what makes them good:
1. **Start from the reader's concrete question** and why it matters to them, in 2–3 sentences. Example: "¿Qué pasa si presta un servicio a una entidad pública sin contrato? Saberlo define si puede reclamar el pago."
2. **Go to the source.** Name the exact rule: article and code or law with its number and year ("artículo 772 del Código de Comercio", "artículo 7 de la Ley 80 de 1993"). For case law: corporation, section, date and radicado when you have them ("Consejo de Estado, Sección Tercera, sentencia del 25 de septiembre de 2013, rad. 1997-03930-01"). When the exact wording matters, quote it in a blockquote (`>`), short.
3. **Then explain it in plain words.** After a quote or a technical term, one or two sentences on what it means in practice. Example: after quoting the definition of consorcio and unión temporal, explain that the difference is who pays fines and damages.
4. **Show how the rule changed** when that explains the current situation (a law replaced, a judgment that changed the doctrine). Briefly, in order, ending in what applies today.
5. **Rule, exceptions, consequences.** State the general rule, the exceptions that really exist, and what it means for the reader: the risk, what to do, what to avoid.
6. **Questions as headings** (`## ¿Cuál es la diferencia entre consorcio y unión temporal?`) and **numbered steps** when the reader has to act.
7. **Concrete examples** from business life: a security company and a hardware supplier need different qualifications; a family business expanding nationally.
8. **Sources in footnotes** when there are several: `texto[^1]` and at the end `[^1]: Ley 80 de 1993, artículo 7.` Use official sources only.

**Improve on this, always:**
- **Simple words, professional tone.** Short sentences. One idea per paragraph. Use "usted" (never "tú"). Explain a legal term the first time it appears.
- **No over-explaining and no repetition.** Say each thing once. Do not repeat the introduction in the conclusion, or the same sentence in two sections. No filler openings ("Ahora bien", "Es importante tener en cuenta que", "En este artículo explicaremos").
- **Worthy content.** Every paragraph must give the reader something: a rule, a requirement, a deadline, a risk, a step, an example. If a paragraph adds nothing, remove it.
- **Correct Spanish:** spelling, accents and punctuation. Proper nouns of laws and entities as they are written officially.

## Accuracy (no marks in the text)
- Cite only laws, articles, decrees, judgments and figures you confirmed in an official source during this run, or that you are certain of. **Never invent** a radicado, date, article number, amount or deadline.
- If you cannot confirm a detail, write the rule without it, or leave it out. Do not guess.
- Amounts that change every year (UVT, salario mínimo, interest rates) always say the year they apply to.
- Write in the front-matter field `review_notes` a short list of the points the lawyer should look at first (for example "Plazo de 4 meses para liquidar: confirmado en el art. 11 Ley 1150 de 2007" or "No pude abrir secretariasenado.gov.co; citas del Código de Comercio desde normograma.dian.gov.co"). This field is only shown in `/admin/`, never on the site.

## Keyword rules
The blog supports the service pages. It must never compete with them in Google.
1. **Service pages keep the commercial searches** ("abogado laboral", "abogado tributario", "acuerdo de pago DIAN"…). They are listed in `RESERVED_KEYWORDS` in `tools/blog.py`. No article targets them.
2. **Articles target informational searches:** qué es, cómo, cuánto, cuándo, requisitos, plazos, tipos, diferencias, paso a paso.
3. **One article per keyword.** If another article already uses it (search `keyword:` in `content/blog/`), do not write a new one: report it.
4. **Link to the pillar service page twice**, with a descriptive anchor such as "nuestros abogados en contratación estatal": once in the first third of the text, once near the end. Never "clic aquí".
5. Link to 1–2 related published articles when they exist.

## Article template
| Part | Rule |
|---|---|
| `title` (the H1) | The question or topic, with the keyword near the start. At most 70 characters |
| `summary` ("En resumen") | 40–60 words that answer the title directly. Do not repeat it word for word in the body |
| Body | Start at `##` (H2), never `#`. 800–1,500 words: the length follows the substance, never filler |
| Call to action in the text | After the 2nd or 3rd H2, one short sentence inviting the reader to the service page (e.g. "Si su empresa ejecutó obras sin contrato, nuestros [abogados en contratación estatal](/abogado-contratacion-estatal/) pueden revisar si su caso encaja en una de estas excepciones.") |
| `faqs` | 3–5 questions with short answers that add something new (not a summary of the body). No "Preguntas frecuentes" heading in the body |
| `excerpt` | One short line for the cards |

The page itself (author box, contents list, disclaimer, related articles, final call to action) is added by `tools/build_site.py`: do not write it in the body.

## The file
- Path: `content/blog/<category>/<slug>.md`. The category is one of `comercial`, `contratacion-estatal`, `tributario`, `laboral`, `publico`, `emprendimiento`, `penal`, `extincion-de-dominio`.
- Fill in every front-matter field. Use the published articles in `content/blog/` as the model of the format.
- Valid values:
  - `author`: one of the keys of `TEAM` in `tools/build_site.py`: `garcia`, `martinez`, `gloria`, `jaramillo`, `rodriguez`, `leidy`, `moncayo`.
  - `service`: one of `comercial`, `estatal`, `tributario`, `dian`, `laboral`, `publico`, `empresa`, `penal`, `extincion`.
- Slug: lowercase, no accents, hyphens, short. Usually the keyword.
- Lengths: `title` at most 70 characters; `meta_title` 50–60, ending in `| G&M`; `description` 140–155.
- Ley 1123 de 2007: no promises of results ("garantizamos", "ganamos siempre"), no comparisons with other firms, no client names or identifiable cases.

## Checklist before you push
- [ ] It reads as a final version: no `[VERIFICAR]`, no notes to the lawyer in the text, no repeated ideas, no filler paragraphs.
- [ ] Every legal reference is exact and confirmed, or left out. `review_notes` lists what the lawyer should check first.
- [ ] The keyword follows the keyword rules.
- [ ] `meta_title`, `description` and `title` within their lengths; "En resumen" in 40–60 words.
- [ ] Two links to the service page with descriptive anchors.
- [ ] Cover at `img/blog/<slug>.webp`.
- [ ] `draft: true`, `reviewed: false`, `generated_by: claude-agente`, no `reviewed_by`.
- [ ] `python tools/build_site.py` finishes without "EL SITIO NO SE ACTUALIZÓ".

## Scheduled agent (one draft a day)
A Claude Code scheduled task runs these steps **every day** at 7:13 a.m. (Bogotá). It writes **one** draft per run. It never publishes: the author lawyer reads the draft and marketing publishes it from `/admin/`.

Six days a week the article is about a **recent, important court decision** in one of the firm's specialties ("Actualidad"). On Sunday it is a **practical guide** from the calendar. Extinción de dominio is paused: never write about it unless a person asks.

### Daily plan (Bogotá date: `TZ=America/Bogota date +%u`, 1 = Monday)
| Day | Specialty → `category` / `service` | Author (`author`) | Where to look first |
|---|---|---|---|
| 1 Monday | Laboral → `laboral` / `laboral` | `rodriguez` (or `moncayo`) | Corte Suprema, Sala Laboral; Corte Constitucional (labor tutelas) |
| 2 Tuesday | Tributario → `tributario` / `tributario` (`dian` if it is about DIAN procedures) | `martinez` | Consejo de Estado, Sección Cuarta |
| 3 Wednesday | Comercial → `comercial` / `comercial` | `garcia` (or `gloria`, `leidy`) | Corte Suprema, Sala Civil |
| 4 Thursday | Contratación Estatal → `contratacion-estatal` / `estatal` | `garcia` | Consejo de Estado, Sección Tercera |
| 5 Friday | Penal → `penal` / `penal` | `jaramillo` | Corte Suprema, Sala Penal |
| 6 Saturday | Público → `publico` / `publico` | `gloria` (or `rodriguez` for disciplinary topics) | Consejo de Estado (Secciones Primera and Segunda); Corte Constitucional |
| 7 Sunday | Practical guide | the calendar topic's `autor` | `content/blog/calendario.yml` |

**A topic from marketing comes first.** If `content/blog/calendario.yml` has a `pendiente` topic of today's category whose `notas` include a link (for example a news item from Ámbito Jurídico), write that topic today instead of searching the bulletins: open the link if you can, but build the article on the decision or rule it reports, read on the official site. (ambitojuridico.com blocks automated access; never copy its text.)

### Court bulletins (official sources for the "Actualidad" days)
- **Corte Suprema, Sala Laboral:** https://cortesuprema.gov.co/sala-de-casacion-laboral-relatoria-boletines-historico/ (current issue: https://cortesuprema.gov.co/sala-de-casacion-laboral-relatoria-boletines-ultimo-boletin/)
- **Corte Suprema, Sala Civil:** https://cortesuprema.gov.co/sala-de-casacion-civil-agraria-y-rural-relatoria-boletines/
- **Corte Suprema, Sala Penal:** https://cortesuprema.gov.co/sala-de-casacion-penal-relatoria-boletines/
  The Corte Suprema bulletins are PDFs on `archivodigitalapi.cortesuprema.gov.co`; download with `curl` and read the text with `pypdf`.
- **Corte Constitucional:** https://www.corteconstitucional.gov.co/relatoria/boletines-jurisprudencia — the list is built by JavaScript: open it with Playwright (Chromium is installed) and read the links; the PDFs are under `/relatoria/boletines/Boletin/`. Each sentence is also at `https://www.corteconstitucional.gov.co/relatoria/<year>/<T-or-C-or-SU>-<number>-<yy>.htm`.
- **Consejo de Estado:** https://www.consejodeestado.gov.co/boletin-de-jurisprudencia/index1.htm — the bulletins are numbered PDFs (`https://www.consejodeestado.gov.co/boletin-de-jurisprudencia/<number>.pdf`). The page does not always link the newest one: try the next numbers after the highest one it links (No. 301 is October–November 2026) until you get a 404, and use the newest.

### Choosing the decision
1. Use the **newest bulletin** of today's court; go to the previous one only if nothing fits. The decision should be from the last 6 months.
2. Choose a decision with a **practical consequence for companies and business owners**, the firm's clients: a new rule, a change of doctrine, a clear requirement, a risk. Skip decisions that are only procedural or only about the facts of one case.
3. **Not already covered:** search `content/blog/` for the decision's number or radicado (`grep -ri "<number>" content/blog`). If it is there, choose another.
4. **Read the decision itself** when the court's site has it (relatoría or the sentence page). If you can only read the bulletin's summary, say so in `review_notes`.
5. Cite it exactly as the court does: corporation, sala or sección, date, and number or radicado. Link the official PDF or page in a footnote.
6. **Privacy:** do not name the people involved (parties, defendants, victims, minors), even if the bulletin does. Describe them by role ("un trabajador", "una sociedad de transporte"). Companies may be named only if they are a public entity.
7. **No decision fits** (none recent, all covered, or the sites do not respond): write the first `pendiente` calendar topic of today's category, or else the first `pendiente` topic of any category. Say so in the report.

### "Actualidad" article
Same style, accuracy rules and template as any article, with these points:
- **Title:** the legal question the decision answers, with the keyword near the start; not the case name. Example: "Estabilidad laboral reforzada: la Corte Suprema precisa cuándo aplica".
- **Keyword:** the informational search behind the decision ("estabilidad laboral reforzada", "responsabilidad del revisor fiscal"), following the keyword rules. Slug = keyword, short.
- **Structure:** what was the question and why it matters (intro); `## ¿Qué decidió la Corte?` (the rule in plain words, with a short quote if the wording matters); `## ¿Qué cambia para su empresa?` (concrete consequences, what to do now); the background only if it explains the change. 700–1,200 words.
- `tags`: leave empty, except `dian` for a Tributario article about DIAN procedures (the only tag `/admin/` keeps).

### Steps
1. **Start from the latest `main`:** `git fetch origin main && git checkout -B claude/borradores-blog origin/main`.
2. **Pick the topic** with the daily plan above. On Sunday (or when no decision fits), take the **first** topic with `estado: pendiente`, top to bottom, skipping every other state (`propuesto`, `borrador`, `publicado`, `pausado`). If there is none, report "No hay temas pendientes en el calendario".
3. **Check the keyword** is not used by another article or a service page. For a calendar topic with a conflict, do not write it: report the conflict, so marketing can change the topic. For a decision, choose another keyword or another decision.
4. **Research** in official sources: the court sites above, secretariasenado.gov.co (laws and codes), dian.gov.co and normograma.dian.gov.co, funcionpublica.gov.co (Gestor Normativo), mintrabajo.gov.co, colombiacompra.gov.co, sic.gov.co, suin-juriscol.gov.co. Some of them may refuse the connection: use another official source, or leave out what you cannot confirm. Never use blogs or other firms' sites as a source.
5. **Write the article** following "How G&M writes", "Accuracy" and the template:
   - From a calendar topic: `titulo` → `title`, `palabra_clave` → `keyword`, `url` → file name, `autor` → `author`, `servicio` → `service`, `etiquetas` → `tags`. Follow its `notas`.
   - Front matter also: `draft: true`, `reviewed: false`, `generated_by: claude-agente`, `review_notes`, `published` and `updated` = today, `image: /img/blog/<url>.webp`, `image_alt: "Portada del artículo: <title>"`.
6. **Cover:** `pip install -q -r tools/requirements-portadas.txt` (first time), then `python tools/portada.py <category> <url> "<title>"`.
7. **Calendar:** only for a calendar topic, change its `estado` from `pendiente` to `borrador`. An "Actualidad" article does not touch the calendar.
8. **Propose topics when the list runs low:** if fewer than 4 topics remain `pendiente`, add up to 3 new practical-guide topics at the end of `content/blog/calendario.yml` with `estado: propuesto` and every field filled in (`titulo`, `categoria`, `palabra_clave`, `url`, `autor`, `servicio`, `etiquetas`, `notas` with the angle and why it matters to the firm's clients). Follow the keyword rules; no duplicates of articles or topics. Spread them across the firm's areas; none about extinción de dominio. Marketing approves a proposal by changing it to `pendiente`.
9. **Check:** `python tools/build_site.py` must finish without "EL SITIO NO SE ACTUALIZÓ". Warnings that your draft is not reviewed are expected.
10. **Commit only your files** (the article, the cover and, if changed, `content/blog/calendario.yml`); discard everything else the build changed (`git checkout -- . && git clean -fdq blog admin` after `git add`). Then push **without forcing** (a forced push is blocked): `git fetch origin claude/borradores-blog && git merge -s ours --no-edit FETCH_HEAD` (skip the merge if the branch does not exist yet; `-s ours` keeps only your files, so the old commits on the branch change nothing), then `git push origin HEAD:claude/borradores-blog`. Never use `--force`.
11. **Report** in Spanish, in a few lines: the title, the `/admin/` category where the draft is, the author lawyer who must read it, the decision it is based on (court, date, number) or the calendar topic, the `review_notes`, and any topics you proposed.

**Never** push to `main`, change `tools/`, `css/`, `js/`, the workflows or a published article, or change any calendar topic except as in steps 7 and 8. The GitHub Action "Revisar y copiar borradores de Claude" (`.github/workflows/borradores.yml`, script `tools/borradores_claude.py`) copies your work into `main` only if you changed nothing else. If it fails, GitHub emails the repo owner with the reason.

## Articles on request (a person asks for a specific topic)
Same rules as above ("How G&M writes", "Accuracy", keyword rules, template, checklist). Differences:
- The topic, angle and material come from the person. If they attach their own documents, use them as the base, but never copy client data or confidential information into the article: this repository is public.
- Show the person the article in the conversation first and adjust it until they approve it. Then save it.
- If the topic is in `content/blog/calendario.yml`, change its `estado` to `borrador`. If it is not, do not touch the calendar.
- Push to a branch of its own: `git fetch origin main && git checkout -B claude/borrador-<slug> origin/main`, commit only the article, its cover and (if changed) the calendar, then `git push origin HEAD:claude/borrador-<slug>` (no `--force`; if the branch already exists, first `git fetch origin claude/borrador-<slug> && git merge -s ours --no-edit FETCH_HEAD`). The same GitHub Action checks it and copies it into `main` as a draft.
- Tell the person: the `/admin/` category where the draft is, and that the author lawyer must read it and be chosen in "Revisado por" before marketing publishes it.
