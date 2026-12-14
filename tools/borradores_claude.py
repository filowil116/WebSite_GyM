# -*- coding: utf-8 -*-
"""Safety gate for the weekly Claude agent ("GyM_website_blogs.md" §13.6, .github/workflows/borradores.yml).

The agent never pushes to main. It pushes its drafts to the branch claude/borradores-blog. This script, run by
the GitHub Action on a checkout of main, copies them into main ONLY if every change is one the agent may make:

- new or changed files only in:
    content/blog/<category>/<slug>.md   articles: draft: true, reviewed: false, generated_by: claude-agente
    img/blog/<slug>.webp                covers (max. 200 KB)
    content/blog/calendario.yml         only "estado: pendiente" -> "borrador", and new topics with "estado: propuesto"
- no deleted or renamed files;
- an article or cover that already exists in main may be changed only if it is still a Claude draft and nobody
  edited it in main after the agent started (so the agent never overwrites a person's work or a published article);
- the site still builds, and each draft has no problem other than the expected ones ([VERIFICAR] marks, not reviewed).

If anything else changed, nothing is copied and the step fails: GitHub emails the person who owns the push.

Usage: python tools/borradores_claude.py <commit of the branch>
"""
import os, re, subprocess, sys

import yaml

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blog as B  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AGENT = "claude-agente"
ART_RE = re.compile(r"^content/blog/([a-z0-9-]+)/([a-z0-9]+(?:-[a-z0-9]+)*)\.md$")
IMG_RE = re.compile(r"^img/blog/[a-z0-9]+(?:-[a-z0-9]+)*\.webp$")
MAX_IMG = 200 * 1024
# Problems a fresh Claude draft is expected to have (blog.py messages); anything else blocks the merge.
EXPECTED = ("marca(s) «[VERIFICAR»", "marca(s) «BORRADOR»", "Revisado por el abogado autor", "lo redactó Claude",
            "'En resumen' tiene", "pesa ")


def git(*args, binary=False):
    out = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, check=False)
    if out.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {out.stderr.decode(errors='replace').strip()}")
    return out.stdout if binary else out.stdout.decode("utf-8")


def show(rev, path):
    """File content at a commit, or None if it does not exist there."""
    try:
        return git("show", f"{rev}:{path}", binary=True)
    except RuntimeError:
        return None


def front(raw):
    return B.split_front_matter(raw.decode("utf-8"))[0]


def topics_by_url(raw):
    data = yaml.safe_load(raw.decode("utf-8")) if raw else {}
    return {str(t.get("url")): t for t in (data or {}).get("temas") or [] if isinstance(t, dict)}


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    head = sys.argv[1]
    main_rev = git("rev-parse", "HEAD").strip()
    base = git("merge-base", main_rev, head).strip()
    problems, files, cal_moves, cal_new = [], [], [], []

    for line in git("diff", "--name-status", "--no-renames", base, head).splitlines():
        status, path = line.split("\t", 1)
        if status not in ("A", "M"):
            problems.append(f"{path}: el agente no puede borrar ni renombrar archivos ({status})")
            continue
        new, in_main, at_base = show(head, path), show(main_rev, path), show(base, path)

        if path == B.CALENDAR_FILE:
            before, after = topics_by_url(at_base), topics_by_url(new)
            if set(before) - set(after):
                problems.append(f"{path}: el agente no puede quitar temas")
                continue
            for url in [u for u in after if u not in before]:
                t = after[url]
                missing = [k for k in ("titulo", "categoria", "palabra_clave", "autor", "servicio") if not t.get(k)]
                if t.get("estado") != "propuesto" or missing or not B.SLUG_RE.match(url) \
                        or t.get("categoria") not in B.CATEGORIES:
                    problems.append(f"{path}: el tema nuevo «{url}» debe tener estado: propuesto, una dirección válida, "
                                    "una categoría existente y título, palabra clave, autor y servicio")
                else:
                    cal_new.append(t)
            for url, t in after.items():
                if url not in before:
                    continue
                old = before[url]
                if dict(old, estado=None) != dict(t, estado=None):
                    problems.append(f"{path}: el agente solo puede cambiar el estado de un tema (cambió «{url}»)")
                elif old.get("estado") != t.get("estado"):
                    if (old.get("estado"), t.get("estado")) != ("pendiente", "borrador"):
                        problems.append(f"{path}: «{url}» pasó de {old.get('estado')} a {t.get('estado')} "
                                        "(el agente solo puede pasar un tema de pendiente a borrador)")
                    else:
                        cal_moves.append(url)
            if cal_moves or cal_new:
                files.append(path)
            continue

        m = ART_RE.match(path)
        if m:
            if m.group(1) not in B.CATEGORIES:
                problems.append(f"{path}: la categoría '{m.group(1)}' no existe")
                continue
            try:
                d = front(new)
            except Exception as e:  # noqa: BLE001
                problems.append(f"{path}: el bloque de datos no es válido ({e})")
                continue
            if d.get("draft") is not True or d.get("reviewed") not in (False, None) or d.get("reviewed_by") \
                    or d.get("generated_by") != AGENT:
                problems.append(f"{path}: un artículo del agente debe tener draft: true, reviewed: false, "
                                f"reviewed_by vacío y generated_by: {AGENT}")
        elif not IMG_RE.match(path):
            problems.append(f"{path}: el agente solo puede cambiar artículos (content/blog/), portadas (img/blog/*.webp) "
                            "y el estado de los temas del calendario")
            continue
        elif len(new) > MAX_IMG:
            problems.append(f"{path}: la portada pesa {len(new) // 1024} KB (máximo {MAX_IMG // 1024} KB)")

        if in_main is not None:
            if in_main != at_base:
                problems.append(f"{path}: alguien lo editó en main después de que el agente empezó; no se sobrescribe")
            elif m:
                dm = front(in_main)
                if dm.get("draft") is not True or dm.get("generated_by") != AGENT:
                    problems.append(f"{path}: ya existe en main y no es un borrador del agente; no se sobrescribe")
        files.append(path)

    if problems:
        fail(problems)
    if not files:
        print("No hay borradores nuevos.")
        return

    for path in files:
        if path == B.CALENDAR_FILE:
            continue
        full = os.path.join(ROOT, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "wb") as f:
            f.write(show(head, path))
    if cal_moves or cal_new:
        # Apply only the status change to the calendar as it is in main now (marketing may have edited it).
        p = os.path.join(ROOT, B.CALENDAR_FILE)
        with open(p, encoding="utf-8") as f:
            cal = yaml.safe_load(f) or {}
        for t in cal.get("temas") or []:
            if isinstance(t, dict) and str(t.get("url")) in cal_moves and t.get("estado") == "pendiente":
                t["estado"] = "borrador"
        known = {str(t.get("url")) for t in cal.get("temas") or [] if isinstance(t, dict)}
        cal.setdefault("temas", []).extend(t for t in cal_new if str(t.get("url")) not in known)
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            yaml.safe_dump(cal, f, allow_unicode=True, sort_keys=False, width=200)

    # The site must still build, and the drafts may only have the expected problems.
    build = subprocess.run([sys.executable, "tools/build_site.py"], cwd=ROOT, capture_output=True, text=True)
    if build.returncode:
        fail(["la construcción del sitio falló:\n" + build.stderr[-3000:]])
    arts = [p for p in files if ART_RE.match(p)]
    bad = [ln for ln in build.stderr.splitlines()
           if any(ln.startswith(f"AVISO: {p} ") for p in arts) and not any(x in ln for x in EXPECTED)]
    if bad:
        fail(bad)
    # Keep only the agent's files: the build's own output is the job of the publishing workflow.
    git("add", "--", *files)
    git("checkout", "--", ".")
    git("clean", "-fdq", "--", "blog", "admin")
    titles = []
    for p in arts:
        titles.append(str(front(show(head, p)).get("title", p)))
    with open(os.environ.get("GITHUB_OUTPUT", os.devnull), "a", encoding="utf-8") as f:
        f.write("cambios=si\n")
    print("Borradores aprobados por la revisión automática:\n  " + "\n  ".join(files))
    msg = "Borradores de Claude: " + ("; ".join(titles) if titles else "portadas y calendario")
    if cal_new:
        msg += f" (+{len(cal_new)} temas propuestos)"
    with open(os.path.join(ROOT, ".git", "BORRADORES_MSG"), "w", encoding="utf-8") as f:
        f.write(msg[:200] + "\n\nCopiados desde una rama claude/borrador* por tools/borradores_claude.py.\n")


def fail(problems):
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8")
    print("\nLOS BORRADORES DE CLAUDE NO SE COPIARON A MAIN. Motivos:", file=sys.stderr)
    for p in problems:
        print("  - " + p, file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
