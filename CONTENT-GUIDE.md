# Content guide

After any change, run `python3 build.py` and refresh the browser.

## Add a poem

Create a text file in `content/poems/`, such as `hope.md`:

```text
---
title: Hope
source: Wayward Toward Oneness
order: 3
---
First line of the poem
    An indented line
Third line

A blank line starts a new stanza
```

Line breaks, blank lines and leading spaces are kept as typed.

These lines are optional. Leave out any that do not apply:

| Line | Purpose |
|---|---|
| `source:` | The collection it comes from |
| `date:` | When it was written |
| `commentary:` | A few words from Jim about the poem, on one line |
| `photo:` and `photo_alt:` | A file in `site/assets/images/` and a short description of it |
| `photo_caption:` | Caption for the photograph |
| `audio:` | A recording in `site/assets/audio/`, such as `hope.mp3` |
| `order:` | Position on the page, lowest first |
| `featured: yes` | Shows the poem on the homepage. Use it on one poem only |

An "In His Own Voice" page appears in the menu once a poem has a recording.

A file whose name starts with `_` is ignored, which is handy for drafts.

## Add a reflection

Create a file in `content/reflections/` in the same way. Leave a blank line between paragraphs. Use `## ` for a heading, `*word*` for italics and `[words](https://address)` for a link. The existing file shows the optional `kicker:`, `link:` and `link_text:` lines.

## Main photograph

- Caption: fill in `"main_photo_caption"` in `content/site.json`. While it is empty, no caption shows.
- Replacement: swap `main-photo.jpg` (1024 pixels wide) and `main-photo-640.jpg` in `site/assets/images/`. Then update the size and description in `main_photo()` in `build.py`.

## Everything else

- Biography: `content/biography.md`
- Publications: `content/publications.json`. Any `type` works, including Books, Academic papers and Essays
- Map: `content/places.json`
- Homepage, Journeys and other page text: `pages/`

## To ask Jim

- What is the main photograph? Who is in it, where, when, and why does it matter to him?
- Which poems should appear? Titles in the book include Appreciation, Reality, Honesty, Wayward, Oneness, Sound Economics, Beyond Every Measure, Perspective, Hope, Unity, Skipping stones, When Light Bends and The Most Beautiful.
- Would he like to include "Profit" from *Wayward: Selected Poems*? The SNDT conference report prints it in full.
- Who published *Wayward: Selected Poems* in 2010?
- Would he record himself reading a poem or two?
- Are he and Ruhi comfortable with the family details?
- Would he like a way for readers to write to him?
- Would he like to write on any of these themes: genuine prosperity, economics and ethics, individual and collective progress, unity, or lifelong learning?
