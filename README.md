# portfolio

Personal portfolio site. Plain HTML, CSS and JavaScript, with no build step.

## View it

Open `index.html` in a browser.

## Change it

| File | What it holds |
| --- | --- |
| `projects.js` | All project text. Edit this for most changes. |
| `index.html` | Name, introduction, education, layout and styles. |
| `media/` | One picture per project, named after the project's `id`. |
| `scripts/` | Redraws the charts and holds the pipeline diagram. |
| `drafts/` | Earlier design demos with sample content. Not part of the site. |

To add a project, add an entry to `projects` in `projects.js` and save its picture as `media/<id>.png`.

## Redraw the charts

```bash
pip install matplotlib
python scripts/make_charts.py path/to/lang_db
```

## Status and open questions

See [`HANDOVER.md`](HANDOVER.md).
