"""Check homepage numbers and the public site output."""
import argparse
from html import unescape
from html.parser import HTMLParser
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
LOCAL_RESUME = Path.home() / "Documents/New project/resume-master/汪岱原_AI应用开发工程师.yaml"
NUMBER = re.compile(r"\d+(?:[,.]\d+)*%?")
MOBILE = re.compile(r"(?<!\d)(?:\+?86[- .]?)?1[3-9]\d(?:[- .]?\d{4}){2}(?!\d)")
EXTERNAL = re.compile(r"^\s*(?:[a-z][a-z0-9+.-]*:)?//", re.I)
CSS_RESOURCE = re.compile(r"""(?:\burl\(\s*['"]?|@import\s*['"])([^)'";\s]+)""", re.I)
PUBLIC_FILES = (
    "CNAME", ".nojekyll", "assets/favicon.svg", "assets/share.png",
    "resume/wangdaiyuan-resume.pdf", "index.html", "blog/index.html", "rss.xml",
)
CHART_TAGS = {"span", "strong"}


class SitePage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_main = False
        self.in_featured = False
        self.chart_items = []
        self.numbers = []
        self.errors = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "main":
            self.in_main = True
        if tag == "section" and attrs.get("aria-labelledby") == "featured-title":
            self.in_featured = True
        if self.in_main and tag in CHART_TAGS:
            self.chart_items.append((tag, attrs.get("id")))

        rel = (attrs.get("rel") or "").lower().split()
        resource = None
        if tag == "script":
            resource = attrs.get("src")
        elif tag == "link" and (
            {"stylesheet", "modulepreload"}.intersection(rel)
            or ("preload" in rel and attrs.get("as") in {"script", "style", "font"})
        ):
            resource = attrs.get("href")
        if resource and EXTERNAL.match(resource):
            self.errors.append(f"external resource: {resource}")
        if any((attrs.get(name) or "").lower().lstrip().startswith("tel:") for name in ("href", "src")):
            self.errors.append("tel: link")

    def handle_endtag(self, tag):
        if tag == "main":
            self.in_main = False
        if tag == "section":
            self.in_featured = False
        if self.chart_items and self.chart_items[-1][0] == tag:
            self.chart_items.pop()

    def handle_data(self, data):
        if self.in_main and not self.in_featured:
            chart_item = self.chart_items[-1][1] if self.chart_items else None
            self.numbers.extend(
                (self.getpos()[0], number, chart_item) for number in NUMBER.findall(data)
            )


def check_numbers(path, resume, chart, source=False):
    html = path.read_text(encoding="utf-8-sig")
    if source:
        markup = html.split("---", 2)[-1]
        markup = re.sub(r"\{featured\.length[^\n]*", "", markup)
        markup = markup.replace("<BaseLayout", "<main").replace("</BaseLayout>", "</main>")
        html = markup
    page = SitePage()
    page.feed(html)
    page.close()
    if not page.numbers:
        return [f"{path.name}: no homepage numbers found"]
    return [
        f"{path.name}:{line}: number {number!r} is absent from the resume allowlist"
        for line, number, chart_item in page.numbers
        if number not in resume and number not in chart.get(chart_item, ())
    ]


def check_output():
    errors = []
    for name in ("patchgate", "querywitness"):
        if (DIST / name).exists() or (DIST / f"{name}.html").exists():
            errors.append(f"reserved project route in dist: {name}")

    for name in PUBLIC_FILES:
        built, public = DIST / name, ROOT / "public" / name
        if not built.is_file():
            errors.append(f"missing output: {name}")
        elif public.is_file() and built.read_bytes() != public.read_bytes():
            errors.append(f"public asset changed during build: {name}")

    for path in sorted(DIST.rglob("*")):
        if path.suffix not in {".html", ".xml", ".css", ".js", ".svg"}:
            continue
        content = unescape(path.read_text(encoding="utf-8-sig"))
        issues = []
        if MOBILE.search(content):
            issues.append("possible mobile number")
        if path.suffix == ".html":
            page = SitePage()
            page.feed(content)
            page.close()
            issues.extend(page.errors)
        if path.suffix in {".css", ".html", ".svg"}:
            if any(EXTERNAL.match(url) for url in CSS_RESOURCE.findall(content)):
                issues.append("external CSS resource")
        errors.extend(f"{path.relative_to(DIST)}: {issue}" for issue in issues)
    return errors


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("--yaml", type=Path, help="Path to the original resume YAML")
    arguments.add_argument("--source", action="store_true", help="Check homepage source before build")
    args = arguments.parse_args()

    allowed = json.loads((ROOT / "scripts/homepage_numbers.json").read_text(encoding="utf-8"))
    resume = set(allowed["resume"])
    yaml_path = args.yaml or LOCAL_RESUME
    errors = []
    if yaml_path.is_file():
        yaml_numbers = set(NUMBER.findall(yaml_path.read_text(encoding="utf-8-sig")))
        for number in sorted(resume - yaml_numbers):
            errors.append(f"allowlist number {number!r} not found in the source YAML")
    elif args.yaml:
        errors.append(f"specified YAML was not found: {yaml_path}")

    homepage = ROOT / "src/pages/index.astro" if args.source else DIST / "index.html"
    if homepage.is_file():
        errors.extend(check_numbers(homepage, resume, allowed["chart"], source=args.source))
    elif args.source:
        errors.append("missing homepage source")
    if not args.source:
        errors.extend(check_output())

    if errors:
        print("\n".join(errors))
        return 1
    stage = "source" if args.source else "output, reserved paths and privacy"
    print(f"Checked homepage numbers ({stage}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
