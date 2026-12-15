"""Check Pages links and the generated search index without a network connection."""
from html.parser import HTMLParser
from pathlib import Path
import json
import re
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1] / "docs"
SITE = "https://emmanuelmmanda.github.io/LunaBot-Desktop/"
ASSETS = ROOT / "assets/workstation"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
        self.screens = set()
        self.sections = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            anchor = attrs["id"]
            assert anchor not in self.ids, f"Duplicate id {self.path}#{anchor}"
            self.ids.add(anchor)
            if tag == "section":
                self.sections.append(anchor)
        if tag == "img":
            assert "alt" in attrs, f"Missing alt in {self.path}"
            src = attrs.get("src")
            if src and not src.endswith("assets/lunabot.png"):
                image = (self.path.parent / src).resolve()
                assert image.parent == ASSETS and attrs["alt"].strip(), (self.path, src)
                assert attrs["width"] == "1440" and attrs["height"] == "960", (self.path, src)
                self.screens.add(image)
        for key in ["src", "href"]:
            if key in attrs:
                self.links.append(attrs[key])
        for key in ["aria-controls", "aria-labelledby"]:
            self.links.extend("#" + anchor for anchor in attrs.get(key, "").split())


def check():
    pages = {path: Page(path) for path in ROOT.rglob("*.html")}
    icons = Page(ROOT / "assets/icons.svg")
    sums = (ROOT / "SHA256SUMS.txt").read_text(encoding="utf-8")
    version, = re.findall(r"^\w{64}  LunaBot_(\d+\.\d+\.\d+)_x64-setup\.exe$", sums, flags=re.M)
    manifest = ROOT / f"LunaBot_{version}_release-manifest.json"
    installer = json.loads(manifest.read_text(encoding="utf-8"))["installer"]["download_url"]
    count = 0
    for source, page in pages.items():
        downloads = [link for link in page.links if link.endswith((".exe", ".zip"))]
        assert downloads == [installer], f"Expected one stable Windows EXE on {source}"
        for link in page.links:
            url = urlsplit(link)
            if url.scheme in {"mailto", "https"}:
                continue
            target = (source.parent / url.path).resolve() if url.path else source
            assert target.is_relative_to(ROOT) and target.is_file(), (source, link)
            if url.fragment:
                destination = icons if target == icons.path else pages[target]
                assert url.fragment in destination.ids, (source, link)
            count += 1
    screens = set().union(*(page.screens for page in pages.values()))
    assert screens == set(ASSETS.glob("*.png")), "Remove stale workstation images or link them in a guide"
    for source in (ROOT.parent / "README.md", *ROOT.glob("*.md")):
        markdown = source.read_text(encoding="utf-8")
        if source.name in {"README.md", "WORKSTATION-GUIDE.md"}:
            assert markdown.count(f"[Download for Windows]({installer})") == 1, source
        for link in re.findall(r"\]\(([^)]+)\)", markdown):
            url = urlsplit(link.removeprefix(SITE))
            if url.scheme:
                continue
            if link.startswith(SITE):
                target = ROOT / (url.path or "index.html")
            else:
                target = (source.parent / url.path).resolve() if url.path else source
            assert target.exists(), (source, link)
            if url.fragment and target in pages:
                assert url.fragment in pages[target].ids, (source, link)
    guides = json.loads((ROOT / "search.json").read_text(encoding="utf-8"))
    assert sorted(item["slug"] for item in guides) == sorted(path.stem for path in (ROOT/"guides").glob("*.html"))
    for guide in guides:
        path = ROOT / "guides" / (guide["slug"] + ".html")
        assert [anchor for anchor, heading, body in guide["topics"]] == pages[path].sections, path
    print(f"Checked {len(pages)} pages, {count} local references, {len(screens)} screenshots, "
          f"{len(guides)} indexed guides and the v{version} installer links.")


if __name__ == "__main__":
    check()
