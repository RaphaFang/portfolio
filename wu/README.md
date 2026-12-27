# Lexi Wu, portfolio

**[wu.all-at-once.here](https://wu.all-at-once.here)**

My portfolio site: seven projects in data analysis and AI visibility. In most of them you can change something and see what happens to the result.

I have an MSc in Economics and Business Administration, Data-Driven Business Development, from the University of Southern Denmark. Find me on [LinkedIn](https://www.linkedin.com/in/yangyang-wu-09435b321).

![Start page of Discover your AI Visibility](app/static/img/discover-home.jpg)

*Discover your AI Visibility, my thesis as a web service.*

## Projects

| Project | What it is about | Made with |
| --- | --- | --- |
| Which companies does AI name? | I asked four AI models what business buyers ask, 384 times, and counted which companies came up. Master's thesis. | Python, statistics |
| Discover your AI Visibility | A web service that tests what AI models tell a company's buyers, and explains the result. | Go, DuckDB, Docker |
| Checking 116,000 card purchases | Which purchases on a university's payment cards may break its own rules? | SQL, SQLite |
| How people charge at a fast charger | 1,878 charging sessions: how empty drivers arrive, how long they stay, what slows them down. Group of four. | Python, Dash, Plotly |
| What goes with a happy bank customer? | 540 customers rated their bank. Which impressions go with satisfaction and loyalty? Group of four. | R, statistics |
| Who wants to buy green hair products? | A survey in four Nordic countries, tested with regression. Bachelor's dissertation, made by two people. | SPSS |
| Common Tongue | An app idea: read a restaurant menu in your own language. Group of three. | User research, survey |

## Run it

```bash
./run.sh
```

Then open http://localhost:8000. The first run installs what it needs. `PORT=9000 ./run.sh` uses another port.

## How it is built

FastAPI and Jinja2 on the server, plain CSS and JavaScript in the browser, no build step.

The look, the letters, the glass bar and the moving dots come from Si-Yu Fang's site next door, in [`siyu/`](../siyu/README.md). `app/shared/` holds a copy, because each container sees only its own folder. After a change there, `scripts/copy_look.sh` copies it again.

| Path | What it holds |
| --- | --- |
| `app/content.py` | Name, experience, education, skills and the list of projects |
| `app/templates/projects/` | The text of each project |
| `app/static/panels.js` | The parts you can try |
| `app/shared/` | The look, the letters and the moving dots, copied from Siyu's site. Don't edit them here. |
| `app/static/style.css` | What this site adds to them |
| `app/data/` | Results only. `scripts/build_data.py` calculates them from the original files, which are not in this repository. |
| `scripts/make_share_images.py` | Makes the pictures that LinkedIn shows for a link |
| `tests/` | Checks pages and links, the parts from the other site, and that the numbers in the text match the data |

```bash
.venv/bin/python -m pytest -q
```

## Put it online

A merge to `main` does it. GitHub runs the tests, and the server builds the image from the `Dockerfile` here and starts it as the service `wu`. Caddy sends https://wu.all-at-once.here to it. The rest is in the [README of the repository](../README.md).

To try the same image on your own computer:

```bash
docker build -t portfolio-wu . && docker run --rm -p 127.0.0.1:8003:8000 portfolio-wu
```
