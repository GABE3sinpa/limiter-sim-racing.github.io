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

Logos live in `assets/partners/` as white PNGs on transparent backgrounds. To change one, save the new file over the old one with the same name.

## Settings (`config.js`)

Paste a link into `config.js` and the matching feature switches on across the whole site:
a "Watch live" button (`liveUrl`), Discord, YouTube and Twitch links in the footer, form delivery
(`formEndpoint`, a free Formspree link) and private visitor stats (`goatcounter`).

## Race results

Add a file to `content/results/` named `YYYY-MM-DD-short-title.md`, then run `python3 build.py`:

```
---
race: Daytona 500
date: 2027-03-07
start: 12
finish: 5
laps_led: 8
incidents: 2
excerpt: One sentence summary.
image: assets/img/wide-side-day.jpg
imageAlt: Describe the image
---

Write the race report here.
```

`race` and `date` must match the calendar row in `season.js` exactly. The calendar then fills in the start and finish
and links to the result page.

## Videos in stories

On its own line in a news story or result: `[video: https://www.youtube.com/watch?v=VIDEOID]` or a TikTok video link.

## Garage (setups and paints)

Edit `garage.js`. Setups need a buy link (Gumroad, Stripe Payment Link or Ko-fi) and paints need a download link.

## Calendar file

`limiter-2027-schedule.ics` is rebuilt from `season.js` every time you run `python3 build.py`.
