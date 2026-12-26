# portfolio

Personal portfolio site with projects people can try in the browser. One FastAPI service, plain HTML, CSS and JavaScript, no build step. Target address: raphaelfang.com.

## Run it

```bash
docker compose up --build
```

Then open http://localhost:8000. Without Docker:

```bash
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 4173
```

## Where things are

| Path | What it holds |
| --- | --- |
| `site/projects.js` | The list of projects: name, text, topic, technology, status. Edit this for most changes. |
| `site/index.html`, `site/home.js` | Home page |
| `site/cv.pdf` | The CV behind the button on the home page. Made by `scripts/make_cv.py`, which takes out the phone number. Never add the full CV to this repository. |
| `site/share/` | Pictures shown when a link is shared, made by `scripts/make_share_images.py` |
| `readmes/` | README drafts for the source repositories |
| `site/hero.js` | The dots at the top of the home page. They read their shapes from `site/covers.js`. |
| `site/shared/` | Look and controls shared by every page. Also `plotly.min.js`, which only the full versions of TextTrace and Kolding load. |
| `site/covers.js` | Home page pictures, made by `scripts/make_covers.py` from the projects' own data |
| `projects/<id>/` | One folder per project: page, API and data. See [`projects/README.md`](projects/README.md). |
| `projects/<id>/build_original.py` | Makes the full original pages of Taipei and Kolding from their sources |
| `projects/texttrace/page/full/` | The full version of TextTrace: seven linked views, rebuilt here with FastAPI and Plotly.js |
| `app/main.py` | Finds the project folders and serves everything |
| `app/not_found.html` | The page people see at a wrong address |
| `tests/` | Checks for the whole site. Each project folder has its own tests as well. |

`status` in `site/projects.js` is empty, `new` (small label) or `soon` (grey card without a link).

## Test it

```bash
pip install -r requirements.txt -r requirements-dev.txt
python -m pytest
```

## Remake the home page pictures

Start the site, then run this. It draws them from the projects' own data.

```bash
python scripts/make_covers.py
```

## Put it online

The server needs only Docker and the image. It holds no source code. `scripts/deploy.sh` builds the image for x86 on this computer and sends it over SSH.

1. Nothing else may use ports 80 and 443 on the server.
2. `scripts/deploy.sh admin@SERVER` starts the site, but only inside the server. To look at it: `ssh -L 8080:localhost:8000 admin@SERVER`, then open http://localhost:8080.
3. Point the DNS records of `raphaelfang.com` and `www.raphaelfang.com` to the server.
4. `scripts/deploy.sh admin@SERVER web` also starts Caddy, which gets the HTTPS certificate by itself. Use this command for every update from then on.

The version before stays on the server. How to go back is written at the top of the script.

Demo orders are kept in the `data` volume for 24 hours, and Bitcoin prices for about two weeks. Everything else is read-only. Run one copy of the app only, because a DuckDB file allows one writing process.

## Status and open questions

See [`HANDOVER.md`](HANDOVER.md).
