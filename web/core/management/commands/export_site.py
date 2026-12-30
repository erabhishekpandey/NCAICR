"""Write a copy of the public site as plain files, for GitHub Pages.

The copy has no panel, forms or AI consultant, because those need a server."""
import re
from pathlib import Path

from django.conf import settings
from django.contrib.staticfiles import finders
from django.core.management import BaseCommand, CommandError
from django.test import Client, override_settings

from core.views import OLD_PAGES

STATIC_FILES = ["emblem.png", "favicon.png", "site.css", "site.js", "pages.js",
                "fonts/manrope.woff", "fonts/newsreader.woff", "art/terraces.svg", "art/ridge.svg"]
MANIFEST = ".generated-files"
OLD_PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><title>This page has moved</title>
<link rel="canonical" href="{url}"><meta http-equiv="refresh" content="0; url={path}"></head>
<body><p>This page has moved. <a href="{path}">Go to the new page</a></p></body></html>
"""


class Command(BaseCommand):
    help = __doc__

    def add_arguments(self, parser):
        parser.add_argument("--url", required=True, help="The address, such as https://name.github.io/REPO/")
        parser.add_argument("--out", type=Path, default=settings.REPO_DIR / "docs")

    def handle(self, url, out, **options):
        self.url, self.out, self.written = url.rstrip("/") + "/", out, []
        self.base = "/" + self.url.split("/", 3)[3]
        manifest = out / MANIFEST
        if manifest.exists():
            for name in manifest.read_text(encoding="utf-8").splitlines():
                (out / name).unlink(missing_ok=True)
        with override_settings(STATIC_SITE=True):
            self.client = Client(SERVER_NAME="localhost")
            self.export()
        manifest.write_text("\n".join(sorted(self.written)) + "\n", encoding="utf-8")
        self.stdout.write(self.style.SUCCESS(f"Wrote {len(self.written)} files."))

    def save(self, name, data):
        path = self.out / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        self.written.append(name)

    def fetch(self, path, status=200):
        reply = self.client.get(path)
        if reply.status_code != status:
            raise CommandError(f"{path} gave {reply.status_code}")
        return b"".join(reply) if reply.streaming else reply.content

    def html(self, path, status=200):
        """A page with links that work in any folder. The 404 page needs full paths."""
        text = self.fetch(path, status).decode().replace("http://localhost/", self.url)
        self.links |= set(re.findall(r'(?:href|src)="(/[^"?#]*)', text))
        prefix = self.base if status == 404 else "../" * (path.count("/") - 1) or "./"
        return re.sub(r'(href|src)="/', rf'\1="{prefix}', text).encode()

    def export(self):
        self.links = set()
        sitemap = self.fetch("/sitemap.xml").decode()
        pages = re.findall(r"<loc>http://localhost(/[^<]*)</loc>", sitemap) + ["/gallery/"]
        self.save("sitemap.xml", sitemap.replace("http://localhost/", self.url).encode())
        for path in pages:
            self.save(f"{path[1:]}index.html", self.html(path))
        self.save(".nojekyll", b"")  # publish the files as they are
        self.save("404.html", self.html("/no-such-page/", 404))
        for name in STATIC_FILES:
            self.save(f"static/{name}", Path(finders.find(name)).read_bytes())
        for link in sorted(self.links):
            if link.startswith("/media/"):
                self.save(link[1:], self.fetch(link))
            elif link.startswith("/static/") and link[1:] not in self.written:
                self.save(link[1:], Path(finders.find(link.removeprefix("/static/"))).read_bytes())
            elif link not in pages and link[1:] not in self.written:
                raise CommandError(f"A page links to {link}, which is not in the copy.")
        for old, new in OLD_PAGES.items():
            if old != "index":
                path = "" if new == "home" else self.client.get(f"/{old}.html").url[1:]
                self.save(f"{old}.html", OLD_PAGE.format(url=self.url + path, path=path or "./").encode())
