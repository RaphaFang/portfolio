# portfolio

Personal portfolio site with projects people can try in the browser. One FastAPI service, plain HTML, CSS and JavaScript, no build step. Online at https://siyu.all-at-once.here.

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
| `app/main.py` | Finds the project folders and serves everything, and sends `wu.all-at-once.here` to `yyw/` |
| `yyw/` | Lexi Wu's site. See [`yyw/README.md`](yyw/README.md). |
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
3. `git clone git@github.com:si-yu-fang/portfolio.git ~/project/portfolio`, then in that folder `docker compose up -d --build`. The site now runs, but only inside the server. To look at it from your own computer: `ssh -L 8080:localhost:8000 admin@SERVER`, then open http://localhost:8080.
4. In Cloudflare, add A records for `@`, `www`, `siyu` and `wu` with the server's IP address, set to DNS only. Browsers open `.here` addresses with HTTPS only, so the site does not open by name before step 5.
5. `docker compose --profile web up -d --build` also starts Caddy, which gets the HTTPS certificate by itself.

### The second site

[wu.all-at-once.here](https://wu.all-at-once.here) is Lexi Wu's site, in [`yyw/`](yyw/README.md). It runs in the same container and the same program. `app/main.py` looks at the address: names that start with `wu.` get the site in `yyw/`, all others get this one. On your own computer it is at http://wu.localhost:4173 while this site runs.

It takes the look from `site/shared/` and `site/hero.js`, so a change in those files changes both sites. If `yyw/` fails to load, this site stays on.

A name needs an A record in Cloudflare (DNS only) and a place in the first block of the `Caddyfile`. Add it there only when the record exists.

### Updates

GitHub does this by itself (`.github/workflows/deploy.yml`). Every pull request is tested. After a merge to `main` the tests run again, and if they pass, GitHub logs in to the server and runs `scripts/deploy.sh`. Changes in `.md` files alone do not start it. Results are under Actions on GitHub, where Run workflow also starts it by hand.

The login uses its own key. The private part is the repository secret `DEPLOY_KEY`. The public part is one line in `~/.ssh/authorized_keys` on the server, which lets the key do nothing but update the site:

```
restrict,command="cd ~/project/portfolio && git pull --ff-only && exec bash scripts/deploy.sh" ssh-ed25519 AAAA...
```

To do the same by hand, on the server in `~/project/portfolio`: `git pull && bash scripts/deploy.sh`. To go back to an older version, revert the pull request on GitHub and merge that.

Demo orders are kept in the `data` volume for 24 hours, and Bitcoin prices for about two weeks. Everything else is read-only. Run one copy of the app only, because a DuckDB file allows one writing process.

## Status and open questions

See [`HANDOVER.md`](HANDOVER.md).
