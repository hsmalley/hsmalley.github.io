#!/usr/bin/env python3
"""Recover markdown content from the gh-pages branch (MkDocs Material HTML).

Pipeline per page:
  1. Extract <article> body, <title>-derived page title, meta description,
     mkdocs tag links, and first-deploy date from git history.
  2. Preprocess: code blocks -> %%CODEn%% tokens (strip pygments spans,
     capture language), admonitions -> Hugo alert blockquotes,
     twemoji imgs -> literal emoji.
  3. pandoc HTML -> GitHub-flavored Markdown.
  4. Re-inject code fences at tokens (blockquote-aware).
  5. Emit front matter pinned to the original URL.

Usage: python3 scripts/recover.py  (run from repo root)
"""
import html
import re
import subprocess
import sys
from pathlib import Path

GH = "origin/gh-pages"
SITE_SUFFIX = " - 🤓 🐐‍💨‍🎂"

# mkdocs admonition type -> Hugo/Blowfish alert type
TYPE_MAP = {
    "seealso": "info",
    "sseealso": "info",  # typo in source content
    "iinfo": "info",     # typo in source content
    "fail": "failure",
    "caution": "warning",
    "attention": "warning",
    "hint": "tip",
    "question": "question",
    "quote": "quote",
    "abstract": "abstract",
}
# code fence language aliases (mkdocs -> what chroma/hugo knows)
LANG_MAP = {"shell": "bash", "text": "", "console": "console"}


def git_show(path: str) -> str:
    r = subprocess.run(["git", "show", f"{GH}:{path}"], capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return r.stdout


def first_deploy_date(path: str) -> str | None:
    r = subprocess.run(
        ["git", "log", GH, "--diff-filter=A", "--format=%as", "--", path],
        capture_output=True, text=True,
    )
    dates = [d for d in r.stdout.split() if d]
    return dates[-1] if dates else None  # earliest add = first deploy


def strip_tags(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s))


def extract_article(page: str) -> str:
    m = re.search(r'<article[^>]*class="md-content__inner[^"]*"[^>]*>(.*?)</article>', page, re.S)
    if not m:
        m = re.search(r"<article[^>]*>(.*?)</article>", page, re.S)
    if not m:
        raise RuntimeError("no <article> found")
    return m.group(1)


def extract_title(page: str, article: str) -> str:
    # Prefer the in-page H1 (what readers actually saw as the heading);
    # mkdocs' <title> is the short nav label ("K8S" vs "Kubernetes").
    m = re.search(r"<h1[^>]*>(.*?)</h1>", article, re.S)
    if m:
        t = strip_tags(m.group(1)).strip()
        if t:
            return t
    m = re.search(r"<title>([^<]*)</title>", page)
    if m:
        t = m.group(1)
        if t.endswith(SITE_SUFFIX):
            t = t[: -len(SITE_SUFFIX)]
        t = t.strip()
        if t and t != "README.md":
            return t
    return "Untitled"


def extract_description(page: str) -> str:
    m = re.search(r'<meta name=description content="([^"]*)"', page)
    if m:
        return html.unescape(m.group(1)).strip()
    return ""


def extract_tags(article: str) -> list[str]:
    nav = re.search(r'<nav class="?md-tags"?>(.*?)</nav>', article, re.S)
    if not nav:
        return []
    tags = re.findall(r'class="?md-tag"?[^>]*>([^<]+)<', nav.group(1))
    return sorted({t.strip() for t in tags if t.strip()})


def preprocess(article: str, code_store: list[tuple[str, str]]) -> str:
    # mkdocs source bug: href values containing raw markdown link syntax
    # (Blowfish's link renderer hard-fails on these; MkDocs tolerated them)
    article = re.sub(r'href="[^"]*\]\((https?://[^)]+)\)"', r'href="\1"', article)

    # 1. code blocks -> tokens; strip pygments markup, capture language
    pattern_lang = re.compile(
        r'<div class="language-([\w+-]+) highlight"><pre>(.*?)</pre></div>', re.S
    )
    pattern_plain = re.compile(r"<pre>(.*?)</pre>", re.S)

    def repl_lang(m: re.Match) -> str:
        lang, inner = m.group(1), m.group(2)
        code_store.append((LANG_MAP.get(lang, lang), strip_tags(inner)))
        return f"\n\n<p>%%CODE{len(code_store) - 1}%%</p>\n\n"

    def repl_plain(m: re.Match) -> str:
        code_store.append(("", strip_tags(m.group(1))))
        return f"\n\n<p>%%CODE{len(code_store) - 1}%%</p>\n\n"

    article = pattern_lang.sub(repl_lang, article)
    article = pattern_plain.sub(repl_plain, article)

    # 2. twemoji imgs -> literal emoji (alt text)
    article = re.sub(
        r'<img[^>]*class="?twemoji"?[^>]*>',
        lambda m: html.unescape(re.search(r"alt=([^ >]+)", m.group(0)).group(1))
        if re.search(r"alt=([^ >]+)", m.group(0))
        else "",
        article,
    )

    # 3. drop the mkdocs tag nav (tags become front matter)
    article = re.sub(r'<nav class="?md-tags"?>.*?</nav>', "", article, flags=re.S)

    # 4. admonitions -> Hugo alert blockquotes
    def admon_repl(m: re.Match) -> str:
        raw_type = m.group(1)
        body = m.group(2)
        atype = TYPE_MAP.get(raw_type, raw_type)
        # body: drop the mkdocs title paragraph
        body = re.sub(r'<p class="?admonition-title"?[^>]*>.*?</p>', "", body, count=1, flags=re.S)
        body = body.strip()
        alert = f"[!{atype}]"
        if body:
            return f"\n\n<blockquote><p>{alert}</p>\n{body}\n</blockquote>\n\n"
        return ""

    article = re.sub(
        r'<div class="admonition ([a-z]+)">\s*(.*?)</div>',
        admon_repl,
        article,
        flags=re.S,
    )
    return article


def run_pandoc(src: str) -> str:
    r = subprocess.run(
        ["pandoc", "-f", "html", "-t", "gfm", "--wrap=none"],
        input=src, capture_output=True, text=True,
    )
    if r.returncode != 0:
        raise RuntimeError(f"pandoc: {r.stderr}")
    return r.stdout


def reinject_code(md: str, store: list[tuple[str, str]]) -> str:
    # tokens may sit inside blockquotes (admonitions): preserve "> " prefix
    def repl(m: re.Match) -> str:
        prefix, idx = m.group(1), int(m.group(2))
        lang, code = store[idx]
        fence = f"```{lang}\n{code.rstrip()}\n```"
        if prefix:
            fence = "\n".join(prefix + line if line else prefix.rstrip() for line in fence.split("\n"))
        return fence

    return re.sub(r"^([> ]*)%%CODE(\d+)%%\s*$", repl, md, flags=re.M)


def slugify(s: str) -> str:
    s = s.lower()
    s = re.sub(r"[^a-z0-9]+", "-", s)
    return s.strip("-") or "page"


def yaml_str(s: str) -> str:
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main() -> int:
    pages = Path("/tmp/pages.txt").read_text().splitlines()
    out_stats = []
    for path in pages:
        page = git_show(path)
        article = extract_article(page)
        title = extract_title(page, article)
        desc = extract_description(page)
        tags = extract_tags(article)
        date = first_deploy_date(path)

        section = path.split("/", 1)[0]  # blog | how-to | recipes
        old_url = path.rsplit("index.html", 1)[0]  # e.g. "how-to/Kubernetes/"

        store: list[tuple[str, str]] = []
        processed = preprocess(article, store)
        md = run_pandoc(processed)
        md = reinject_code(md, store)

        # drop the leading H1 (page title renders from front matter)
        md = re.sub(r"^\s*#\s+.*\n+", "", md, count=1, flags=re.M)

        # pandoc escapes alert markers (\[!note\]) which defeats Hugo's
        # alert parsing; restore them. Other escapes render correctly as-is.
        md = re.sub(r"\\\[!(\w+)\\\]", r"[!\1]", md)

        # trim, normalize trailing whitespace
        md = md.strip() + "\n"

        fm = ["---"]
        fm.append(f"title: {yaml_str(title)}")
        if date:
            fm.append(f"date: {date}")
        fm.append(f"url: {yaml_str('/' + old_url)}")
        if desc:
            fm.append(f"description: {yaml_str(desc)}")
        if tags:
            fm.append("tags: [" + ", ".join(yaml_str(t) for t in tags) + "]")
        fm.append("---\n")

        dest = Path("content") / section / (slugify(Path(path).parent.name) + ".md")
        if dest.exists():
            print(f"SKIP (exists): {dest}", file=sys.stderr)
            continue
        dest.write_text("\n".join(fm) + "\n" + md)
        out_stats.append(f"{dest}  [{date or '?'}]  codes={len(store)}  tags={tags}")

    print("\n".join(out_stats))
    print(f"\nrecovered: {len(out_stats)}/{len(pages)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
