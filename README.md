# portfolio

Personal portfolio site with projects people can try in the browser. One FastAPI service, plain HTML, CSS and JavaScript, no build step. Target address: all-at-once.here.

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

The server needs only Git and Docker. It reads this private repository with a deploy key that cannot write. Packages are installed inside the image, not on the server.

1. Nothing else may use ports 80 and 443 on the server.
2. On the server, make a key with `ssh-keygen -t ed25519` and add the `.pub` file under Settings, Deploy keys, without write access.
3. `git clone git@github.com:RaphaFang/portfolio.git ~/project/portfolio`, then in that folder `docker compose up -d --build`. The site now runs, but only inside the server. To look at it from your own computer: `ssh -L 8080:localhost:8000 admin@SERVER`, then open http://localhost:8080.
4. In Cloudflare, add A records for `@` and `www` with the server's IP address, set to DNS only. Browsers open `.here` addresses with HTTPS only, so the site does not open by name before step 5.
5. `docker compose --profile web up -d --build` also starts Caddy, which gets the HTTPS certificate by itself.

To update: merge to `main`, then on the server, in `~/project/portfolio`:

```bash
git pull && docker compose --profile web up -d --build && docker image prune -f && docker builder prune -af
```

If only the `Caddyfile` changed, also run `docker compose --profile web restart web`. To go back to an older version: `git switch --detach COMMIT`, then the same `docker compose` command. `git switch main` returns to the newest one.

Demo orders are kept in the `data` volume for 24 hours, and Bitcoin prices for about two weeks. Everything else is read-only. Run one copy of the app only, because a DuckDB file allows one writing process.

## Status and open questions

See [`HANDOVER.md`](HANDOVER.md).
