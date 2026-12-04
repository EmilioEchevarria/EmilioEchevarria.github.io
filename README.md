# EmilioEchevarria.github.io

Personal academic website, built with [Quarto](https://quarto.org) and published on GitHub Pages at <https://EmilioEchevarria.github.io>.

## Preview locally

```bash
quarto preview 
```

## Layout

| Path | What it is |
|---|---|
| `_quarto.yml` | Site config: navbar, theme, which files get rendered/copied |
| `theme.scss` | Site colours (navy `#1e2431`, gold `#ffd23f`) and navbar style |
| `index.qmd` | Homepage: the clickable pixel-art room |
| `assets/home.js`, `assets/home.css` | Script and styles for the room (`PREVIEW` flag is at the top of `home.js`) |
| `about.qmd`, `research.qmd`, ... | One file per page; names must match the links in `pixel-homepage/hotspots.json` |
| `pixel-homepage/` | Source of the pixel art. Only `sprites/` and `hotspots.json` are published |
