#!/usr/bin/env python3
"""Build the four language versions of the page from one data file.

Source of truth:
  _src/content.toml   all the text, with the four languages side by side
  _src/template.html  layout only (head, styles, figure, e-mail script)

Output: index.html (en), pt/index.html, es/index.html, fr/index.html,
and sitemap.xml.

A field is either a plain string (the same in every language) or a table with
keys en, pt, es, fr. The build stops if a translated field lacks a language,
so no version can fall behind unnoticed.

Run from anywhere:  python3 _src/build.py   (Python 3.11 or later, no packages)
"""
import datetime
import html
import pathlib
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = "https://gabrielguedesmath.github.io"  # change here when a custom domain arrives
LANGS = ["en", "pt", "es", "fr"]
PATHS = {"en": "/", "pt": "/pt/", "es": "/es/", "fr": "/fr/"}
HTML_LANG = {"en": "en", "pt": "pt-BR", "es": "es", "fr": "fr"}


class Missing(Exception):
    pass


def t(value, lang, where):
    """Pick the text of a field for one language."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value
    if set(value) - set(LANGS):
        raise Missing(f"{where}: unknown language key(s) {sorted(set(value) - set(LANGS))}")
    if lang not in value:
        raise Missing(f"{where}: no '{lang}' text")
    return value[lang]


def attr(s):
    return html.escape(s, quote=True)


# ------------------------------------------------------------------ pieces

def render_links(links, lang, where):
    parts = []
    for i, lk in enumerate(links or []):
        w = f"{where}.links[{i}]"
        label = t(lk["label"], lang, w + ".label")
        after = t(lk.get("after"), lang, w + ".after")
        parts.append(f'<a href="{attr(lk["url"])}">{label}</a>' + (f" {after}" if after else ""))
    return " · ".join(parts)


def render_item(it, lang, where):
    out = ["        <li>", f'          <span class="yr">{it["year"]}</span>', '          <div class="ref">']
    if "title" in it:
        out.append(f'            <span class="t">{t(it["title"], lang, where + ".title")}</span>')
    out.append(f'            <span class="m">{t(it["meta"], lang, where + ".meta")}</span>')
    links = render_links(it.get("links"), lang, where)
    if links:
        out.append(f'            <span class="id-tag">{links}</span>')
    out += ["          </div>", "        </li>"]
    return out


def render_section(sec, lang):
    sid = sec["id"]
    where = f"sections[{sid}]"
    out = [f'    <section id="{sid}">', f'      <h2>{t(sec["heading"], lang, where + ".heading")}</h2>']
    for i, p in enumerate(sec.get("paragraphs", [])):
        cls = ' class="lede"' if p.get("lede") else ""
        out.append(f'      <p{cls}>{t(p["text"], lang, f"{where}.paragraphs[{i}]")}</p>')
    if "areas" in sec:
        out.append('      <div class="areas">')
        for i, a in enumerate(sec["areas"]):
            w = f"{where}.areas[{i}]"
            out += [
                '        <div class="area">',
                f'          <span class="name">{t(a["name"], lang, w + ".name")}</span>',
                f'          <span class="msc">{a["msc"]}</span>',
                f'          <span class="what">{t(a["what"], lang, w + ".what")}</span>',
                "        </div>",
            ]
        out.append("      </div>")
    for g_i, g in enumerate(sec.get("groups", [])):
        w = f"{where}.groups[{g_i}]"
        out.append(f'      <h3>{t(g["heading"], lang, w + ".heading")}</h3>')
        out.append('      <ol class="refs">')
        for i, it in enumerate(g["items"]):
            out += render_item(it, lang, f"{w}.items[{i}]")
        out.append("      </ol>")
    if "items" in sec:
        out.append('      <ol class="refs">')
        for i, it in enumerate(sec["items"]):
            out += render_item(it, lang, f"{where}.items[{i}]")
        out.append("      </ol>")
    out.append("    </section>")
    return out


def render_identity(ident, lang):
    out = [f'    <h1>{ident["name"]}</h1>', f'    <p class="post">{t(ident["post"], lang, "identity.post")}</p>', '    <ul class="links">']
    e = ident.get("email")
    if e:
        out.append(
            '      <li><span class="k">E-mail</span><span class="v">'
            f'<span class="eml" data-u="{attr(e["user"])}" data-d="{attr(e["domain"])}"></span></span></li>'
        )
    for p in ident["profiles"]:
        out.append(f'      <li><span class="k">{p["key"]}</span><span class="v"><a href="{attr(p["url"])}">{p["label"]}</a></span></li>')
    out.append("    </ul>")
    return out


def render(template, data, lang):
    meta = data["languages"][lang]
    nav = "\n".join(
        '      <a href="{href}" lang="{hl}" hreflang="{hl}"{cur}>{name}</a>'.format(
            href=PATHS[l], hl=HTML_LANG[l], cur=' aria-current="page"' if l == lang else "",
            name=data["languages"][l]["name"],
        )
        for l in LANGS
    )
    nav = f'<nav class="langs" aria-label="{attr(meta["nav"])}">\n{nav}\n    </nav>'
    head = "\n".join(
        [f'<link rel="canonical" href="{BASE}{PATHS[lang]}">']
        + [f'<link rel="alternate" hreflang="{HTML_LANG[l]}" href="{BASE}{PATHS[l]}">' for l in LANGS]
        + [f'<link rel="alternate" hreflang="x-default" href="{BASE}/">']
    )
    main = ["  <main>"]
    for sec in data["sections"]:
        main += render_section(sec, lang)
        main.append("")
    main += ["    <footer>", f'      {t(data["footer"]["text"], lang, "footer")}', "    </footer>", "  </main>"]

    out = template
    for token, value in {
        "{{HTML_LANG}}": HTML_LANG[lang],
        "{{DESCRIPTION}}": attr(meta["description"]),
        "{{FIGURE_LABEL}}": attr(meta["figure"]),
        "<!--ALTERNATES-->": head,
        "<!--IDENTITY-->\n": "\n".join(render_identity(data["identity"], lang)) + "\n",
        "<!--LANGNAV-->": nav,
        "<!--MAIN-->\n": "\n".join(main) + "\n",
    }.items():
        assert out.count(token) == 1, (lang, token, out.count(token))
        out = out.replace(token, value)
    assert "{{" not in out
    return out


def sitemap():
    today = datetime.date.today().isoformat()
    urls = "\n".join(
        f"  <url><loc>{BASE}{PATHS[l]}</loc><lastmod>{today}</lastmod></url>" for l in LANGS
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n"
    )


def main():
    try:
        data = tomllib.loads((ROOT / "_src" / "content.toml").read_text(encoding="utf-8"))
    except tomllib.TOMLDecodeError as e:
        sys.exit(
            f"content.toml could not be read: {e}\n"
            "Usual cause: a string between '...' that contains an apostrophe, or one\n"
            'between "..." that contains a double quote (as in <a href="...">).\n'
            "For text with both, use three single quotes on each side: '''text'''"
        )
    template = (ROOT / "_src" / "template.html").read_text(encoding="utf-8")
    pages, problems = {}, []
    for lang in LANGS:
        try:
            pages[lang] = render(template, data, lang)
        except Missing as e:
            problems.append(f"[{lang}] {e}")
    if problems:
        sys.exit("Build stopped, nothing written:\n  " + "\n  ".join(problems))
    for lang, page in pages.items():
        target = ROOT / ("index.html" if lang == "en" else f"{lang}/index.html")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(page, encoding="utf-8")
        print(f"{lang}: {target.relative_to(ROOT)} ({len(page)} bytes)")
    if "--sitemap" in sys.argv:
        (ROOT / "sitemap.xml").write_text(sitemap(), encoding="utf-8")
        print("sitemap.xml updated")


if __name__ == "__main__":
    main()
