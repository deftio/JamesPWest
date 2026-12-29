# James P. West: personal website

A static website for Jim's poetry, reflections and journeys. This is a private preview. It is not deployed, and nothing here changes jamespwest.com.

## See it

Open `site/index.html` in a browser. Or run a local server:

```bash
cd site && python3 -m http.server 8080
```

Then go to http://localhost:8080

## Change it

1. Edit the text in `content/` (see `CONTENT-GUIDE.md`).
2. Run `python3 build.py`. There is nothing to install.
3. Refresh the browser.

## What is where

| Folder | Contents |
|---|---|
| `content/` | Poems, reflections, biography, publications and map places |
| `pages/` | The wording and layout of each page |
| `site/` | The finished website. The `.html` files are generated, so do not edit them |
| `site/assets/` | Styles, fonts, photographs and scripts. Edit these here |
| `originals/` | Untouched copies of the photographs |
| `tools/` | The script that drew the map |
| `dev/` | The original project brief |

The site works without JavaScript. The Journeys map uses [bitwrench](https://github.com/deftio/bitwrench) when it is available.

## Before going public

- Confirm permissions and family details. The list is in `SOURCES.md`.
- Set `"preview": false` in `content/site.json` and rebuild. Until then, every page asks search engines not to index it.
- Publish only the `site/` folder. It works unchanged on Cloudflare Pages (set the output directory to `site`) or any web server. GitHub Pages can only publish a branch's root or `docs/` folder, so it would need a small Actions workflow to publish `site/`.
- Keep this repository private.
