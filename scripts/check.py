"""Check Pages links and the generated search index without a network connection."""
from html.parser import HTMLParser
from pathlib import Path
import json
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1] / "docs"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.path = path
        self.ids = set()
        self.links = []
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
        for key in ["src", "href"]:
            if key in attrs:
                self.links.append(attrs[key])
        for key in ["aria-controls", "aria-labelledby"]:
            self.links.extend("#" + anchor for anchor in attrs.get(key, "").split())


def check():
    pages = {path: Page(path) for path in ROOT.rglob("*.html")}
    icons = Page(ROOT / "assets/icons.svg")
    count = 0
    for source, page in pages.items():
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
    guides = json.loads((ROOT / "search.json").read_text(encoding="utf-8"))
    assert sorted(item["slug"] for item in guides) == sorted(path.stem for path in (ROOT/"guides").glob("*.html"))
    for guide in guides:
        path = ROOT / "guides" / (guide["slug"] + ".html")
        assert [anchor for anchor, heading, body in guide["topics"]] == pages[path].sections, path
    print(f"Checked {len(pages)} pages, {count} local references and {len(guides)} indexed guides.")


if __name__ == "__main__":
    check()
