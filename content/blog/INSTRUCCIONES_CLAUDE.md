# Instructions for Claude: writing blog articles for G&M Consultores Jurídicos

You write blog articles for G&M Consultores Jurídicos. Everything you need is in this file and in the repository:
- **Keyword rules:** the section "Keyword rules" below.
- **Article template:** the section "Article template" below.
- **Editorial calendar:** `content/blog/calendario.yml`, the topic list marketing manages in `/admin/`.
- **Checklist:** the section "Checklist before you push" below.

(These sections summarize §3, §6, §8 and §9 of the firm's blog plan, "GyM_website_blogs.md". That document is not in this repository.)

## Keyword rules
The blog supports the service pages. It must never compete with them in Google.
1. **Service pages keep the commercial searches** ("abogado laboral", "abogado tributario", "acuerdo de pago DIAN"…). They are listed in `RESERVED_KEYWORDS` in `tools/blog.py`. No article targets them.
2. **Articles target informational searches:** qué es, cómo, cuánto, cuándo, requisitos, plazos, tipos, paso a paso.
3. **One article per keyword.** If another article already uses it (search `keyword:` in `content/blog/`), do not write a new one: report it.
4. **Link to the pillar service page twice**, with a descriptive anchor such as "nuestros abogados laborales": once in the first third of the text, once near the end. Never "clic aquí".
5. Link to 1–2 related published articles when they exist.

## Article template
| Part | Rule |
|---|---|
| `title` (the H1) | The question or topic, with the keyword near the start. At most 70 characters |
| `summary` ("En resumen") | 40–60 words that answer the title directly. Google often shows this text |
| Body | Start at `##` (H2), never `#`. One idea per H2; H3 only when needed. Paragraphs of 2–4 lines; lists and tables where they help. 900–1,800 words |
| Call to action in the text | After the 2nd or 3rd H2, one short paragraph inviting the reader to the service page (e.g. "Si su empresa tiene un caso de liquidación, nuestros [abogados laborales](/abogado-laboral/) lo revisan en una primera asesoría sin costo") |
| `faqs` | 3–5 questions with short answers. Do not write a "Preguntas frecuentes" heading in the body |
| `excerpt` | One short line for the cards |
| Tone | Spanish, "usted", plain language. Explain each legal term the first time |

The page itself (author box, contents list, disclaimer, related articles, final call to action) is added by `tools/build_site.py`: do not write it in the body.

## Checklist before you push
- [ ] The keyword follows the keyword rules above.
- [ ] `meta_title` 50–60 characters ending in `| G&M`; `description` 140–155; `title` at most 70.
- [ ] "En resumen" answers the title in 40–60 words.
- [ ] Two links to the service page; descriptive anchors.
- [ ] Every figure, deadline, amount and legal reference is marked `[VERIFICAR: …]` for the author lawyer.
- [ ] Ley 1123 de 2007: no promises of results, no comparisons with other firms, no client names or identifiable cases.
- [ ] Cover at `img/blog/<slug>.webp`, 1200 × 675, under 150 KB.
- [ ] `draft: true`, `reviewed: false`.
- [ ] `python tools/build_site.py` finishes without "EL SITIO NO SE ACTUALIZÓ".

## The file
- Path: `content/blog/<category>/<slug>.md`. The category is one of `comercial`, `contratacion-estatal`, `tributario`, `laboral`, `publico`, `emprendimiento`.
- Fill in every front-matter field. Use `content/blog/laboral/liquidacion-laboral.md` as the model.
- Valid values:
  - `author`: one of the keys of `TEAM` in `tools/build_site.py`: `garcia`, `martinez`, `gloria`, `jaramillo`, `rodriguez`, `leidy`, `moncayo`.
  - `service`: one of `comercial`, `estatal`, `tributario`, `dian`, `laboral`, `publico`, `empresa`.
- Slug: lowercase, no accents, hyphens, short. Usually the keyword.
- Lengths:
  - `title` (H1): at most 70 characters.
  - `meta_title`: 50–60 characters, ending in `| G&M`.
  - `description`: 140–155 characters.
  - `summary` ("En resumen"): 40–60 words that answer the H1 directly.
- Body: start at `##` (H2). Never use `#`. Do not write a "Preguntas frecuentes" heading; put 3–5 questions in `faqs`.
- Image: `img/blog/<slug>.webp`, 1200 × 675, under 150 KB. If there is none, say so; do not invent a path.

## Rules
- **Always** set `draft: true` and `reviewed: false`. Never set `draft: false` or `reviewed: true`. A person publishes, after the author lawyer's review.
- Before writing, check that the keyword is not used by:
  - another article (search `keyword:` in `content/blog/`);
  - a service page (`RESERVED_KEYWORDS` in `tools/blog.py`).
- Write in Spanish, using "usted": short paragraphs and plain language.
- Do not invent figures, deadlines, amounts (UVT, salaries) or legal references. Mark anything to verify as `[VERIFICAR]` for the author lawyer.
- Ley 1123 de 2007:
  - no promises of results ("garantizamos", "ganamos siempre");
  - no comparisons with other firms;
  - no client names or identifiable cases.
- Link to the pillar service page twice, with a descriptive anchor ("nuestros abogados laborales"):
  - once in the first third of the text;
  - once near the end.
- Run `python tools/build_site.py`. It must finish without "EL SITIO NO SE ACTUALIZÓ". Warnings about drafts are expected.

## Weekly agent (scheduled task)
A Claude Code scheduled task runs these steps every Monday. It writes **one** draft per run. It never publishes: people review and publish from `/admin/`.

1. **Start from the latest `main`:** `git fetch origin main && git checkout -B claude/borradores-blog origin/main`.
2. **Pick the topic:** in `content/blog/calendario.yml`, take the **first** topic with `estado: pendiente`, top to bottom. Skip `pausado`, `borrador` and `publicado`. If there is none, stop and report "No hay temas pendientes en el calendario".
3. **Check the keyword** is not used by another article or a service page (see "Rules" above). If it is, do not write anything: report the conflict, so marketing can change the topic.
4. **Research** in official sources when the network allows them: secretariasenado.gov.co (laws and codes), dian.gov.co and normograma.dian.gov.co, funcionpublica.gov.co (Gestor Normativo), corteconstitucional.gov.co, mintrabajo.gov.co, colombiacompra.gov.co, sic.gov.co, suin-juriscol.gov.co. Never use blogs or other firms' sites as a source for figures or rules.
5. **Write the article** with the article template above:
   - 900–1,800 words; `title`, `palabra_clave` → `keyword`, `url` → file name, `autor` → `author`, `servicio` → `service`, `etiquetas` → `tags`, all from the calendar topic. Follow its `notas`.
   - Front matter also: `draft: true`, `reviewed: false`, `generated_by: claude-agente`, no `reviewed_by`, `published` and `updated` = today, `image: /img/blog/<url>.webp`, `image_alt: "Portada del artículo: <title>"`.
   - **Every** figure, deadline, amount (UVT, salaries, percentages) and legal reference is marked `[VERIFICAR: <what to check> – <official source URL you used, or "sin fuente">]`. The author lawyer checks each one and removes the mark. The site refuses to publish while any mark remains.
   - 3–5 `faqs`. Two links to the service page (see "Rules").
6. **Cover:** `pip install -q -r tools/requirements-portadas.txt` (first time), then `python tools/portada.py <category> <url> "<title>"`. It writes `img/blog/<url>.webp`.
7. **Calendar:** change **only** that topic's `estado` from `pendiente` to `borrador`. Change nothing else in the file.
8. **Check:** `python tools/build_site.py` must finish without "EL SITIO NO SE ACTUALIZÓ". Warnings about your draft ([VERIFICAR], not reviewed) are expected.
9. **Commit only your three files** (the article, the cover, `content/blog/calendario.yml`); discard everything else the build changed (`git checkout -- . && git clean -fdq blog admin` after `git add`). Then `git push --force origin HEAD:claude/borradores-blog`.
10. **Report** in Spanish, in a few lines: the title, the `/admin/` category where the draft is, the number of `[VERIFICAR]` marks, the author lawyer who must review it, and anything you could not confirm.

**Never** push to `main`, change `tools/`, `css/`, `js/`, the workflows or a published article. The GitHub Action "Revisar y copiar borradores de Claude" (`.github/workflows/borradores.yml`, script `tools/borradores_claude.py`) copies your draft into `main` only if you changed nothing else. If it fails, GitHub emails the repo owner with the reason.
