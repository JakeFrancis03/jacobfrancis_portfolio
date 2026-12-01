# Jacob Francis — GIS & Planning Portfolio

Source for **https://portfolio.jacobfrancis.com**, a static site built with a small Python script and published by GitHub Pages.

## How it works

```
content/        what the site says (Markdown + YAML)  ← edit here
  site.yml        name, tagline, links, navigation
  projects/       one .md file per project card
  gis-works.yml   ArcGIS & QGIS map gallery
  python.yml      Python Scripts page (scripts live in content/python/)
  pages/          About, Certs & Courses, Writings, Misc
templates/      page layouts (HTML + Jinja)
assets/         css, js, images (assets/img), resume PDF (assets/docs)
scripts/        helper tools (image optimizer)
build.py        turns content/ + templates/ into _site/
```

Every push to `main` runs `.github/workflows/deploy.yml`, which builds the site and publishes it. The build fails, and nothing is published, if a page points at an image or script that doesn't exist.

## Add a project

1. Optimize the images: `python scripts/optimize_images.py path/to/images/` (they're saved to `assets/img/`).
2. Copy any file in `content/projects/` and edit it. The number prefix sets the order on the page:

```markdown
---
title: My New Project
org: Organization or Miami University
role: Job title or course
category: professional        # or academic
cover: My_Cover_Image.jpg     # file in assets/img/
images:
  - { src: My_Cover_Image.jpg, caption: What this image shows }
links:
  - { label: Project documents (Google Drive), url: "https://drive.google.com/..." }
---
One or two paragraphs describing the project.
```

3. Commit and push. The site updates in about a minute.

## Preview locally

```bash
pip install -r requirements.txt
python build.py --serve     # then open http://localhost:8000
```
