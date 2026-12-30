"""Check built URLs, fragments and public metadata without a development server."""
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://just404it.github.io/just404it-site/"
PRIMARY = "https://www.just404it.com/"


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids = set()
        self.targets = []
        self.canonical = []
        self.errors = []
        self.hidden = False
        self.h1 = 0
        self.feed(path.read_text("utf-8"))
        self.close()

    def handle_starttag(self, tag, attrs):
        attr = dict(attrs)
        if tag == "h1":
            self.h1 += 1
        if tag == "img" and not {"alt", "width", "height", "src"} <= attr.keys():
            self.errors.append("image without dimensions, alt or source")
        if attr.get("id"):
            if attr["id"] in self.ids:
                self.errors.append("duplicate id " + attr["id"])
            self.ids.add(attr["id"])
        if tag == "meta" and attr.get("name") == "robots":
            self.hidden = "noindex" in attr.get("content", "")
        if tag == "link" and attr.get("rel") == "canonical":
            self.canonical.append(attr.get("href"))
        if tag == "script" and attr.get("type") == "application/ld+json":
            return
        if tag in ("a", "link", "script", "img", "use"):
            self.targets.append(attr.get("href") or attr.get("src") or "")


def main():
    projects = json.loads((ROOT / "data/portfolio.json").read_text("utf-8"))
    urls = {"index.html": SITE, "archive/index.html": SITE + "archive/",
            "featured/index.html": SITE + "featured/"}
    archive_pages = set()
    for record in projects:
        path = "games/" + record["slug"] + "/"
        archive_pages.add(path + "index.html")
        if record.get("canonical") is True:
            urls[path + "index.html"] = PRIMARY + path
    paths = [ROOT / "404.html", ROOT / "index.html", ROOT / "archive/index.html", ROOT / "featured/index.html",
             *(ROOT / "games").glob("*/index.html")]
    pages = {path.relative_to(ROOT).as_posix(): Page(path) for path in paths}
    errors = [f"Missing {item}" for item in urls.keys() - pages.keys()]
    for ref, page in pages.items():
        if page.h1 != 1:
            page.errors.append("expected one h1")
        if ref in urls:
            if page.canonical != [urls[ref]] or page.hidden:
                page.errors.append("wrong canonical or index status")
        elif page.canonical or not page.hidden:
            page.errors.append("unexpected indexable page")
        for target in page.targets:
            if not target or target != target.strip():
                page.errors.append("empty or untrimmed link")
                continue
            url = urljoin(SITE + ref, target)
            if url.startswith(("mailto:", "https://")) and not url.startswith(SITE):
                if urlsplit(url).netloc == urlsplit(SITE).netloc:
                    page.errors.append("link outside project " + target)
                continue
            if not url.startswith(SITE):
                page.errors.append("unexpected URL " + target)
                continue
            uri = urlsplit(url)
            dest = uri.path[len(urlsplit(SITE).path):]
            if not dest or dest.endswith("/"):
                dest += "index.html"
            if not (ROOT / dest).is_file():
                page.errors.append("missing file " + dest)
            elif dest in pages and uri.fragment and uri.fragment not in pages[dest].ids:
                page.errors.append("missing fragment " + target)
            elif dest in pages and pages[dest].hidden and dest not in archive_pages and dest != ref:
                page.errors.append("inactive target " + dest)
        errors.extend(f"{ref}: {err}" for err in page.errors)

    published = {node.text for node in ET.parse(ROOT / "sitemap.xml").iterfind(".//{*}loc")}
    if published != {url for url in urls.values() if url.startswith(SITE)}:
        errors.append("sitemap mismatch")
    if errors:
        sys.exit("\n".join(errors))
    print(f"Checked {len(pages)} pages and {sum(len(p.targets) for p in pages.values())} links and assets.")


if __name__ == "__main__":
    main()
