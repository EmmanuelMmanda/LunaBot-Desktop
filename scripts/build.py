"""Refresh shared HTML around the editable content blocks in docs/. Python 3.10+."""
import argparse
from html import escape, unescape
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://emmanuelmmanda.github.io/LunaBot-Desktop/"
REPO = "https://github.com/EmmanuelMmanda/LunaBot-Desktop"
START, END = "<!-- Content -->", "<!-- End content -->"
# Set only after verifying the public installer and matching release manifest.
STABLE_VERSION = "0.2.5"
STABLE = json.loads((ROOT / f"LunaBot_{STABLE_VERSION}_release-manifest.json").read_text(encoding="utf-8"))
SETUP = STABLE["installer"]
EXPECTED = f"LunaBot_{STABLE_VERSION}_x64-setup.exe"
INSTALLER = f"{REPO}/releases/download/v{STABLE_VERSION}/{EXPECTED}"
if not (re.fullmatch(r"\d+\.\d+\.\d+", STABLE_VERSION)
        and STABLE["release_tag"] == f"v{STABLE_VERSION}"
        and SETUP["download_url"] == INSTALLER and SETUP["name"] == EXPECTED
        and re.fullmatch("[a-f0-9]{64}", SETUP["sha256"])
        and f"{SETUP['sha256']}  {EXPECTED}" in (ROOT / "SHA256SUMS.txt").read_text().splitlines()):
    raise ValueError("Check the stable installer, release tag and SHA256SUMS.txt")
GROUPS = {
    "Getting started": ["install", "mt5", "overview"],
    "Market workspace": ["charts", "analysis", "trading"],
    "Strategy testing": ["strategies", "research", "reports"],
    "AI & MCP": ["ai", "connected-apps", "mcp"],
    "Manage LunaBot": ["operations", "settings"],
}
PREVIEW = {"analysis", "ai"}
# Guide heading, task summary, and location in the desktop app.
GUIDES = {
    "analysis": ("Analysis", "Inspect closed candles, check signals and export visible bars.", "Analysis"),
    "ai": ("AI Chat", "Connect a model and choose which data to share with each message.", "AI Chat"),
    "install": ("Install & first launch", "Verify the installer and practise with a Paper account.", "First launch"),
    "mt5": ("Connect MetaTrader 5", "Choose an MT5 terminal and verify your Demo account.", "First launch → MT5 Demo"),
    "overview": ("Overview & monitoring", "Check the account, prices and trading mode.", "Overview"),
    "charts": ("Charts & markets", "Track a symbol, compare timeframes and check spreads.", "Overview → Charts"),
    "trading": ("Trade Desk & orders", "Preview an order and check what the broker received.", "Trade Desk"),
    "reports": ("Trading reports", "Review results for a date range and export a report.", "Report"),
    "strategies": ("Set up a strategy", "Save a draft, set limits and investigate skipped entries.", "Strategies → Add strategy"),
    "research": ("Research & backtests", "Replay historical data and compare tests with the same costs.", "Research → New backtest"),
    "operations": ("Operations", "Check terminal health, reconnect or resume setup.", "Settings → Operations"),
    "connected-apps": ("Connect an MCP client", "Set up Codex, Claude or another compatible assistant.", "Settings → Connected apps"),
    "mcp": ("Use MCP tools", "Check an account, test a draft and review a Scout.", "Settings → Connected apps"),
    "settings": ("Settings & support", "Change account limits, recover a PIN or check for updates.", "Settings"),
}
PAGES = {
    "index": ("Trading workstation for Windows", "Explore LunaBot for Windows. Follow markets, test strategies and review orders in Paper or MT5 Demo."),
    "guide": ("User guide", "Find illustrated instructions for Paper, MetaTrader 5, Trade Desk, strategy tests and connected assistants."),
    "releases": ("Releases", "Review LunaBot desktop releases, verify a Windows installer and plan an update."),
    "download": ("Download for Windows", "Download LunaBot for Windows x64 and check the installer."),
    "mcp": ("AI Chat & MCP", "Choose the built-in AI Chat or connect an external assistant. Explore sample workflows and copy prompts."),
}


def icon(name, prefix=""):
    return f'<svg class="icon" aria-hidden="true"><use href="{prefix}assets/icons.svg#{name}"/></svg>'


def content(path):
    text = (ROOT / path).read_text(encoding="utf-8")
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError(f"Missing or duplicate content markers in {path}")
    article = text.split(START)[1].split(END)[0].strip()
    # Round-trip installer controls in the editable pages without hand-copying URLs.
    if "<!-- Installer -->" in article:
        cta = f'<a class="button" href="{INSTALLER}">{icon("windows", "../" if path.startswith("guides/") else "")}Download for Windows</a>'
        article = re.sub(r"<!-- Installer -->.*?<!-- End installer -->", f"<!-- Installer -->{cta}<!-- End installer -->", article, flags=re.S)
    return article


def render(page, title, summary, body, guide=False):
    prefix = "../" if guide else ""
    name = f"guides/{page}.html" if guide else f"{page}.html"
    current = "guide" if guide else page
    links = []
    for slug, label in [("index", "Overview"), ("guide", "User guide"), ("mcp", "AI & MCP"), ("releases", "Updates")]:
        active = (' aria-current="true"' if guide else ' aria-current="page"') if slug == current else ""
        links.append(f'<a href="{prefix}{slug}.html"{active}>{escape(label)}</a>')
    brand = f'<a class="brand" href="{prefix}index.html"><img src="{prefix}assets/lunabot.png" width="34" height="34" alt="">LunaBot</a>'
    extras = '<link rel="stylesheet" href="mcp.css">\n<script src="mcp.js" defer></script>' if current == "mcp" else ""
    download = "" if "<!-- Installer -->" in body else f'    <a class="button download-link" aria-label="Download for Windows" href="{INSTALLER}">{icon("windows", prefix)}<span>Download</span></a>'
    header = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="description" content="{escape(summary)}">
<meta name="referrer" content="no-referrer">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'">
<title>{escape(title)} · LunaBot</title>
<link rel="canonical" href="{SITE}{'' if current == 'index' else name}">
<link rel="icon" href="{prefix}assets/lunabot.png">
<link rel="preload" href="{prefix}assets/Figtree-Variable.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="{prefix}site.css">
<script src="{prefix}site.js" defer></script>
{extras}
</head>
<body>
<!-- Generated by scripts/build.py. Edit between the Content markers. -->
<a href="#main" class="skip-link">Skip to content</a>
<header class="site-header">
  <div class="wrap">
    {brand}
    <button class="icon-button menu-toggle" aria-expanded="false" aria-controls="primary-nav" aria-label="Menu" hidden>{icon('menu', prefix)}</button>
    <nav id="primary-nav" aria-label="Main">{''.join(links)}</nav>
    <button class="search-button" aria-label="Search guides" aria-haspopup="dialog" data-search hidden>{icon('search', prefix)}<span>Search guides</span><kbd>/</kbd></button>
    <label class="icon-button appearance" title="Appearance" hidden>{icon('theme', prefix)}<select id="site-theme" aria-label="Appearance"><option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option></select></label>
{download}
  </div>
</header>"""
    footer = f"""<footer class="site-footer">
  <div class="wrap">
    <div>{brand}<small>© Nguli Tz Softwares</small></div>
    <nav aria-label="Footer">
      <a href="{prefix}guide.html">User guide</a>
      <a href="{prefix}releases.html">Releases</a>
      <a href="{prefix}guides/settings.html#support">Support</a>
      <a href="{REPO}">GitHub ↗</a>
    </nav>
    <p>Trading involves risk. Simulated and historical results cannot predict future returns. <a href="{prefix}releases.html#limits">Trading risks</a></p>
  </div>
</footer>
<dialog id="search-dialog" aria-label="Search guides">
  <div class="toolbar">{icon('search', prefix)}<input id="guide-search" type="search" placeholder="Search guides and tasks…" aria-label="Search guides" autocomplete="off" autofocus>
    <button class="icon-button" aria-label="Close search" data-close>{icon('close', prefix)}</button>
  </div>
  <p role="status" id="search-status"></p>
  <nav id="guide-matches" aria-label="Search results"></nav>
  <a class="all-guides" href="{prefix}guide.html">Browse all guides {icon('arrow', prefix)}</a>
</dialog>
<dialog id="image-dialog" aria-labelledby="image-title">
  <div class="toolbar"><strong id="image-title"></strong>
    <button class="quiet-button" id="image-zoom" aria-pressed="false">Actual size</button>
    <button class="icon-button" aria-label="Close image" data-close autofocus>{icon('close', prefix)}</button>
  </div>
  <div class="image-scroll" role="region" aria-label="Enlarged screenshot" tabindex="0"><img id="image-full" alt=""></div>
  <p id="image-caption"></p>
</dialog>
</body>
</html>"""
    return f"{header}\n{body}\n{footer}\n"


def menu(active=None):
    rows = []
    for group, slugs in GROUPS.items():
        rows.append(f'<section><h2>{escape(group)}</h2>')
        for slug in slugs:
            title, summary, _ = GUIDES[slug]
            if active:
                current = ' aria-current="page"' if active == slug else ""
                rows.append(f'<a href="{slug}.html"{current}>{icon(slug, "../")}{escape(title)}</a>')
            else:
                alias = "connected" if slug == "connected-apps" else slug
                version = ' <span class="version">Preview</span>' if slug in PREVIEW else ''
                rows.append(f'<a id="{alias}" href="guides/{slug}.html">{icon(slug)}<div><h3>{escape(title)}{version}</h3><p>{escape(summary)}</p></div>{icon("chevron")}</a>')
        rows.append("</section>")
    return "\n".join(rows)


def plain(text):
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", text)).split())


def markdown_indexes():
    """Use the same public metadata as the searchable site. Never read a private checkout."""
    start, end = "<!-- Guide links -->", "<!-- End guide links -->"
    readme = ROOT.parent / "README.md"
    existing = readme.read_text(encoding="utf-8")
    if existing.count(start) != 1 or existing.count(end) != 1:
        raise ValueError("README.md needs one pair of guide link markers")
    before, rest = existing.split(start)
    _, after = rest.split(end)
    table = ["| Task | Guides |", "| --- | --- |"]
    guide = ["# LunaBot user guide", "", f"[Browse and search the illustrated guides]({SITE}guide.html)"]
    for group, slugs in GROUPS.items():
        links = []
        guide.extend(["", f"## {group}", ""])
        for slug in slugs:
            title, summary, _ = GUIDES[slug]
            link = f"[{title}]({SITE}guides/{slug}.html)" + (" (preview)" if slug in PREVIEW else "")
            links.append(link)
            guide.append(f"- {link} — {summary}")
        table.append(f"| {group} | {' · '.join(links)} |")
    guide.extend([
        "", "Preview screens use simulated Paper accounts. Check your installed version before following those guides.", "",
        f"[Download for Windows]({INSTALLER}) · [Product limits](PRODUCT-LIMITS.md) · [Support]({SITE}guides/settings.html#support)", ""
    ])
    before = re.sub(r"\[Download for Windows\]\([^)]*\)", f"[Download for Windows]({INSTALLER})", before)
    return {
        readme: before + start + "\n" + "\n".join(table) + "\n" + end + after,
        ROOT / "WORKSTATION-GUIDE.md": "\n".join(guide),
    }


def build():
    output = markdown_indexes()
    index = []
    order = [slug for group in GROUPS.values() for slug in group]
    if sorted(order) != sorted(GUIDES):
        raise ValueError("Each guide must belong to exactly one navigation group")
    for position, slug in enumerate(order):
        title, summary, location = GUIDES[slug]
        group = next(key for key, items in GROUPS.items() if slug in items)
        article = content(f"guides/{slug}.html")
        links = []
        topics = []
        for anchor, heading, body in re.findall(r'<section id="([\w-]+)">\s*<h2>(.*?)</h2>(.*?)</section>', article, re.S):
            heading = plain(heading)
            links.append(f'<a href="#{anchor}">{escape(heading)}</a>')
            topics.append([anchor, heading, plain(body)])
        if len(topics) != article.count("<section") or not topics:
            raise ValueError(f"Every guide section in {slug} needs an id and h2")
        search_title = f"{title} · Preview" if slug in PREVIEW else title
        index.append(dict(slug=slug, title=search_title, summary=summary, topics=topics))
        toc = "\n".join(links)
        previous = order[position-1] if position else None
        following = order[position+1] if position+1 < len(order) else None
        version = ' <span class="version">Preview</span>' if slug in PREVIEW else ''
        body = f"""<div class="docs-layout wrap">
<nav class="guide-sidebar" aria-label="Guides">
{menu(slug)}
</nav>
<main id="main" class="article">
<header class="article-header">
  <p class="crumb"><a href="../guide.html">User guide</a> {icon("chevron", "../")} {escape(group)}{version}</p>
  <h1>{escape(title)}</h1>
  <p class="lead">{escape(summary)}</p>
  <p class="app-path">{icon(slug, "../")} {escape(location)}</p>
</header>
<details class="mobile-toc"><summary>On this page</summary><nav aria-label="Sections">{toc}</nav></details>
{START}
{article}
{END}
<nav class="pager" aria-label="Previous and next guides">
  <a href="{previous or '../guide'}.html"><small>← Previous</small>{escape(GUIDES[previous][0]) if previous else 'All guides'}</a>
  <a href="{following or '../guide'}.html"><small>Next →</small>{escape(GUIDES[following][0]) if following else 'All guides'}</a>
</nav>
</main>
<aside class="page-toc"><h2>On this page</h2><nav aria-label="Sections">{toc}</nav>
<a href="settings.html#support">Get support {icon('arrow', '../')}</a></aside>
</div>"""
        output[ROOT / f"guides/{slug}.html"] = render(slug, search_title, summary, body, guide=True)
    output[ROOT / "search.json"] = json.dumps(index, ensure_ascii=False, indent=2) + "\n"
    for page, (title, summary) in PAGES.items():
        body = f"{START}\n{content(page+'.html')}\n{END}"
        if page == "guide":
            body = f'<main id="main" class="guide-hub wrap">\n{body}\n<div class="directory">{menu()}</div>\n</main>'
        output[ROOT / f"{page}.html"] = render(page, title, summary, body)
    return output


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on stale files without writing")
    args = parser.parse_args()
    changed = []
    for path, expected in build().items():
        if path.is_file() and path.read_text(encoding="utf-8") == expected:
            continue
        changed.append(str(path.relative_to(ROOT.parent)))
        if not args.check:
            path.write_text(expected, encoding="utf-8")
    if args.check and changed:
        raise SystemExit("Run python scripts/build.py to refresh " + ", ".join(changed))
    print(f"Updated {len(changed)} files." if changed else "Guide pages, index and repository links are in sync.")
