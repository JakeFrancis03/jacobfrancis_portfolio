"""Build the portfolio site into _site/.

    python build.py            # build once
    python build.py --serve    # build, then preview at http://localhost:8000

Content lives in content/ (Markdown + YAML), layout in templates/,
and styles/images/documents in assets/. Nothing in _site/ should be
edited by hand: it is regenerated on every build.
"""
import argparse
import html as htmllib
import datetime as dt
import http.server
import re
import shutil
import sys
from functools import partial
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import PythonLexer

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"
IMG = ROOT / "assets" / "img"

MD_EXT = ["tables", "attr_list", "md_in_html", "sane_lists", "smarty"]
errors: list[str] = []


def load_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_md(path):
    """Return (frontmatter dict, html body) for a Markdown file."""
    text = path.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.S)
    if m:
        meta = yaml.safe_load(m.group(1)) or {}
        text = text[m.end():]
    return meta, markdown.markdown(text, extensions=MD_EXT)


def check_img(name, where):
    if name and not (IMG / name).exists():
        errors.append(f"{where}: image '{name}' not found in assets/img/")


def slug_from(path):
    return re.sub(r"^\d+-", "", path.stem)


def load_projects():
    projects = []
    for f in sorted((CONTENT / "projects").glob("*.md")):
        meta, body = read_md(f)
        meta.update(slug=slug_from(f), body=body)
        meta["excerpt"] = htmllib.unescape(re.sub(r"<[^>]+>", "", body)).strip()
        check_img(meta.get("cover"), f.name)
        for im in meta.get("images", []):
            check_img(im["src"], f.name)
        projects.append(meta)
    for i, p in enumerate(projects):
        p["prev"] = projects[i - 1] if i > 0 else None
        p["next"] = projects[i + 1] if i < len(projects) - 1 else None
    return projects


def load_python():
    data = load_yaml(CONTENT / "python.yml")
    fmt = HtmlFormatter(nowrap=False, cssclass="code")
    for g in data["groups"]:
        for s in g["scripts"]:
            src = CONTENT / "python" / s["file"]
            if not src.exists():
                errors.append(f"python.yml: script '{s['file']}' not found in content/python/")
                continue
            code = src.read_text(encoding="utf-8")
            s["html"] = highlight(code, PythonLexer(), fmt)
            s["lines"] = code.count("\n") + 1
    return data, fmt.get_style_defs(".code")


def build():
    site = load_yaml(CONTENT / "site.yml")
    site["year"] = dt.date.today().year
    check_img(site.get("headshot"), "site.yml")

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=select_autoescape(["html"]))
    env.globals.update(site=site)
    env.globals["icon"] = env.get_template("icons.html").module.icon

    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / "projects").mkdir(parents=True)
    shutil.copytree(ROOT / "assets", OUT / "assets")
    (OUT / "assets" / "python").mkdir()
    for f in (CONTENT / "python").glob("*.py"):
        shutil.copy(f, OUT / "assets" / "python" / f.name)

    def render(template, dest, root=None, **ctx):
        root = "../" * dest.count("/") if root is None else root
        html = env.get_template(template).render(root=root, page_path=dest, **ctx)
        (OUT / dest).write_text(html, encoding="utf-8")

    projects = load_projects()
    gis = load_yaml(CONTENT / "gis-works.yml")
    for g in gis["groups"]:
        for it in g["items"]:
            check_img(it["src"], "gis-works.yml")
    python, code_css = load_python()
    (OUT / "assets" / "css" / "code.css").write_text(code_css, encoding="utf-8")

    pages = {}
    for f in (CONTENT / "pages").glob("*.md"):
        meta, body = read_md(f)
        for src in re.findall(r'src="assets/img/([^"]+)"', body):
            check_img(src, f.name)
        if "<!-- experience -->" in body:
            body = body.replace("<!-- experience -->", env.get_template("experience.html").render())
        if "<!-- courses -->" in body:
            courses = sorted(load_yaml(CONTENT / "courses.yml"), key=lambda c: (c["class"].split()[0], int(c["class"].split()[1]) if len(c["class"].split()) > 1 else 0))
            body = body.replace("<!-- courses -->", env.get_template("courses.html").render(courses=courses))
        if "<!-- extracurriculars -->" in body:
            body = body.replace("<!-- extracurriculars -->", env.get_template("experience.html").render(items=site["extracurriculars"]))
        pages[f.stem] = dict(meta, body=body)

    n_maps = sum(len(g["items"]) for g in gis["groups"])
    n_py = sum(len(g["scripts"]) for g in python["groups"])
    academic = [
        dict(title="ArcGIS & QGIS Works", href="gis-works.html", icon="map", count=f"{n_maps} maps & apps",
             desc="Cartography, spatial analysis, and dashboards from GIS coursework and Esri MOOCs.", thumb="GIS_GEO441_Cholera_HeatMap.jpg"),
        dict(title="Writings & Reports", href="writings.html", icon="doc", count="Précis & course reports",
             desc="Written work on urban renewal, housing policy, and planning history.", thumb=None),
        dict(title="Python Scripts", href="python.html", icon="code", count=f"{n_py} scripts",
             desc="ArcPy geoprocessing workflows and Python fundamentals from GEO 443.", thumb=None),
        dict(title="Misc. Academic Work", href="misc.html", icon="grid", count="Design & statistics",
             desc="Adobe Creative Cloud design work, a GIS tutorial video, and STA 261.", thumb="Misc_IMS259_Design_1.jpg"),
    ]
    env.globals.update(academic=academic)

    render("home.html", "index.html", projects=projects)
    render("projects.html", "projects.html", projects=projects)
    for p in projects:
        render("project.html", f"projects/{p['slug']}.html", p=p)
    render("academic.html", "academic.html")
    render("gallery.html", "gis-works.html", g=gis)
    render("python.html", "python.html", py=python)
    render("page.html", "about.html", page=pages["about"])
    render("page.html", "certs.html", page=pages["certs"])
    render("page.html", "writings.html", page=pages["writings"], more=True)
    render("page.html", "misc.html", page=pages["misc"], more=True)
    render("404.html", "404.html", root="/")  # served from any path

    host = site["url"].split("://", 1)[-1].strip("/")
    (OUT / "CNAME").write_text(host + "\n")
    (OUT / ".nojekyll").write_text("")

    if errors:
        print("Build finished with problems:")
        for e in errors:
            print("  -", e)
        sys.exit(1)
    n = len(list(OUT.rglob("*.html")))
    print(f"Built {n} pages into {OUT.relative_to(ROOT)}/")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--serve", action="store_true")
    args = ap.parse_args()
    build()
    if args.serve:
        handler = partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Preview at http://localhost:8000  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()
