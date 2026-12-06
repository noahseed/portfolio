"""Vérifie les ressources et ancres locales du site publié, sans réseau."""
from html.parser import HTMLParser
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


CSS_URL = re.compile(r'''url\(\s*(?:"([^"]*)"|'([^']*)'|([^)]*?))\s*\)''', re.I)
CSS_COMMENT = re.compile(r"/\*.*?\*/", re.S)


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.anchors = set()
        self.references = []
        self.feed(path.read_text(encoding="utf-8"))
        self.close()

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        for anchor in (attrs.get("id"), attrs.get("name") if tag == "a" else None):
            if anchor:
                self.anchors.add(anchor)
        for name in ("href", "src", "poster"):
            if attrs.get(name):
                self.references.append((self.getpos()[0], attrs[name]))


def css_references(path):
    source = path.read_text(encoding="utf-8")
    # Keep line numbers stable when dropping comments.
    source = CSS_COMMENT.sub(lambda comment: "\n" * comment[0].count("\n"), source)
    for match in CSS_URL.finditer(source):
        value = next(group for group in match.groups() if group is not None)
        if value.strip() and not value.strip().startswith("#"):
            yield source.count("\n", 0, match.start()) + 1, value


def validate(root):
    root = root.resolve()
    if not (root / "index.html").is_file():
        return ["index.html : page d’accueil manquante"]

    pages = {file: Page(file) for file in sorted(root.rglob("*.html"))}
    css_files = sorted(root.rglob("*.css"))
    inputs = [(file, page.references) for file, page in pages.items()]
    inputs += [(file, css_references(file)) for file in css_files]
    errors = []

    for file, references in inputs:
        for line, value in references:
            location = f"{file.relative_to(root)}:{line}"
            try:
                url = urlsplit(value.strip())
                if url.scheme or url.netloc:
                    continue
                path = unquote(url.path, errors="strict")
                if not path:
                    target = file
                elif path.startswith("/"):
                    target = root / path.lstrip("/")
                else:
                    target = file.parent / path
                target = target.resolve()
                if not target.is_relative_to(root):
                    errors.append(f"{location} : référence hors du dossier publié : {value}")
                    continue
                if target.is_dir():
                    target = (target / "index.html").resolve()
                if not target.is_relative_to(root) or not target.is_file():
                    errors.append(f"{location} : fichier introuvable : {value}")
                elif url.fragment and target.suffix.lower() == ".html":
                    page = pages.get(target) or Page(target)
                    if unquote(url.fragment, errors="strict") not in page.anchors:
                        errors.append(f"{location} : ancre introuvable : {value}")
            except (ValueError, UnicodeError) as error:
                errors.append(f"{location} : référence invalide : {value} ({error})")
    return errors


if __name__ == "__main__":
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("dist")
    issues = validate(root)
    if issues:
        print("\n".join(issues), file=sys.stderr)
        raise SystemExit(1)
    print(f"{root} : liens, ressources et ancres locaux vérifiés.")
