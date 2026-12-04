# gabrielguedesmath.github.io

Personal academic page of Gabriel Guedes (UFRPE, Recife, Brazil).

https://gabrielguedesmath.github.io

Languages: English (`/`), Português (`/pt/`), Español (`/es/`), Français (`/fr/`).

## How to edit

The four pages are generated from one data file. Never edit the `index.html`
files by hand: the next build overwrites them.

1. Edit `_src/content.toml`. Every text field is either one string (the same
   in all languages: titles in their original language, authors, journal data)
   or four lines `key.en`, `key.pt`, `key.es`, `key.fr`.
2. Run `python3 _src/build.py` (Python 3.11 or later, no packages needed).
   Add `--sitemap` to refresh the dates in `sitemap.xml`.
3. Commit and push. GitHub Pages publishes in a minute or two.

The build writes nothing if a translated field lacks one of the four languages,
and it names the field that needs attention.

Layout and styles live in `_src/template.html`.

Quoting in TOML: text with an apostrophe goes between double quotes,
text with an HTML link goes between single quotes, and text with both goes
between triple single quotes, `'''like this'''`.
