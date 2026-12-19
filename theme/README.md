# AI 462 "Telemetry" theme

One visual identity for every AI 462 surface: Canvas pages, slides.com decks, and the
generated images in `course-assets/`. The idea is a production control room. The course
is about keeping models healthy after they ship, so the palette is built from the status
lights on a monitoring dashboard, and the recurring motif is the ML lifecycle drawn as a
pipeline (data, train, registry, serve, monitor) that loops back into retraining.

## Palette

Each accent has a meaning, and the meaning holds on every surface:

| Role | Name | Dark / slides | Light / Canvas text | Used for |
|------|------|---------------|---------------------|----------|
| Brand, pipeline | Violet | `#6d5dfc` | `#5b4ce0` | Headings rule, links on slides, definitions, the pipeline |
| Healthy | Signal green | `#22c55e` | `#15803d` | Examples that work, "in production", passing checks |
| Warning, drift | Amber | `#f5a524` | `#b7791f` | Activities and labs, drift, things to watch |
| Alert, incident | Red | `#ef4444` | `#c53030` | Failure modes, incidents, deadlines |
| Ink | Night | `#15123a` | `#1b1838` | Dark slides, table headers, H1/H2 text on Canvas |
| Body text | | `#23213f` | `#2d3b45` (Canvas default) | Paragraphs |
| Muted | Slate | `#5d5b7a` | `#5d5b7a` | Captions, dates, secondary lines |
| Panel | | `#201c4e` (on dark) | `#f6f5fe` | Cards, table zebra rows |
| Border | | `#342f6e` (on dark) | `#dddbee` | Card and table borders |
| Light violet | | `#a79dff` | | Violet text and arrows on dark backgrounds |

The status gradient (violet to green to amber to red, left to right) is the signature
stripe: it runs along the bottom of the header, the course card, and the slides.com
progress bar, and the slide title underline is a short four-segment version of it.

## Type

| Use | Web (slides.com, Quarto) | Canvas | Images (make_assets.py) |
|-----|--------------------------|--------|-------------------------|
| Headings | Manrope 700/800 | Lato (Canvas strips webfonts) | Avenir Next Heavy |
| Body | IBM Plex Sans | Lato | Avenir Next |
| Code, kickers, labels | IBM Plex Mono | `Courier New`, monospace | Menlo |

Kickers and box labels are uppercase mono with wide tracking (`// STAGE 03`, `FAILURE MODE`).

## Components (same names on every surface)

| Component | Accent | Label | Purpose |
|-----------|--------|-------|---------|
| Definition | violet | DEFINITION | A term the course relies on |
| In production | green | IN PRODUCTION | How a real team does it; a tool in the wild |
| Lab | amber | LAB | In-class hands-on activity (timer sits to its right) |
| Failure mode | red | FAILURE MODE | What breaks, and how you would notice |
| Takeaway | ink | TAKEAWAY | The one thing to remember from a section |
| Assignment | violet | ASSIGNMENT | Homework pointer on a slide |
| Live demo | green | LIVE DEMO | Instructor demo cue |

Section dividers on slides are dark (Night background) and auto-numbered as pipeline
stages: `STAGE 01`, `STAGE 02`, ... with the status-dot trio (red, amber, green) beside
the kicker.

## Files

- `../course-assets/make_assets.py` - generates `header.png` (Canvas banner), `logo.png`
  (slide corner logo), `course-card.png` (Canvas dashboard card), and `icon.png`
  (square icon). Reads the course code and title from `../course.json`. Edit and re-run;
  never hand-edit the PNGs.
- `canvas-components.html` - copy-paste reference for every Canvas building block
  (headings, quick-link cards, week cards, tables, callouts, collapsible announcements),
  all inline-styled because the Canvas RCE strips `<style>` blocks.
- `slidescom/custom-css.css` - paste once per deck into slides.com deck settings, Style,
  Custom CSS (or save it as a "AI 462 Telemetry" theme). Loads the web fonts, the status
  progress bar, and the component classes.
- `slidescom/tl_slides.py` - Python helpers that emit slides.com slide HTML in this theme
  (title slide, section divider, content slide, title, list, box, code, table, timer).
  Every element carries its class AND the same style inline, because the slides.com API
  strips `<style>` and its own theme selectors outrank plain class rules.
- `slidescom/preview.html` - a static preview of the slide components (open in a browser).

## Images on Canvas

The header and course card are uploaded to Canvas Files, and every page uses the Canvas link:

- Header (`header.png`): `https://willamette.instructure.com/files/3420564/download?download_frd=1`
- Course card (`course-card.png`): `https://willamette.instructure.com/files/3420563/download?download_frd=1`

If you regenerate a PNG, re-upload it to Canvas Files and swap the `src` in every page.
Use `icon.png` wherever a square icon is needed.
