#!/usr/bin/env python3
"""Build the website: content/ + pages/ -> site/*.html

Usage: python3 build.py       (Python 3.8+, nothing to install)
"""
import html
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CONTENT, PAGES, SITE = ROOT / "content", ROOT / "pages", ROOT / "site"
CONFIG = json.loads((CONTENT / "site.json").read_text(encoding="utf-8"))
esc = html.escape

NAV = [("index", "Home"), ("poetry", "Poetry"), ("reflections", "Reflections"),
       ("publications", "Published Works"), ("journeys", "Journeys"), ("about", "About")]

# page -> (template, title, description)
META = {
    "index": ("home", "James P. West: Poet, Economist, Educator",
              "The personal website of James Patrick West, poet, economist, educator and traveler."),
    "poetry": ("poetry", "Poetry | James P. West",
               "Poems by James Patrick West on character, relationships, faith and society."),
    "voice": ("voice", "In His Own Voice | James P. West", "James Patrick West reads his poems."),
    "reflections": ("reflections", "Reflections | James P. West",
                    "Essays, observations and recollections, beginning with a 2023 journey back to India and the Middle East."),
    "publications": ("publications", "Published Works | James P. West",
                     "Poetry collections and academic writing by James Patrick West, including the forthcoming Wayward Toward Oneness."),
    "journeys": ("journeys", "Journeys | James P. West",
                 "India, Slovakia, the Gulf and beyond: the travels that shaped the life and work of James Patrick West."),
    "about": ("about", "About Jim | James P. West",
              "James Patrick West is professor emeritus of economics and business at Moravian University, and a poet."),
    "404": ("404", "Page not found | James P. West", "This page could not be found."),
}


def read_entry(path):
    """Read a text file: optional 'key: value' lines between --- marks, then the text."""
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n")
    meta, body = {}, text
    match = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if match:
        body = match.group(2)
        for line in match.group(1).splitlines():
            if line.strip():
                if ":" not in line:
                    raise SystemExit(f"{path}: expected 'name: value' but found: {line}")
                key, value = line.split(":", 1)
                meta[key.strip().lower()] = value.strip()
    meta["slug"] = path.stem
    return meta, body.strip("\n")


def read_folder(name):
    """All entries in a folder, by their 'order' number, then title. Files starting with _ are skipped."""
    entries = []
    for path in (CONTENT / name).glob("*.md"):
        if path.name.startswith("_"):
            continue
        meta, body = read_entry(path)
        if not meta.get("title"):
            raise SystemExit(f"{path}: a 'title:' line is needed at the top")
        entries.append((meta, body))
    return sorted(entries, key=lambda e: (int(e[0].get("order") or 999), e[0]["title"]))


def inline(text):
    text = esc(text, quote=False)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)


def prose(text):
    """Simple Markdown: paragraphs, ## headings, - lists, > quotes, links, *emphasis*."""
    out = []
    for block in re.split(r"\n\s*\n", text.strip()):
        lines = block.splitlines()
        if block.startswith("## "):
            out.append(f"<h2>{inline(block[3:])}</h2>")
        elif all(line.startswith("- ") for line in lines):
            out.append("<ul>" + "".join(f"<li>{inline(line[2:])}</li>" for line in lines) + "</ul>")
        elif block.startswith(">"):
            quote = " ".join(line.lstrip("> ") for line in lines)
            out.append(f"<blockquote><p>{inline(quote)}</p></blockquote>")
        else:
            out.append(f"<p>{inline(' '.join(lines))}</p>")
    return "\n".join(out)


def figure(meta):
    if not meta.get("photo"):
        return ""
    if not meta.get("photo_alt"):
        raise SystemExit(f"{meta['slug']}: a photo needs a 'photo_alt:' line describing it")
    caption = meta.get("photo_caption")
    caption = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
    return (f'<figure><img src="assets/images/{esc(meta["photo"])}" alt="{esc(meta["photo_alt"])}" loading="lazy">'
            f"{caption}</figure>")


def verse(text):
    """Every line and stanza break is kept, and leading spaces become an indent."""
    stanzas = []
    for stanza in re.split(r"\n[ \t]*\n", text):
        lines = []
        for line in stanza.splitlines():
            line = line.expandtabs(4).rstrip()
            indent = len(line) - len(line.lstrip())
            style = f' style="margin-left:{indent * 0.5:g}em"' if indent else ""
            lines.append(f'<span class="line"{style}>{inline(line.lstrip())}</span>')
        stanzas.append('<p class="stanza">' + "\n".join(lines) + "</p>")
    return "\n".join(stanzas)


def poem(meta, body, heading="h2"):
    parts = [f'<article class="poem" id="{meta["slug"]}">',
             f'<{heading}>{inline(meta["title"])}</{heading}>', verse(body)]
    source = [f'<cite>{esc(meta["source"])}</cite>'] if meta.get("source") else []
    if meta.get("date"):
        source.append(esc(meta["date"]))
    parts.append(f'<p class="attribution">{", ".join(["James Patrick West"] + source)}</p>')
    if meta.get("audio"):
        parts.append(f'<audio controls preload="none" src="assets/audio/{esc(meta["audio"])}" '
                     f'aria-label="Jim reads {esc(meta["title"])}"></audio>')
    if meta.get("commentary"):
        parts.append(f'<p class="commentary">{inline(meta["commentary"])}</p>')
    parts += [figure(meta), "</article>"]
    return "\n".join(filter(None, parts))


def reflection(meta, body):
    kicker = " · ".join(esc(meta[k]) for k in ("kicker", "date") if meta.get(k))
    link = (f'<p class="text-links"><a href="{esc(meta["link"])}">{esc(meta.get("link_text") or "Read more")}</a></p>'
            if meta.get("link") else "")
    photo = figure(meta)
    return (f'<article class="reflection{" with-photo" if photo else ""}" id="{meta["slug"]}">'
            f'<div class="prose"><h2>{inline(meta["title"])}</h2>'
            f'{f"""<p class="byline">{kicker}</p>""" if kicker else ""}'
            f"{prose(body)}{link}</div>{photo}</article>")


def publications(items):
    out = []
    for kind in dict.fromkeys(item["type"] for item in items):
        out.append(f'<section><h2>{esc(kind)}</h2><div>')
        for item in (i for i in items if i["type"] == kind):
            imprint = ", ".join(esc(item[k]) for k in ("publisher", "year") if item.get(k))
            out.append(f'<article class="work"><h3>{esc(item["title"])}</h3>'
                       f'<p class="byline">{esc(item["byline"])}. {imprint}.</p>')
            if item.get("description"):
                out.append(f'<p>{inline(item["description"])}</p>')
            out += [f'<p class="detail">{esc(d)}</p>' for d in item.get("details", [])]
            if item.get("link"):
                out.append(f'<p class="text-links"><a href="{esc(item["link"])}">{esc(item["link_text"])}</a></p>')
            out.append("</article>")
        out.append("</div></section>")
    return "\n".join(out)


def journeys():
    data = json.loads((CONTENT / "places.json").read_text(encoding="utf-8"))
    b, pins, items = data["bounds"], [], []
    for p in data["places"]:
        p["x"] = round((p["lon"] - b["west"]) / (b["east"] - b["west"]) * 100, 2)
        p["y"] = round((b["north"] - p["lat"]) / (b["north"] - b["south"]) * 100, 2)
        pins.append(f'<span class="pin {p["label"]}" style="left:{p["x"]}%;top:{p["y"]}%"><span>{esc(p["name"])}</span></span>')
        items.append(f'<li><strong>{esc(p["name"])}</strong>, {esc(p["country"])}. {esc(p["note"])}</li>')
    keys = ("id", "name", "country", "note", "label", "x", "y")
    script = json.dumps([{k: p[k] for k in keys} for p in data["places"]], ensure_ascii=False)
    return "".join(pins), f'<ul class="plain">{"".join(items)}</ul>', script.replace("<", "\\u003c")


def main_photo():
    caption = CONFIG.get("main_photo_caption")
    caption = f"<figcaption>{inline(caption)}</figcaption>" if caption else ""
    alt = ("About forty people of different ages gathered for a group photograph on a red stone terrace, "
           "with a white, lotus-shaped building on the horizon behind them")
    return ('<figure class="main-photo"><img src="assets/images/main-photo.jpg" '
            'srcset="assets/images/main-photo-640.jpg 640w, assets/images/main-photo.jpg 1024w" '
            f'sizes="(max-width: 60rem) 92vw, 680px" width="1024" height="768" alt="{alt}">{caption}</figure>')


BOOK_COVER = """<div class="cover-wrap"><div class="cover" role="img" aria-label="Temporary typographic cover for Wayward Toward Oneness">
<span class="cover-title">Wayward<br>Toward<br>Oneness</span><span class="cover-kind">Poems</span><span class="cover-author">James Patrick West</span></div>
<p class="cover-note">Temporary cover</p></div>"""

STRUCTURED = {
    "index": {"@context": "https://schema.org", "@type": "Person", "name": "James Patrick West",
              "alternateName": "James P. West", "url": CONFIG["url"] + "/",
              "jobTitle": "Professor Emeritus of Economics and Business",
              "affiliation": {"@type": "CollegeOrUniversity", "name": "Moravian University"}},
    "publications": {"@context": "https://schema.org", "@type": "Book", "name": "Wayward Toward Oneness",
                     "author": {"@type": "Person", "name": "James Patrick West"},
                     "publisher": {"@type": "Organization", "name": "Archway Publishing"},
                     "isbn": "9781463012625", "creativeWorkStatus": "Forthcoming"},
}


def layout(page, body, nav, scripts=""):
    _, title, description = META[page]
    url = CONFIG["url"] + ("/" if page == "index" else f"/{page}.html")
    links = "".join(f'<li><a href="{p}.html"{" aria-current=" + chr(34) + "page" + chr(34) if p == page else ""}>{label}</a></li>'
                    for p, label in nav)
    robots = '\n<meta name="robots" content="noindex, nofollow">' if CONFIG.get("preview") else ""
    data = (f'\n<script type="application/ld+json">{json.dumps(STRUCTURED[page], ensure_ascii=False)}</script>'
            if page in STRUCTURED else "")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">{robots}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="James P. West">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{CONFIG["url"]}/assets/images/main-photo.jpg">
<link rel="icon" href="assets/images/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="assets/images/apple-touch-icon.png">
<link rel="stylesheet" href="assets/css/style.css">{data}
</head>
<body>
<a class="skip" href="#content">Skip to content</a>
<header class="site-head">
  <div class="wrap">
    <p class="site-name"><a href="index.html">James P. West</a></p>
    <p class="site-line">Poet · Economist · Educator</p>
    <nav aria-label="Main"><ul>{links}</ul></nav>
  </div>
</header>
<main id="content">
{body}
</main>
<footer class="site-foot">
  <div class="wrap">
    <nav aria-label="Footer"><ul>{links}</ul></nav>
    <p>© 2026 James Patrick West</p>
  </div>
</footer>{scripts}
</body>
</html>
"""


def main():
    poems = read_folder("poems")
    recorded = [p for p in poems if p[0].get("audio")]
    featured = next((p for p in poems if p[0].get("featured", "").lower() in ("yes", "true")), poems[0])
    pins, places, place_data = journeys()
    parts = {
        "main_photo": main_photo(),
        "featured_poem": poem(*featured),
        "book_cover": BOOK_COVER,
        "poems": "\n".join(poem(*p) for p in poems),
        "recorded_poems": "\n".join(poem(*p) for p in recorded),
        "reflections": "\n".join(reflection(*r) for r in read_folder("reflections")),
        "publications": publications(json.loads((CONTENT / "publications.json").read_text(encoding="utf-8"))),
        "biography": prose((CONTENT / "biography.md").read_text(encoding="utf-8")),
        "pins": pins, "places": places,
    }
    # "In His Own Voice" exists only once a poem has a recording.
    nav = NAV[:2] + [("voice", "In His Own Voice")] + NAV[2:] if recorded else NAV
    if not recorded:
        (SITE / "voice.html").unlink(missing_ok=True)

    for page, _ in nav:
        template = (PAGES / f"{META[page][0]}.html").read_text(encoding="utf-8")
        body = re.sub(r"\{\{(\w+)\}\}", lambda m: parts[m.group(1)], template)
        scripts = ""
        if page == "journeys":
            scripts = (f"\n<script>var PLACES = {place_data};</script>"
                       '\n<script src="assets/js/bitwrench-lean.umd.min.js"></script>'
                       '\n<script src="assets/js/journeys.js"></script>')
        (SITE / f"{page}.html").write_text(layout(page, body, nav, scripts), encoding="utf-8")
        print(f"site/{page}.html")

    # The host shows this page at any mistyped address, so its links start from the top of the site.
    page = layout("404", (PAGES / "404.html").read_text(encoding="utf-8"), nav)
    page = page.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<base href="/">', 1)
    page = re.sub(r'<a class="skip".*?</a>\n|<link rel="canonical".*?>\n|<meta property="og:.*?>\n', "", page)
    (SITE / "404.html").write_text(page, encoding="utf-8")
    print("site/404.html")


if __name__ == "__main__":
    main()
