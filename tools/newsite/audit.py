"""Audit of the concept pages for the new site: every section on every page, with the components it uses.

Reads the review copies (artifacts/review/<page>.html, the versions shown in the project plan), takes the page body
and lists its sections in order. For each section it records the heading, a short label, and the component classes
used inside it, so repeated patterns can be grouped into page builder blocks.
Writes docs/newsite/audit.json and prints a summary.
Usage: python3 tools/newsite/audit.py
"""
import glob, html, json, os, re
from html.parser import HTMLParser

VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Node:
    def __init__(self, tag, attrs, parent):
        self.tag, self.attrs, self.parent, self.kids, self.text = tag, dict(attrs), parent, [], []

    @property
    def cls(self):
        return (self.attrs.get("class") or "").split()

    def all(self):
        for k in self.kids:
            yield k
            yield from k.all()

    def txt(self):
        return re.sub(r"\s+", " ", "".join(self.text) + " ".join(k.txt() for k in self.kids)).strip()


class Tree(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("root", [], None)
        self.cur = self.root

    def handle_starttag(self, tag, attrs):
        n = Node(tag, attrs, self.cur)
        self.cur.kids.append(n)
        if tag not in VOID:
            self.cur = n

    def handle_endtag(self, tag):
        n = self.cur
        while n is not self.root and n.tag != tag:
            n = n.parent
        if n is not self.root:
            self.cur = n.parent

    def handle_data(self, d):
        if self.cur.tag not in ("style", "script"):
            self.cur.text.append(d)


def sections(main):
    """Top-level content sections: <section> elements not nested in another section, else the root's children."""
    out = []
    def walk(n):
        for k in n.kids:
            if k.tag == "section" or "sec" in k.cls:
                out.append(k)
            elif k.tag not in ("style", "svg", "script"):
                walk(k)
    walk(main)
    return out


def describe(sec):
    comps = {}
    for n in sec.all():
        if n.tag in ("style", "svg", "symbol", "path", "use", "circle", "rect", "g"):
            continue
        for c in n.cls:
            if re.fullmatch(r"[a-z][a-z0-9-]{1,24}", c):
                comps[c] = comps.get(c, 0) + 1
        if n.tag in ("details", "table", "form", "input", "img", "video", "figure", "blockquote"):
            comps["<" + n.tag + ">"] = comps.get("<" + n.tag + ">", 0) + 1
    head = next((n for n in sec.all() if n.tag in ("h2", "h3")), None)
    return {
        "id": sec.attrs.get("id", ""),
        "class": " ".join(sec.cls),
        "heading": head.txt()[:90] if head else "",
        "components": dict(sorted(comps.items(), key=lambda x: -x[1])),
        "words": len(sec.txt().split()),
    }


pages = {}
for f in sorted(glob.glob("artifacts/review/*.html")):
    slug = os.path.basename(f)[:-5]
    t = Tree()
    t.feed(open(f, encoding="utf8").read())
    main = next((n for n in t.root.all() if n.tag == "main"), t.root)
    pages[slug] = [describe(s) for s in sections(main)]

os.makedirs("docs/newsite", exist_ok=True)
json.dump(pages, open("docs/newsite/audit.json", "w"), indent=1, ensure_ascii=False)
total = sum(len(v) for v in pages.values())
print(len(pages), "pages,", total, "sections")
for slug, secs in pages.items():
    print(f"\n## {slug} ({len(secs)})")
    for s in secs:
        top = [k for k in s["components"] if k not in ("sec", "icon", "sr", "eyebrow", "head", "lead", "muted", "x", "k")][:9]
        print(f"  - [{s['class'][:28]}] {s['heading'][:60]!r} :: {' '.join(top)}")
