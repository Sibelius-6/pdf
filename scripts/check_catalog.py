"""Check the built archive against its page counts, term pages and links."""

import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in ("href", "src") and value and value.startswith("/"):
                self.paths.append(unquote(urlsplit(value).path))


root = Path(sys.argv[1])
counts = json.loads(Path("data/pages.json").read_text())
pdfs = {p.relative_to(root).as_posix() for p in root.rglob("*.pdf")}
if not pdfs or pdfs != counts.keys():
    sys.exit(f"Mismatch between PDFs and data/pages.json: {sorted(pdfs ^ counts.keys())}")
for filename, count in counts.items():
    if type(count) is not int or count < 1:
        sys.exit(f"Invalid page count for {filename}: {count}")

# Hugo's relURL includes the deployment prefix on project Pages sites.
prefix = urlsplit(sys.argv[2]).path.rstrip("/") + "/" if len(sys.argv) > 2 else "/"
for name in ("index.html", "404.html", "js/catalog.js"):
    if not (root / name).is_file():
        sys.exit(f"Missing {name}")
for page in root.rglob("*.html"):
    links = Links()
    links.feed(page.read_text())
    for path in links.paths:
        target = root / path.removeprefix(prefix)
        if target.is_dir():
            target /= "index.html"
        if not path.startswith(prefix) or not target.is_file():
            sys.exit(f"{page}: missing link target {path}")
    if page.name == "index.html":
        directory = page.parent.relative_to(root)
        expected = sorted(prefix + key for key in pdfs if directory in Path(key).parents)
        actual = sorted(path for path in links.paths if path.endswith(".pdf"))
        if not expected or actual != expected:
            sys.exit(f"{page}: PDF links do not match the archive")

for filename in pdfs:
    if not (root / filename).with_name("index.html").is_file():
        sys.exit(f"Missing term page for {filename}")
print(f"Checked {len(pdfs)} PDF entries and local links.")
