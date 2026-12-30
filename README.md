# Limiter Sim Racing website

## Adding a news story

1. Add a file to `content/news/`, named `YYYY-MM-DD-short-title.md`. Copy an existing one.
2. Run `python3 build.py` (no installs needed). This creates the story's own page at
   `news/short-title/`, and updates `news.html`, `news.js`, `sitemap.xml`.
3. Commit and push.

If you push to `main` with the workflow in `.github/workflows/`, GitHub runs step 2 for you
whenever you change anything in `content/`.

### Story file format

```
---
title: The headline
category: Announcement
excerpt: One or two sentences shown on cards and under the headline.
image: assets/img/wide-front-night.jpg
imageAlt: Describe the image
---

A normal paragraph.

## A sub-heading

- A bullet
- Another bullet

> A pull quote.
> — Name

![Alt text](assets/img/car-side-day.jpg "Optional caption")

[button: Follow on Instagram](https://www.instagram.com/limitersimracing/)
```

`image`, `imageAlt` and `excerpt` are optional. The newest story becomes the lead headline on the home page.
Inside text you can use **bold**, *italic* and [links](https://example.com).

## Other data files

- `season.js`: tracks and results for the NASCAR calendar.
- `news.js` is generated. Do not edit it by hand.

## Partner logos

Logos live in `assets/partners/`. `3m.png`, `goodyear.png` and `sunoco.png` are placeholders.
To use the real ones, save a white logo on a transparent background (PNG) with the same file name over the placeholder. Nothing else needs to change.
