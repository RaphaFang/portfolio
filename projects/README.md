# How a project folder works

One folder per project. The folder name is the project `id` in `site/projects.js` and must be a valid Python name.

| File | Purpose |
| --- | --- |
| `page/index.html` | The page, served at `/projects/<id>/`. May load `page/page.js` and other files beside it. |
| `page/report.pdf` | Optional report. Names and emails of other people are removed. |
| `router.py` | Optional. Exposes `router = APIRouter()`, served at `/api/<id>/`. Pass `lifespan=` for background work. |
| `original.py` | Optional. The full original app: its `app` is served under its `PATH`. Made or explained by `build_original.py`. |
| `page/full.html`, `page/full/` | Optional. A full version that was rebuilt for this site, with its own scripts and styles. Only TextTrace has one. |
| `page/full.webp` | Optional. Picture of the full page, 1600 by 1000, inside `<a class="leave">` on the project page. |
| `build_data.py` | Rebuilds `data.duckdb` from the source repository. Takes the source path as an argument. |
| `data.duckdb` | Small, read-only results. Never raw personal data. |

## Page template

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Name</title><link rel="stylesheet" href="/shared/base.css"></head>
<body data-project="ID"><main>
<header id="head"></header>
<section class="demo"><h2>Try it</h2> … </section>
<section><h2>…</h2> … </section>
</main>
<script src="/projects.js"></script><script src="/shared/glass.js"></script><script src="/shared/page.js"></script><script src="page.js"></script>
</body></html>
```

`page.js` fills the header and the bottom bar. The home page picture comes from `scripts/make_covers.py`: add a function there for a new project. Then run `scripts/make_share_images.py`, which makes the picture for shared links and writes the tags in the page.

## Rules

- Use the classes in `site/shared/base.css` (`panel`, `group`, `cols`, `stats`, `big`, `seg`, `field`, `switch`, `btn`, `note`, `tbl`, `svg.chart`, `key`). Add page CSS only for what is missing. No other CSS or JS libraries, no web fonts, no CDN. One exception: full versions may load `/shared/plotly.min.js` (4.8 MB). Project pages may not.
- Glass is only for the floating bar. No gradients, glows, emoji, coloured blocks or decorative icons. Colour means something: white (black in the light theme) is interactive or the main series, red the second series.
- Works at 375 px wide, in light and dark, with a keyboard, and with reduced motion. No sideways page scroll.
- Plain, short English in the first person. Say what the thing does and what its limits are. No slogans and no em dashes.
- Every figure comes from the source repository or report. Never invent a result, a role or a quote. If a demo is a lighter version of the original, say so on the page.
- Errors from the API show a short message on the page, not a blank area.
