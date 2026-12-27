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

The look, the letters, the glass bar and the moving dots come from Si-Yu Fang's site in the folder above: `site/shared/` and `site/hero.js`. This site reads the same files, so both stay alike.

| Path | What it holds |
| --- | --- |
| `app/content.py` | Name, experience, education, skills and the list of projects |
| `app/templates/projects/` | The text of each project |
| `app/static/panels.js` | The parts you can try |
| `app/static/style.css` | What this site adds to `site/shared/base.css` |
| `app/data/` | Results only. `tools/build_data.py` calculates them from the original files, which are not in this repository. |
| `tools/make_share_images.py` | Makes the pictures that LinkedIn shows for a link |
| `tests/` | Checks pages and links, the parts from the other site, and that the numbers in the text match the data |

Run the tests from the folder above:

```bash
yyw/.venv/bin/python -m pytest -q yyw
```

## Put it online

A merge to `main` does it. GitHub runs the tests of both sites and updates the server. Both sites run in one container: `app/main.py` in the folder above looks at the address and sends `wu.all-at-once.here` here. The steps are in the [README of the repository](../README.md#put-it-online).
