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
import html, json, pathlib, re, datetime, subprocess

PREVIEW = False
SITE = "Dear Mamdani"
TAGLINE = "Weekly letters and a monthly scorecard from New Yorkers"
SUBSTACK = "https://dearmamdani.substack.com"
PERSONAL = "https://wethemiddle.substack.com"
ROOT = pathlib.Path(__file__).parent
BASE = "https://dearmamdani.nyc/"
AUTHOR = "Anya Levitov"
X_HANDLE = "@dearmamdani"
DEFAULT_IMAGE = "assets/social/og-default.png"  # 1200x630 share card
LOGO = "assets/photos/wordmark.png"
PERSON = {"@type": "Person", "@id": "https://dearmamdani.nyc/about.html#anya", "name": "Anya Levitov",
          "url": "https://dearmamdani.nyc/about.html", "jobTitle": "Founder, Dear Mamdani",
          "description": "New York real estate professional for more than 20 years; writes Dear Mamdani.",
          "sameAs": ["https://x.com/dearmamdani", "https://dearmamdani.substack.com", "https://wethemiddle.substack.com"]}

def modified(path, fallback=None):
    """Last commit date (YYYY-MM-DD) of a source file, for dateModified and sitemap lastmod."""
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)], cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        out = ""
    return max(filter(None, [out, fallback]), default=None)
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
             "logo": {"@type": "ImageObject", "url": BASE + LOGO},
             "sameAs": [SUBSTACK, "https://x.com/dearmamdani", "https://www.facebook.com/dearmamdani", "https://www.instagram.com/dearmamdani/"]}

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
    card = "summary_large_image"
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
<link rel="icon" href="{rel}assets/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel}assets/apple-touch-icon.png">
<meta name="theme-color" content="#1d2f9a">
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
  <span><a href="{rel}about.html#corrections">Corrections</a> · <a href="{SUBSTACK}">Dear Mamdani on Substack</a> · Follow on <a href="https://x.com/dearmamdani">X</a>, <a href="https://www.facebook.com/dearmamdani">Facebook</a> and <a href="https://www.instagram.com/dearmamdani/">Instagram</a> · Also by Anya: <a href="{PERSONAL}">We, the Middle</a></span>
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
              "description": meta.get("summary", ""), "datePublished": iso, "dateModified": modified(f, iso),
              "url": f"{BASE}letters/{slug}.html", "mainEntityOfPage": f"{BASE}letters/{slug}.html",
              "image": BASE + (meta.get("image") or DEFAULT_IMAGE), "inLanguage": "en",
              "articleSection": meta.get("topics", ""), "keywords": meta.get("topics", ""),
              "about": [{"@type": "Place", "name": "New York City"}, {"@type": "Person", "name": "Zohran Mamdani"}],
              "author": PERSON, "publisher": PUBLISHER}
        crumbs = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": SITE, "item": BASE},
            {"@type": "ListItem", "position": 2, "name": "Letters", "item": BASE + "letters/index.html"},
            {"@type": "ListItem", "position": 3, "name": meta.get("title", slug), "item": f"{BASE}letters/{slug}.html"}]}
        ld = {"@context": "https://schema.org", "@graph": [{k: v for k, v in ld.items() if k != "@context"}, crumbs]}
        meta["body"] = body
        meta["modified"] = modified(f, iso)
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
    (ROOT / "letters" / "index.html").write_text(page("Letters", f'<p class="eyebrow">Letters</p><h1>Letters to the Mayor</h1><p class="lede">One letter a week, one issue at a time. Each one ends with what you can do.</p>{listing}', "letters/index.html",
        "Every Dear Mamdani letter to NYC Mayor Zohran Mamdani: housing, schools, public safety, transit and small business, each with public data and what you can do.",
        ld={"@context": "https://schema.org", "@type": "CollectionPage", "name": "Letters to the Mayor", "url": BASE + "letters/index.html",
            "isPartOf": {"@type": "WebSite", "name": SITE, "url": BASE},
            "mainEntity": {"@type": "ItemList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "url": f'{BASE}letters/{m["slug"]}.html', "name": m.get("title", "")} for i, m in enumerate(letters)]}}))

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
        elif f.stem == "about":
            ld = {"@context": "https://schema.org", "@graph": [
                {"@type": "AboutPage", "name": meta.get("title", "About"), "url": BASE + name, "about": {"@id": PERSON["@id"]}},
                dict(PERSON, worksFor=PUBLISHER)]}
        elif f.stem == "scorecard":
            ld = {"@context": "https://schema.org", "@type": "Dataset", "name": "Dear Mamdani scorecard: how New York City is doing",
                  "description": meta.get("description", "") or "Monthly measures of rents, jobs, public safety, transit, schools and lawsuit costs in New York City, from public data.",
                  "url": BASE + name, "creator": PERSON, "publisher": PUBLISHER, "isAccessibleForFree": True,
                  "spatialCoverage": {"@type": "Place", "name": "New York City"}, "dateModified": modified(ROOT / "data" / "scorecard.json"),
                  "distribution": [{"@type": "DataDownload", "encodingFormat": "application/json", "contentUrl": BASE + "data/scorecard.json"}]}
        (ROOT / name).write_text(page(meta.get("title", SITE), body, name, meta.get("description", ""), scripts=scripts, ld=ld))

    base = BASE
    newest = letters[0]["date"] if letters else datetime.date.today().isoformat()
    urls = [("", newest)] + [(f.stem + ".html", modified(f)) for f in sorted((ROOT / "content" / "pages").glob("*.html")) if f.stem != "index"]
    urls += [("letters/index.html", newest)] + [(f'letters/{m["slug"]}.html', m.get("modified") or m.get("date")) for m in letters]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{base}{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>\n" for u, d in urls) + "</urlset>\n")
    # Welcome search engines and AI assistants alike; the letters are meant to be read and quoted.
    bots = ["Googlebot", "Bingbot", "GPTBot", "OAI-SearchBot", "ChatGPT-User", "ClaudeBot", "Claude-SearchBot", "Claude-User",
            "PerplexityBot", "Perplexity-User", "Google-Extended", "Applebot", "Applebot-Extended", "CCBot", "DuckAssistBot", "Meta-ExternalAgent"]
    (ROOT / "robots.txt").write_text("".join(f"User-agent: {b}\n" for b in bots) + "Allow: /\n\nUser-agent: *\nAllow: /\n\n"
        f"Sitemap: {base}sitemap.xml\n")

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
              "## Elsewhere", "", f"- [Newsletter on Substack]({SUBSTACK})", "- [X: @dearmamdani](https://x.com/dearmamdani)", "- [Facebook: facebook.com/dearmamdani](https://www.facebook.com/dearmamdani)", "- [Instagram: @dearmamdani](https://www.instagram.com/dearmamdani/)", ""]
    i = lines.index("## About the project")
    lines[i:i] = [f"Full text of every letter, with sources: {base}llms-full.txt", ""]
    (ROOT / "llms.txt").write_text("\n".join(lines))

    # llms-full.txt: every letter as plain text, so assistants can quote it accurately with its sources.
    def plain(fragment):
        t = re.sub(r"<a [^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>", lambda m: f"{m.group(2)} ({m.group(1)})", fragment, flags=re.S)
        t = re.sub(r"<h2[^>]*>(.*?)</h2>", r"\n## \1\n", t, flags=re.S)
        t = re.sub(r"<li[^>]*>", "- ", t)
        t = re.sub(r"</(p|li|h3|blockquote|figcaption)>", "\n", t)
        t = re.sub(r"<br\s*/?>", "\n", t)
        t = html.unescape(re.sub(r"<[^>]+>", "", t))
        return re.sub(r"\n{3,}", "\n\n", "\n".join(l.strip() for l in t.splitlines())).strip()
    full = [f"# {SITE}: full text of letters", "", lines[2], "", f"Author: {AUTHOR}. Site: {base}. Quote freely with a link to the letter.", ""]
    for m in letters:
        full += ["", "---", "", f"# {m.get('title', '')}", "", f"URL: {base}letters/{m['slug']}.html",
                 f"Published: {m.get('date', '')}. Topics: {m.get('topics', '')}.", f"Summary: {m.get('summary', '')}", "", plain(m["body"])]
    (ROOT / "llms-full.txt").write_text("\n".join(full) + "\n")

    # 404 page (GitHub Pages serves 404.html for missing URLs).
    nf = page("Page not found", '<p class="eyebrow">404</p><h1>That page isn\'t here</h1><p class="lede">It may have moved. '
              'Start from the <a href="/letters/index.html">letters</a> or the <a href="/">home page</a>.</p>', "404.html", "Page not found.")
    (ROOT / "404.html").write_text(re.sub(r'<link rel="canonical"[^>]*>\n', "", nf).replace('<meta name="description"', '<meta name="robots" content="noindex">\n<meta name="description"', 1)
                                     .replace('href="index.html"', 'href="/index.html"').replace('href="assets/', 'href="/assets/')
                                     .replace('href="agenda', 'href="/agenda').replace('href="letters/', 'href="/letters/').replace('href="scorecard', 'href="/scorecard')
                                     .replace('href="take-action', 'href="/take-action').replace('href="get-in-touch', 'href="/get-in-touch').replace('href="about', 'href="/about'))
    print("built", len(letters), "letters")

INDEXNOW_KEY = "23bca04f6a12bfe6c9d5e24c918b9c9b"

def indexnow():
    """Ping IndexNow (Bing, Yandex, Seznam, Naver) with every URL in the sitemap. Run after the site is live."""
    import urllib.request
    urls = re.findall(r"<loc>([^<]+)</loc>", (ROOT / "sitemap.xml").read_text())
    data = json.dumps({"host": "dearmamdani.nyc", "key": INDEXNOW_KEY, "keyLocation": f"{BASE}{INDEXNOW_KEY}.txt", "urlList": urls}).encode()
    req = urllib.request.Request("https://api.indexnow.org/indexnow", data=data, headers={"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(req, timeout=20) as r:
        print("IndexNow:", r.status, len(urls), "URLs")

if __name__ == "__main__":
    import sys
    build()
    if "--indexnow" in sys.argv:
        indexnow()
