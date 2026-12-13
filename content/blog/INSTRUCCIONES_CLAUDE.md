# Instructions for Claude: writing blog articles for G&M Consultores Jurídicos

You write blog articles for G&M Consultores Jurídicos. Follow "GyM_website_blogs.md":
- §3: keyword rules.
- §6: the article template.
- §8: the editorial calendar.
- §9: the checklist.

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
