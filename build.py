#!/usr/bin/env python3
"""Limiter Sim Racing: site build script.

Turns simple text files into real web pages:

    content/news/2026-12-07-my-story.md     ->  news/my-story/index.html       (+ news.html)
    content/results/2027-03-07-daytona.md   ->  results/daytona/index.html     (+ results.html)

It also rebuilds news.js, results.js, limiter-2027-schedule.ics (the add-to-calendar file),
sitemap.xml and robots.txt.

Usage:  python3 build.py        (needs Python 3.8+, nothing to install)
"""
import glob, html, json, os, re, shutil
from datetime import date, datetime, timezone

ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
SITE_URL = "https://limiter-sim-racing.github.io"
SITE_NAME = "Limiter Sim Racing"
DEFAULT_IMAGE = "assets/logo.png"


def read(path):
    with open(os.path.join(ROOT_DIR, path), encoding="utf-8") as f:
        return f.read()


def write(path, text):
    full = os.path.join(ROOT_DIR, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8", newline="") as f:
        f.write(text)


def esc(t):
    return html.escape(t, quote=True)


def long_date(d):
    return f"{d:%B} {d.day}, {d.year}"


def is_external(u):
    return re.match(r"^(https?:)?//", u) is not None


def fix_url(u, root):
    """Make a path from the content files work from the page's own depth."""
    u = u.strip().replace('"', "%22")
    low = u.lower()
    if low.startswith(("javascript:", "data:", "vbscript:")):
        return "#"
    if is_external(u) or low.startswith(("mailto:", "tel:", "#", "/")):
        return u
    return root + u


# ---------- tiny markdown ----------
def inline(text, root):
    t = html.escape(text, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)", r"<em>\1</em>", t)

    def link(m):
        url = fix_url(m.group(2), root)
        extra = ' target="_blank" rel="noopener"' if is_external(url) else ""
        return f'<a href="{url}"{extra}>{m.group(1)}</a>'

    return re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, t)


def video_block(url):
    """[video: URL] for YouTube and TikTok links. Anything else becomes a plain button."""
    u = url.strip()
    m = (re.match(r"^https://(?:www\.)?youtube\.com/watch\?v=([\w-]{6,20})", u)
         or re.match(r"^https://youtu\.be/([\w-]{6,20})", u)
         or re.match(r"^https://(?:www\.)?youtube\.com/shorts/([\w-]{6,20})", u))
    if m:
        return (f'<div class="video"><iframe src="https://www.youtube-nocookie.com/embed/{m.group(1)}" title="Video" '
                'loading="lazy" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>')
    m = re.match(r"^https://(?:www\.)?tiktok\.com/@([\w.]+)/video/(\d+)", u)
    if m:
        return (f'<blockquote class="tiktok-embed" cite="{esc(u)}" data-video-id="{m.group(2)}" '
                f'style="max-width:605px;min-width:325px;"><section><a href="{esc(u)}" target="_blank" rel="noopener">'
                'Watch on TikTok</a></section></blockquote>')
    if is_external(u):
        return f'<div class="btn-row"><a class="btn" href="{esc(u)}" target="_blank" rel="noopener">Watch the video</a></div>'
    return ""


def render_body(md, root):
    out = []
    for blk in re.split(r"\n\s*\n", md.strip()):
        lines = [l.rstrip() for l in blk.strip().split("\n") if l.strip()]
        if not lines:
            continue
        if lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:], root)}</h2>")
        elif len(lines) == 1 and re.fullmatch(r"\[video:\s*(\S+?)\]", lines[0]):
            out.append(video_block(re.fullmatch(r"\[video:\s*(\S+?)\]", lines[0]).group(1)))
        elif all(l.startswith("- ") for l in lines):
            items = "".join(f"<li>{inline(l[2:], root)}</li>" for l in lines)
            out.append(f"<ul>{items}</ul>")
        elif all(l.startswith(">") for l in lines):
            q = [l[1:].strip() for l in lines]
            cite = ""
            if q and re.match(r"^(—|--)\s*", q[-1]):
                cite = re.sub(r"^(—|--)\s*", "", q.pop())
            quote = inline(" ".join(q), root)
            c = f"<cite>{inline(cite, root)}</cite>" if cite else ""
            out.append(f"<blockquote><p>{quote}</p>{c}</blockquote>")
        elif re.fullmatch(r'!\[(.*?)\]\((\S+?)(?: "(.*)")?\)', blk.strip()):
            m = re.fullmatch(r'!\[(.*?)\]\((\S+?)(?: "(.*)")?\)', blk.strip())
            cap = f"<figcaption>{esc(m.group(3))}</figcaption>" if m.group(3) else ""
            out.append(f'<figure><img src="{fix_url(m.group(2), root)}" alt="{esc(m.group(1))}" loading="lazy">{cap}</figure>')
        elif all(re.fullmatch(r"\[button:\s*(.+?)\]\((\S+?)\)", l) for l in lines):
            btns = []
            for l in lines:
                m = re.fullmatch(r"\[button:\s*(.+?)\]\((\S+?)\)", l)
                url = fix_url(m.group(2), root)
                extra = ' target="_blank" rel="noopener"' if is_external(url) else ""
                btns.append(f'<a class="btn" href="{url}"{extra}>{esc(m.group(1))}</a>')
            out.append(f'<div class="btn-row">{"".join(btns)}</div>')
        else:
            out.append(f"<p>{inline(' '.join(lines), root)}</p>")
    body = "\n".join(out)
    if "tiktok-embed" in body:
        body += '\n<script async src="https://www.tiktok.com/embed.js"></script>'
    return body


def parse_file(path, require=("title", "date")):
    raw = open(path, encoding="utf-8").read().replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n?(.*)$", raw, re.S)
    if not m:
        raise SystemExit(f"{path}: missing the --- front matter block at the top")
    meta = {}
    for line in m.group(1).split("\n"):
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip().strip('"').strip("'")
    stem = os.path.splitext(os.path.basename(path))[0]
    dm = re.match(r"^(\d{4}-\d{2}-\d{2})-(.+)$", stem)
    if "date" not in meta and dm:
        meta["date"] = dm.group(1)
    if "slug" not in meta:
        meta["slug"] = dm.group(2) if dm else stem
    for req in require:
        if req not in meta:
            raise SystemExit(f"{path}: missing '{req}' in the front matter")
    meta["slug"] = re.sub(r"[^a-z0-9-]+", "-", meta["slug"].lower()).strip("-")
    meta["_date"] = date.fromisoformat(meta["date"])
    meta["category"] = meta.get("category", "News")
    meta["body"] = m.group(2)
    return meta


def abs_image(img):
    img = img or DEFAULT_IMAGE
    return img if is_external(img) else f"{SITE_URL}/{img.lstrip('/')}"


def fill(tpl, mapping):
    for k, v in mapping.items():
        tpl = tpl.replace(k, v)
    return tpl


def head_extra(url, s, desc, kind="article"):
    ld = {
        "@context": "https://schema.org", "@type": "NewsArticle",
        "headline": s["title"], "datePublished": s["date"],
        "image": [abs_image(s.get("image"))], "description": desc, "mainEntityOfPage": url,
        "publisher": {"@type": "Organization", "name": SITE_NAME,
                      "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/assets/logo.png"}},
    }
    return "\n".join([
        f'<link rel="canonical" href="{url}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:type" content="{kind}">',
        f'<meta property="article:published_time" content="{s["date"]}">',
        '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>",
    ])


def pn_links(items, i, root, folder):
    out = ""
    if i > 0:
        n = items[i - 1]
        out += f'<a class="pn-link" href="{root}{folder}/{n["slug"]}/"><small>Newer</small><span>{esc(n["title"])}</span></a>'
    if i < len(items) - 1:
        o = items[i + 1]
        out += f'<a class="pn-link" href="{root}{folder}/{o["slug"]}/"><small>Older</small><span>{esc(o["title"])}</span></a>'
    return out


def card(s, folder, cat_label=None):
    thumb = (f'<div class="thumb"><img src="{esc(s["image"])}" alt="{esc(s.get("imageAlt", ""))}" loading="lazy"></div>'
             if s.get("image") else '<div class="thumb noimg"></div>')
    ex = f'<p class="ex">{esc(s["excerpt"])}</p>' if s.get("excerpt") else ""
    cat = cat_label or s["category"]
    return (f'<a class="news-card" data-cat="{esc(cat)}" href="{folder}/{s["slug"]}/">{thumb}'
            f'<div class="news-body"><p class="news-meta"><span class="cat">{esc(cat)}</span>'
            f'<time datetime="{s["date"]}">{long_date(s["_date"])}</time></p><h2>{esc(s["title"])}</h2>{ex}</div></a>')


# ---------- calendar file ----------
def ics_text(t):
    return t.replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")


def build_ics():
    from datetime import timedelta
    txt = read("season.js")
    ev_part, _, sp_part = txt.partition("specials")
    events = [(d, n) for d, n, rest in re.findall(r'date:\s*"(\d{4}-\d{2}-\d{2})",\s*name:\s*"([^"]+)"([^}]*)\}', ev_part)
              if "off: true" not in rest]
    specials = re.findall(r'date:\s*"(\d{4}-\d{2}-\d{2})",\s*end:\s*"(\d{4}-\d{2}-\d{2})",\s*name:\s*"([^"]+)"', sp_part)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Limiter Sim Racing//2027 Schedule//EN", "CALSCALE:GREGORIAN",
             "X-WR-CALNAME:Limiter Sim Racing 2027"]

    def vevent(d0, d1, name, desc):
        start = date.fromisoformat(d0)
        end = date.fromisoformat(d1) + timedelta(days=1)
        slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
        return ["BEGIN:VEVENT", f"UID:{d0}-{slug}@limiter-sim-racing.github.io", f"DTSTAMP:{stamp}",
                f"DTSTART;VALUE=DATE:{start:%Y%m%d}", f"DTEND;VALUE=DATE:{end:%Y%m%d}",
                f"SUMMARY:{ics_text(name)}", f"DESCRIPTION:{ics_text(desc)}", f"URL:{SITE_URL}/nascar.html", "END:VEVENT"]

    for d, n in events:
        lines += vevent(d, d, f"e-NASCAR Cup: {n}", f"2027 e-NASCAR Cup Series Championship. Follow Limiter Sim Racing: {SITE_URL}")
    for d0, d1, n in specials:
        lines += vevent(d0, d1, f"Limiter: {n}", f"Limiter Sim Racing at the {n}. Follow along: {SITE_URL}")
    lines.append("END:VCALENDAR")
    write("limiter-2027-schedule.ics", "\r\n".join(lines) + "\r\n")
    return len(events) + len(specials)


def main():
    # ---------------- news ----------------
    stories = [parse_file(p) for p in glob.glob(os.path.join(ROOT_DIR, "content", "news", "*.md"))]
    stories.sort(key=lambda s: (s["_date"], s["slug"]), reverse=True)
    if len({s["slug"] for s in stories}) != len(stories):
        raise SystemExit("Two news stories share the same slug. Rename one of the files.")
    shutil.rmtree(os.path.join(ROOT_DIR, "news"), ignore_errors=True)
    art_tpl = read("templates/article.html")
    for i, s in enumerate(stories):
        root = "../../"
        url = f"{SITE_URL}/news/{s['slug']}/"
        desc = s.get("excerpt") or s["title"]
        hero = (f'<figure class="art-hero"><img src="{fix_url(s["image"], root)}" alt="{esc(s.get("imageAlt", ""))}"></figure>'
                if s.get("image") else "")
        write(f"news/{s['slug']}/index.html", fill(art_tpl, {
            "{{TITLE}}": esc(f"{s['title']} | {SITE_NAME}"), "{{DESC}}": esc(desc),
            "{{OG_IMAGE}}": esc(abs_image(s.get("image"))), "{{HEAD_EXTRA}}": head_extra(url, s, desc),
            "{{CATEGORY}}": esc(s["category"]), "{{DATE_ISO}}": s["date"], "{{DATE}}": long_date(s["_date"]),
            "{{HEADLINE}}": esc(s["title"]),
            "{{EXCERPT_HTML}}": f'<p class="lead">{esc(s["excerpt"])}</p>' if s.get("excerpt") else "",
            "{{HERO_HTML}}": hero, "{{BODY}}": render_body(s["body"], root),
            "{{PREVNEXT}}": pn_links(stories, i, root, "news"), "{{ROOT}}": root}))

    cats = []
    for s in stories:
        if s["category"] not in cats:
            cats.append(s["category"])
    chips = ""
    if len(cats) > 1:
        btns = ['<button type="button" data-cat="All" aria-pressed="true">All</button>'] + [
            f'<button type="button" data-cat="{esc(c)}" aria-pressed="false">{esc(c)}</button>' for c in cats]
        chips = '<div class="chips" id="chips" role="group" aria-label="Filter by category">' + "".join(btns) + "</div>"
    write("news.html", fill(read("templates/news.html"), {
        "{{TITLE}}": f"News | {SITE_NAME}", "{{DESC}}": "Headlines, announcements and team updates from Limiter Sim Racing.",
        "{{CHIPS}}": chips, "{{CARDS}}": "\n".join(card(s, "news") for s in stories)}))
    data = [{"slug": s["slug"], "title": s["title"], "date": s["date"], "category": s["category"],
             "excerpt": s.get("excerpt", ""), "image": s.get("image", ""), "imageAlt": s.get("imageAlt", ""),
             "url": f"news/{s['slug']}/"} for s in stories]
    write("news.js", "/* GENERATED by build.py. Do not edit. Edit the files in content/news/ instead. */\n"
          "window.NEWS = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")

    # ---------------- results ----------------
    results = [parse_file(p, require=("race", "date")) for p in glob.glob(os.path.join(ROOT_DIR, "content", "results", "*.md"))]
    for r in results:
        r.setdefault("title", f"{r['race']} results")
        r["category"] = "Race result"
    results.sort(key=lambda s: (s["_date"], s["slug"]), reverse=True)
    if len({s["slug"] for s in results}) != len(results):
        raise SystemExit("Two results share the same slug. Rename one of the files.")
    shutil.rmtree(os.path.join(ROOT_DIR, "results"), ignore_errors=True)
    res_tpl = read("templates/result.html")
    lookup = {}
    for i, s in enumerate(results):
        root = "../../"
        url = f"{SITE_URL}/results/{s['slug']}/"
        desc = s.get("excerpt") or f"{s['race']} results for Limiter Sim Racing."
        tiles = []
        for key, label, pre in (("start", "Start", "P"), ("finish", "Finish", "P"), ("laps_led", "Laps led", ""), ("incidents", "Incidents", "")):
            if s.get(key):
                tiles.append(f"<div><dt>{label}</dt><dd>{pre}{esc(s[key])}</dd></div>")
        hero = (f'<figure class="art-hero"><img src="{fix_url(s["image"], root)}" alt="{esc(s.get("imageAlt", ""))}"></figure>'
                if s.get("image") else "")
        write(f"results/{s['slug']}/index.html", fill(res_tpl, {
            "{{TITLE}}": esc(f"{s['title']} | {SITE_NAME}"), "{{DESC}}": esc(desc),
            "{{OG_IMAGE}}": esc(abs_image(s.get("image"))), "{{HEAD_EXTRA}}": head_extra(url, s, desc),
            "{{DATE_ISO}}": s["date"], "{{DATE}}": long_date(s["_date"]), "{{HEADLINE}}": esc(s["title"]),
            "{{EXCERPT_HTML}}": f'<p class="lead">{esc(s["excerpt"])}</p>' if s.get("excerpt") else "",
            "{{TILES}}": f'<dl class="tiles result-tiles">{"".join(tiles)}</dl>' if tiles else "",
            "{{HERO_HTML}}": hero, "{{BODY}}": render_body(s["body"], root),
            "{{PREVNEXT}}": pn_links(results, i, root, "results"), "{{ROOT}}": root}))
        entry = {"slug": s["slug"], "url": f"results/{s['slug']}/"}
        for k in ("start", "finish"):
            if str(s.get(k, "")).isdigit():
                entry[k] = int(s[k])
        lookup[f"{s['date']}|{s['race']}"] = entry
    cards = "\n".join(card(s, "results") for s in results)
    empty = "" if results else '<p class="empty">Race results appear here after each race.</p>'
    write("results.html", fill(read("templates/results.html"), {
        "{{TITLE}}": f"Results | {SITE_NAME}", "{{DESC}}": "Race-by-race results for Limiter Sim Racing.",
        "{{CARDS}}": f'<div class="news-grid">{cards}</div>' if results else "", "{{EMPTY}}": empty}))
    write("results.js", "/* GENERATED by build.py. Do not edit. Edit the files in content/results/ instead. */\n"
          "window.RESULTS = " + json.dumps(lookup, indent=2, ensure_ascii=False) + ";\n")

    # ---------------- calendar file ----------------
    n_events = build_ics()

    # ---------------- sitemap + robots ----------------
    urls = []
    for p in sorted(glob.glob(os.path.join(ROOT_DIR, "*.html"))):
        name = os.path.basename(p)
        if name == "404.html":
            continue
        urls.append((f"{SITE_URL}/" if name == "index.html" else f"{SITE_URL}/{name}", None))
    for s in stories:
        urls.append((f"{SITE_URL}/news/{s['slug']}/", s["date"]))
    for s in results:
        urls.append((f"{SITE_URL}/results/{s['slug']}/", s["date"]))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        xml.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>")
    xml.append("</urlset>")
    write("sitemap.xml", "\n".join(xml) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {len(stories)} news page(s), {len(results)} result page(s), {n_events} calendar events, news.html, results.html, sitemap.xml")


if __name__ == "__main__":
    main()
