# Design: KisanMitra

Written 2026-11-07 from the built page (`frontend/index.html`). This replaces three looks the owner rejected the same day: the dark green plant version, the misty "Moss Island" version and the indigo handloom version.

## World
A MotionSites hero adapted to the product. A full-screen sunlit glasshouse video sits behind a minimal nav, a pill badge, a big headline and a frosted-glass card; below it, a quiet black-and-white sheet does the work. The glass card is the village search and the pill badge is the language switch, so the farmer's first action is inside the first screen.

## Colour
| Token | Value | Job |
|---|---|---|
| `--ink` / `--text` | #111111 | text, headline |
| `--muted` | #5c5c5c | secondary text |
| `--page` | #eef2ee | ground under the hero |
| `--card` | #ffffff | working sheet |
| `--inset` | #f6f7f4 | weather and result panels |
| `--accent` | #141414 | primary buttons, active language, progress |
| `--border` | #767676 | control edges (3:1 or better) |
| `--good-bg` | #1f7a3a | "good fit" chip only |
| `--turmeric` | #f2b705 | "maybe" chip only |
| `--poor-bg` | #b3261e | "poor fit" chip only |
| `--accent2` | #7a5200 | values and cautions as text |
The video and poster supply all other colour. Status colours always sit beside a word.

## Type
Poppins (Latin and Devanagari) with Hind Guntur for Telugu, loaded from Google Fonts with `display=swap`. Body 18 px / 1.6. Headline `clamp(32px, 5.7vw, 72px)` weight 500, tracking -0.035em for Latin and 0 for Telugu and Hindi, whose line-height is raised to 1.32 or more. Crop name `clamp(2.2rem, 9vw, 3rem)` weight 600. Monospace is used only for latitude and longitude. Numerals are tabular.

## Shape and depth
Pill radius for the language switch, 20 px for the frosted card and the sheet, 10 to 12 px for controls. Card shadow `0 18px 44px -26px rgba(0,0,0,.28)`. The only blur is the frosted card (18 px, saturate 1.15); the video is never blurred or overlaid. Touch targets are 44 px or more; primary buttons 52 px.

## Motion
One entrance: elements rise 18 px and fade in with a 70 ms stagger on an expo-out curve (`--ease: cubic-bezier(.16,1,.3,1)`), and the video fades in over 1.15 s. Everything stops under `prefers-reduced-motion`.

## Video policy
The clip is 17.6 MB. It loads only on viewports 900 px or wider, with no data-saver, on a connection faster than 3G, and with motion allowed; it pauses when scrolled out of view. Phones, slow links and reduced-motion users get the 178 KB poster still. On narrow portrait screens the media is cropped (`object-fit: cover`) instead of stretched.

## Sheet backdrop
Behind the white cards, a faded copy of the hero poster (opacity .35, fixed to the screen, `cover`) replaces the flat `--page` colour. It reuses the poster the hero already loads, so it costs no extra data; the hero covers it at the top, and the cards stay solid white so text contrast is unchanged. `html` keeps `--page` as the fallback and `body` is transparent so the layer shows through.

## Components
Pill language switch, frosted village search with a black Find button and tappable match list, season and soil tiles (radio; the checked tile gets a black border), weather card with a coordinates chip, three woven-free progress segments with the count at their right, verdict chips, factor rows in plain words, details disclosure, black primary and white ghost buttons. No nested cards and no kicker above headings.

## Browser surfaces
Selection is white on black, the caret is ink, focus is a 3 px black ring with a white halo, and range tracks have a visible edge.

## Not done
No independent finish review was run (the shipped reviewer agent was unavailable); `.impeccable/design.json` was not generated; contrast of text laid directly on the live video cannot be measured because the video is cross-origin (a soft white halo helps); the video and poster are hotlinked from the MotionSites CDN and may stop working; dark theme was removed; not tested on a real phone.
