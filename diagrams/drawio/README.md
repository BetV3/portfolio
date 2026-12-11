# Project diagrams (draw.io)

Editable sources for the project-page diagrams. Open any `.drawio` file in app.diagrams.net or the
VS Code Draw.io extension.

Every label restates the text of its project page in `src/data/projects.ts`; when a page changes,
change the matching function in `build_drawio.py` and regenerate:

```
python3 build_drawio.py .              # writes the .drawio files
node render_svg.mjs diagram-x.drawio diagram-x.svg preview.png 740   # needs puppeteer
```

The SVG is draw.io's own export (`Graph.getSvg`), cropped to the background rectangle, with plain
`<text>` elements (no foreignObject), no scripts and no external references. Published copies live in
`public/` as `<name>.<sha256[:8]>.svg`.
