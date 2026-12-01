#!/usr/bin/env python3
"""Tiny static site builder for Reliance Tax BD. Pure Python 3, no dependencies.

    python3 build.py

Reads  src/config.json, src/templates/, src/pages/, src/posts/, src/static/
Writes public/   (this is the folder Render publishes)

Adding a blog post: copy any file in src/posts/, edit the header and body, run build.
"""
import json
import re
import shutil
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).parent
SRC = ROOT / "src"
OUT = ROOT / "public"

CONFIG = json.loads((SRC / "config.json").read_text(encoding="utf-8"))
TOKEN = re.compile(r"\{\{\s*(\w+)\s*\}\}")


def render(text, ctx, where=""):
    def sub(m):
        key = m.group(1)
        if key not in ctx:
            raise KeyError(f"Unknown placeholder {{{{{key}}}}} in {where}")
        return str(ctx[key])
    return TOKEN.sub(sub, text)


def parse(path):
    """Split 'key: value' header lines from body, separated by a line of ---."""
    raw = path.read_text(encoding="utf-8")
    head, sep, body = raw.partition("\n---\n")
    if not sep:
        raise ValueError(f"{path} is missing the header separator '---'")
    meta = {}
    for line in head.strip().splitlines():
        if ":" in line:
            k, v = line.split(":", 1)
            meta[k.strip()] = v.strip()
    return meta, body.strip()


def human_date(iso):
    d = datetime.strptime(iso, "%Y-%m-%d")
    return f"{d.day} {d.strftime('%b %Y')}"


def write(rel, html):
    target = OUT / rel
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html, encoding="utf-8")


def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    if (SRC / "static").exists():
        shutil.copytree(SRC / "static", OUT, dirs_exist_ok=True)

    base = (SRC / "templates" / "base.html").read_text(encoding="utf-8")
    post_tpl = (SRC / "templates" / "post.html").read_text(encoding="utf-8")
    site_url = CONFIG["site_url"].rstrip("/")

    # ---- posts ----
    posts = []
    for p in sorted((SRC / "posts").glob("*.html")):
        meta, body = parse(p)
        meta["slug"] = meta.get("slug") or p.stem
        meta["date_human"] = human_date(meta["date"])
        meta["body"] = body
        posts.append(meta)
    posts.sort(key=lambda m: m["date"], reverse=True)

    def card(m):
        return (
            f'<a class="card post-card" href="/blog/{m["slug"]}/">'
            f'<span class="tag">{m["category"]}</span>'
            f'<h3>{m["title"]}</h3><p>{m["excerpt"]}</p>'
            f'<span class="meta">{m["date_human"]} &middot; {m["read"]} min read</span></a>'
        )

    all_cards = "\n".join(card(m) for m in posts)
    latest_cards = "\n".join(card(m) for m in posts[:3])
    cats = sorted({m["category"] for m in posts})
    cat_chips = "".join(f'<span class="chip">{c}</span>' for c in cats)

    nav_keys = ["home", "services", "blog", "about", "contact"]

    def page_ctx(active):
        ctx = dict(CONFIG)
        for k in nav_keys:
            ctx[f"nav_{k}"] = 'class="active" aria-current="page"' if k == active else ""
        ctx["latest_posts"] = latest_cards
        ctx["all_posts"] = all_cards
        ctx["post_categories"] = cat_chips
        return ctx

    sitemap = []

    def emit(rel, title, description, body_html, active, canonical_path):
        ctx = page_ctx(active)
        ctx.update(
            title=title,
            description=description,
            canonical=f"{site_url}{canonical_path}",
            content=body_html,
        )
        write(rel, render(base, ctx, rel))

    # ---- pages ----
    for p in sorted((SRC / "pages").glob("*.html")):
        meta, body = parse(p)
        slug = meta["slug"]
        ctx = page_ctx(meta.get("nav", ""))
        body_html = render(body, ctx, str(p))
        if slug == "index":
            rel, path = "index.html", "/"
        elif slug == "404":
            rel, path = "404.html", "/404.html"
        else:
            rel, path = f"{slug}/index.html", f"/{slug}/"
        title = meta["title"]
        if slug != "index" and CONFIG["site_name"] not in title:
            title = f'{title} | {CONFIG["site_name"]}'
        emit(rel, title, meta["description"], body_html, meta.get("nav", ""), path)
        if slug != "404":
            sitemap.append((path, date.today().isoformat()))

    # ---- posts pages ----
    for m in posts:
        ctx = dict(CONFIG)
        ctx.update(
            post_title=m["title"],
            category=m["category"],
            date_human=m["date_human"],
            read=m["read"],
            author=m.get("author", "Reliance Tax BD team"),
            body=m["body"],
        )
        body_html = render(post_tpl, ctx, m["slug"])
        path = f'/blog/{m["slug"]}/'
        emit(
            f'blog/{m["slug"]}/index.html',
            f'{m["title"]} | {CONFIG["site_name"]}',
            m["excerpt"],
            body_html,
            "blog",
            path,
        )
        sitemap.append((path, m["date"]))

    # ---- sitemap + robots ----
    urls = "\n".join(
        f"  <url><loc>{site_url}{p}</loc><lastmod>{d}</lastmod></url>" for p, d in sitemap
    )
    write(
        "sitemap.xml",
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{urls}\n</urlset>\n",
    )
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {site_url}/sitemap.xml\n")
    print(f"Built {len(sitemap)} pages ({len(posts)} posts) into {OUT}")


if __name__ == "__main__":
    main()
