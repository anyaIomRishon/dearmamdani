"""Builds the Dear Mamdani site from content/ into HTML pages at the repository root.

Run:  python3 build.py
- content/pages/<name>.html  -> <name>.html (index.html is the home page)
- content/letters/<slug>.html -> letters/<slug>.html, listed newest first on letters/index.html
  Each letter starts with a header block:
    <!--
    title: Let robotaxis drive NYC
    date: 2026-11-12
    summary: One or two sentences for the letters list and the home page.
    topics: Transportation, Safety
    sign: https://forms.gle/...   (optional: shows a "Sign the letter" box)
    image: assets/photos/x.jpg   (optional header photo; also add alt: and credit:)
    order: 2   (optional: breaks ties between letters with the same date; higher shows first)
    -->
  Files starting with "_" are skipped (content/letters/_template.html is the starting point for new letters).
Set PREVIEW = False at launch to remove the preview banner and let search engines index the site.
"""
import html, json, pathlib, re, datetime

PREVIEW = False
SITE = "Dear Mamdani"
TAGLINE = "Weekly letters and a monthly scorecard from New Yorkers"
SUBSTACK = "https://dearmamdani.substack.com"
PERSONAL = "https://wethemiddle.substack.com"
ROOT = pathlib.Path(__file__).parent
BASE = "https://dearmamdani.nyc/"
AUTHOR = "Anya Levitov"
X_HANDLE = "@dearmamdani"
DEFAULT_IMAGE = "assets/photos/wordmark.png"
# Visitor counting with GoatCounter (free, no cookies, no consent banner). Put the site code from
# goatcounter.com here, e.g. "dearmamdani" for https://dearmamdani.goatcounter.com. Empty = off.
GOATCOUNTER = ""
NAV = [("agenda.html", "Our agenda"), ("letters/index.html", "Letters"), ("scorecard.html", "Scorecard"),
       ("take-action.html", "Take action"), ("get-in-touch.html", "Get in touch"), ("about.html", "About")]

def meta_block(text):
    m = re.match(r"\s*<!--(.*?)-->", text, re.S)
    meta = {}
    if m:
        for line in m.group(1).strip().splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text

def page_head(body):
    """Wrap a page's opening eyebrow, headline and lede in the blue page-head panel."""
    m = re.match(r'\s*(<p class="eyebrow">.*?</p>\s*<h1>.*?</h1>\s*(?:<p class="lede">.*?</p>)?)', body, re.S)
    if not m:
        return body
    return f'<header class="page-head">{m.group(1)}</header>' + body[m.end():]

def json_ld(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("</", "<\\/") + "</script>"

PUBLISHER = {"@type": "Organization", "name": SITE, "url": BASE,
             "logo": {"@type": "ImageObject", "url": BASE + DEFAULT_IMAGE},
             "sameAs": [SUBSTACK, "https://x.com/dearmamdani"]}

def page(title, body, path, description="", extra_head="", scripts="", image="", og_type="website", ld=None):
    body = page_head(body)
    depth = path.count("/")
    rel = "../" * depth
    current = ' aria-current="page"'
    nav = "".join(f'<a href="{rel}{href}"{current if href == path else ""}>{label}</a>' for href, label in NAV)
    robots = '<meta name="robots" content="noindex">' if PREVIEW else ""
    banner = '<div class="preview">Preview — this site is not launched yet. Figures and wording may change.</div>' if PREVIEW else ""
    full_title = SITE if title == SITE else f"{title} · {SITE}"
    year = datetime.date.today().year
    url = BASE + ("" if path == "index.html" else path)
    desc = html.escape(description or TAGLINE)
    img = BASE + (image or DEFAULT_IMAGE)
    card = "summary_large_image" if image else "summary"
    seo = (f'<link rel="canonical" href="{url}">\n'
           f'<link rel="alternate" type="application/rss+xml" title="{SITE} letters" href="{BASE}feed.xml">\n'
           f'<meta property="og:site_name" content="{SITE}">\n<meta property="og:type" content="{og_type}">\n'
           f'<meta property="og:title" content="{html.escape(title)}">\n<meta property="og:description" content="{desc}">\n'
           f'<meta property="og:url" content="{url}">\n<meta property="og:image" content="{img}">\n'
           f'<meta name="twitter:card" content="{card}">\n<meta name="twitter:site" content="{X_HANDLE}">\n'
           f'<meta name="twitter:title" content="{html.escape(title)}">\n<meta name="twitter:description" content="{desc}">\n'
           f'<meta name="twitter:image" content="{img}">')
    if ld:
        seo += "\n" + json_ld(ld)
    if GOATCOUNTER and not PREVIEW:
        scripts += f'\n<script data-goatcounter="https://{GOATCOUNTER}.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>'
    return f"""<!doctype html>
<html lang="en" data-root="{rel}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{html.escape(full_title)}</title>
<meta name="description" content="{desc}">
{seo}
{robots}
<link rel="stylesheet" href="{rel}assets/site.css">
{extra_head}
</head>
<body>
{banner}
<header class="site-head"><div class="wrap">
  <a class="brand" href="{rel}index.html"><b>Dear <em>Mamdani</em></b><span>{TAGLINE}</span><span class="indep">Independent · Not affiliated with the Mayor or his campaign</span></a>
  <nav class="nav" aria-label="Main">{nav}<a class="btn" href="{SUBSTACK}/subscribe">Subscribe</a></nav>
</div></header>
<main><div class="wrap">
{body}
</div></main>
<footer class="site-foot"><div class="wrap">
  <span>© {year} {SITE}, an independent citizens\u2019 project. Not affiliated with Mayor Mamdani, his campaign or City Hall. Data from public sources, cited on every figure.</span>
  <span><a href="{rel}about.html#corrections">Corrections</a> · <a href="{SUBSTACK}">Dear Mamdani on Substack</a> · Also by Anya: <a href="{PERSONAL}">We, the Middle</a></span>
</div></footer>
{scripts.replace("{rel}", rel)}
</body>
</html>
"""

def build():
    letters = []
    for f in sorted((ROOT / "content" / "letters").glob("*.html")):
        if f.name.startswith("_"):
            continue
        meta, body = meta_block(f.read_text())
        slug = f.stem
        meta["slug"] = slug
        letters.append(meta)
        sign = ""
        if meta.get("sign"):
            sign = f'<aside class="do"><h2>Sign the letter</h2><p>Add your name to this letter. We deliver it to the Mayor\'s office with the number of New Yorkers who signed.</p><a class="btn" href="{html.escape(meta["sign"])}">Sign the letter</a></aside>'
        date = datetime.date.fromisoformat(meta.get("date", "2026-01-01")).strftime("%B %-d, %Y")
        head = f'<p class="eyebrow">{html.escape(meta.get("topics", "Letter"))} · {date}</p><h1>{html.escape(meta.get("title", slug))}</h1>'
        if meta.get("image"):
            cap = f'<figcaption>{html.escape(meta["credit"])}</figcaption>' if meta.get("credit") else ""
            head += f'<figure class="letter-photo"><img src="../{meta["image"]}" alt="{html.escape(meta.get("alt", ""))}">{cap}</figure>'
        iso = meta.get("date", "2026-01-01")
        extra = (f'<meta property="article:published_time" content="{iso}">\n<meta name="author" content="{AUTHOR}">')
        ld = {"@context": "https://schema.org", "@type": "Article", "headline": meta.get("title", slug),
              "description": meta.get("summary", ""), "datePublished": iso, "dateModified": iso,
              "url": f"{BASE}letters/{slug}.html", "mainEntityOfPage": f"{BASE}letters/{slug}.html",
              "image": BASE + (meta.get("image") or DEFAULT_IMAGE), "inLanguage": "en",
              "articleSection": meta.get("topics", ""), "keywords": meta.get("topics", ""),
              "about": [{"@type": "Place", "name": "New York City"}, {"@type": "Person", "name": "Zohran Mamdani"}],
              "author": {"@type": "Person", "name": AUTHOR, "url": f"{BASE}about.html"}, "publisher": PUBLISHER}
        out = page(meta.get("title", slug), f'<article class="letter">{head}{body}{sign}</article>', f"letters/{slug}.html",
                   meta.get("summary", ""), extra_head=extra, image=meta.get("image", ""), og_type="article", ld=ld)
        (ROOT / "letters" / f"{slug}.html").write_text(out)
    letters.sort(key=lambda m: (m.get("date", ""), int(m.get("order", "0") or 0)), reverse=True)

    if letters:
        items = "".join(
            f'<article class="card"><p class="eyebrow">{html.escape(m.get("topics", ""))} · {datetime.date.fromisoformat(m["date"]).strftime("%b %-d, %Y")}</p>'
            f'<h2><a href="{m["slug"]}.html">{html.escape(m.get("title", ""))}</a></h2><p>{html.escape(m.get("summary", ""))}</p></article>' for m in letters)
        listing = f'<div class="grid">{items}</div>'
        latest = letters[0]
        latest_html = (f'<p class="eyebrow">This week\'s letter</p><h2><a href="letters/{latest["slug"]}.html">{html.escape(latest.get("title", ""))}</a></h2>'
                       f'<p>{html.escape(latest.get("summary", ""))}</p><a class="btn" href="letters/{latest["slug"]}.html">Read the letter</a>')
    else:
        listing = f'<div class="card empty"><h2>The first letter is on its way</h2><p>Subscribe to get it in your inbox the day it goes out.</p><a class="btn" href="{SUBSTACK}/subscribe">Subscribe</a></div>'
        latest_html = f'<p class="eyebrow">This week\'s letter</p><h2>The first letter is on its way</h2><p>Every week, one letter to the Mayor on one issue that shapes life in New York: what the problem is, what the data says, and what you can do about it.</p><a class="btn" href="{SUBSTACK}/subscribe">Get it by email</a>'
    (ROOT / "letters" / "index.html").write_text(page("Letters", f'<p class="eyebrow">Letters</p><h1>Letters to the Mayor</h1><p class="lede">One letter a week, one issue at a time. Each one ends with what you can do.</p>{listing}', "letters/index.html"))

    for f in sorted((ROOT / "content" / "pages").glob("*.html")):
        meta, body = meta_block(f.read_text())
        body = body.replace("{{latest_letter}}", latest_html).replace("{{substack}}", SUBSTACK)
        scripts = '<script src="{rel}assets/scorecard.js" defer></script>' if meta.get("scorecard") == "yes" else ""
        if meta.get("reps") == "yes":
            scripts += '<script src="{rel}assets/reps.js" defer></script>'
        name = f.stem + ".html"
        ld = None
        if f.stem == "index":
            ld = {"@context": "https://schema.org", "@graph": [
                dict(PUBLISHER, **{"@id": BASE + "#org", "description": meta.get("description", TAGLINE),
                                   "founder": {"@type": "Person", "name": AUTHOR}}),
                {"@type": "WebSite", "name": SITE, "url": BASE, "publisher": {"@id": BASE + "#org"}, "inLanguage": "en"}]}
        (ROOT / name).write_text(page(meta.get("title", SITE), body, name, meta.get("description", ""), scripts=scripts, ld=ld))

    base = BASE
    newest = letters[0]["date"] if letters else datetime.date.today().isoformat()
    urls = [("", newest)] + [(f.stem + ".html", None) for f in sorted((ROOT / "content" / "pages").glob("*.html")) if f.stem != "index"]
    urls += [("letters/index.html", newest)] + [(f'letters/{m["slug"]}.html', m.get("date")) for m in letters]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{base}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls) + "</urlset>\n")
    (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {base}sitemap.xml\n")

    # RSS feed of letters, for feed readers and aggregators.
    def rfc822(d):
        return datetime.datetime.combine(datetime.date.fromisoformat(d), datetime.time(12)).strftime("%a, %d %b %Y %H:%M:%S -0500")
    items = "".join(
        f"<item><title>{html.escape(m.get('title', ''))}</title><link>{base}letters/{m['slug']}.html</link>"
        f"<guid>{base}letters/{m['slug']}.html</guid><pubDate>{rfc822(m['date'])}</pubDate>"
        f"<description>{html.escape(m.get('summary', ''))}</description></item>\n" for m in letters)
    (ROOT / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel>\n<title>{SITE}</title><link>{base}</link>'
        f"<description>{html.escape(TAGLINE)}</description><language>en-us</language>\n{items}</channel></rss>\n")

    # llms.txt: a plain-language map of the site for AI assistants and answer engines.
    lines = [f"# {SITE}", "",
             f"> Independent, data-driven letters to New York City Mayor Zohran Mamdani, written by {AUTHOR}, grading City Hall on housing, schools, "
             "public safety and transit, plus a monthly scorecard built from public data. Not affiliated with the Mayor, his campaign or City Hall. "
             "Every figure cites its public source.", "",
             "## Letters (newest first)", ""]
    lines += [f"- [{m.get('title', '')}]({base}letters/{m['slug']}.html) ({m.get('date', '')}; {m.get('topics', '')}): {m.get('summary', '')}" for m in letters]
    lines += ["", "## About the project", "",
              f"- [Our agenda]({base}agenda.html): what Dear Mamdani is asking City Hall for",
              f"- [Scorecard]({base}scorecard.html): monthly measures of rents, jobs, safety, transit, schools and lawsuit costs; data in {base}data/scorecard.json",
              f"- [About]({base}about.html): who runs the project, methods and corrections",
              f"- [Take action]({base}take-action.html): petitions, hearings and how to reach your representatives", "",
              "## Elsewhere", "", f"- [Newsletter on Substack]({SUBSTACK})", "- [X: @dearmamdani](https://x.com/dearmamdani)", ""]
    (ROOT / "llms.txt").write_text("\n".join(lines))
    print("built", len(letters), "letters")

if __name__ == "__main__":
    build()
