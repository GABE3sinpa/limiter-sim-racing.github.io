#!/usr/bin/env python3
"""Limiter Sim Racing: news build script.

Turns the stories in content/news/*.md into real web pages, one per story:

    content/news/2026-12-07-my-story.md  ->  news/my-story/index.html

It also rebuilds news.html (the news list), news.js (the headline data used by
the home page and the headline bar), sitemap.xml and robots.txt.

Usage:  python3 build.py        (needs Python 3.8+, nothing to install)
"""
import glob, html, json, os, re, shutil
from datetime import date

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
    with open(full, "w", encoding="utf-8") as f:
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


def render_body(md, root):
    out = []
    for blk in re.split(r"\n\s*\n", md.strip()):
        lines = [l.rstrip() for l in blk.strip().split("\n") if l.strip()]
        if not lines:
            continue
        if lines[0].startswith("## "):
            out.append(f"<h2>{inline(lines[0][3:], root)}</h2>")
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
    return "\n".join(out)


def parse_story(path):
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
    for req in ("title", "date"):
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


def main():
    stories = [parse_story(p) for p in glob.glob(os.path.join(ROOT_DIR, "content", "news", "*.md"))]
    stories.sort(key=lambda s: (s["_date"], s["slug"]), reverse=True)
    slugs = [s["slug"] for s in stories]
    if len(slugs) != len(set(slugs)):
        raise SystemExit("Two stories share the same slug. Rename one of the files.")

    # fresh output
    shutil.rmtree(os.path.join(ROOT_DIR, "news"), ignore_errors=True)

    art_tpl = read("templates/article.html")
    for i, s in enumerate(stories):
        root = "../../"
        url = f"{SITE_URL}/news/{s['slug']}/"
        desc = s.get("excerpt") or s["title"]
        ld = {
            "@context": "https://schema.org", "@type": "NewsArticle",
            "headline": s["title"], "datePublished": s["date"],
            "image": [abs_image(s.get("image"))], "description": desc,
            "mainEntityOfPage": url,
            "publisher": {"@type": "Organization", "name": SITE_NAME,
                          "logo": {"@type": "ImageObject", "url": f"{SITE_URL}/assets/logo.png"}},
        }
        head_extra = "\n".join([
            f'<link rel="canonical" href="{url}">',
            f'<meta property="og:url" content="{url}">',
            '<meta property="og:type" content="article">',
            f'<meta property="article:published_time" content="{s["date"]}">',
            '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>",
        ])
        hero = (f'<figure class="art-hero"><img src="{fix_url(s["image"], root)}" alt="{esc(s.get("imageAlt", ""))}"></figure>'
                if s.get("image") else "")
        excerpt = f'<p class="lead">{esc(s["excerpt"])}</p>' if s.get("excerpt") else ""
        pn = ""
        if i > 0:
            n = stories[i - 1]
            pn += f'<a class="pn-link" href="{root}news/{n["slug"]}/"><small>Newer</small><span>{esc(n["title"])}</span></a>'
        if i < len(stories) - 1:
            o = stories[i + 1]
            pn += f'<a class="pn-link" href="{root}news/{o["slug"]}/"><small>Older</small><span>{esc(o["title"])}</span></a>'
        page = art_tpl
        for key, val in {
            "{{TITLE}}": esc(f"{s['title']} | {SITE_NAME}"),
            "{{DESC}}": esc(desc),
            "{{OG_IMAGE}}": esc(abs_image(s.get("image"))),
            "{{HEAD_EXTRA}}": head_extra,
            "{{CATEGORY}}": esc(s["category"]),
            "{{DATE_ISO}}": s["date"],
            "{{DATE}}": long_date(s["_date"]),
            "{{HEADLINE}}": esc(s["title"]),
            "{{EXCERPT_HTML}}": excerpt,
            "{{HERO_HTML}}": hero,
            "{{BODY}}": render_body(s["body"], root),
            "{{PREVNEXT}}": pn,
            "{{ROOT}}": root,
        }.items():
            page = page.replace(key, val)
        write(f"news/{s['slug']}/index.html", page)

    # news list page
    cats = []
    for s in stories:
        if s["category"] not in cats:
            cats.append(s["category"])
    chips = ""
    if len(cats) > 1:
        btns = ['<button type="button" data-cat="All" aria-pressed="true">All</button>'] + [
            f'<button type="button" data-cat="{esc(c)}" aria-pressed="false">{esc(c)}</button>' for c in cats]
        chips = '<div class="chips" id="chips" role="group" aria-label="Filter by category">' + "".join(btns) + "</div>"
    cards = []
    for s in stories:
        thumb = (f'<div class="thumb"><img src="{esc(s["image"])}" alt="{esc(s.get("imageAlt", ""))}" loading="lazy"></div>'
                 if s.get("image") else '<div class="thumb noimg"></div>')
        ex = f'<p class="ex">{esc(s["excerpt"])}</p>' if s.get("excerpt") else ""
        cards.append(
            f'<a class="news-card" data-cat="{esc(s["category"])}" href="news/{s["slug"]}/">{thumb}'
            f'<div class="news-body"><p class="news-meta"><span class="cat">{esc(s["category"])}</span>'
            f'<time datetime="{s["date"]}">{long_date(s["_date"])}</time></p><h2>{esc(s["title"])}</h2>{ex}</div></a>')
    page = read("templates/news.html")
    page = page.replace("{{TITLE}}", f"News | {SITE_NAME}").replace(
        "{{DESC}}", "Headlines, announcements and team updates from Limiter Sim Racing.").replace(
        "{{CHIPS}}", chips).replace("{{CARDS}}", "\n".join(cards))
    write("news.html", page)

    # headline data for the home page and the headline bar
    data = [{"slug": s["slug"], "title": s["title"], "date": s["date"], "category": s["category"],
             "excerpt": s.get("excerpt", ""), "image": s.get("image", ""), "imageAlt": s.get("imageAlt", ""),
             "url": f"news/{s['slug']}/"} for s in stories]
    write("news.js", "/* GENERATED by build.py. Do not edit. Edit the files in content/news/ instead. */\n"
          "window.NEWS = " + json.dumps(data, indent=2, ensure_ascii=False) + ";\n")

    # sitemap + robots
    urls = []
    for p in sorted(glob.glob(os.path.join(ROOT_DIR, "*.html"))):
        name = os.path.basename(p)
        if name == "404.html":
            continue
        urls.append((f"{SITE_URL}/" if name == "index.html" else f"{SITE_URL}/{name}", None))
    for s in stories:
        urls.append((f"{SITE_URL}/news/{s['slug']}/", s["date"]))
    xml = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u, d in urls:
        xml.append(f"  <url><loc>{u}</loc>" + (f"<lastmod>{d}</lastmod>" if d else "") + "</url>")
    xml.append("</urlset>")
    write("sitemap.xml", "\n".join(xml) + "\n")
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {SITE_URL}/sitemap.xml\n")
    print(f"Built {len(stories)} story page(s), news.html, news.js, sitemap.xml")


if __name__ == "__main__":
    main()
