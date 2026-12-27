"""Draws the home page pictures from the projects' own data and writes site/covers.js.

One picture says one thing: no axes, no controls, one line of text below it.
Start the site first, then: python scripts/make_covers.py [http://127.0.0.1:4173]
"""

import datetime as dt
import json
import math
import pathlib
import re
import sys
import urllib.request

import duckdb

ROOT = pathlib.Path(__file__).resolve().parent.parent
BASE = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:4173"
W, H, PAD = 480, 290, 8


def get(path, body=None):
    data = json.dumps(body).encode() if body else None
    request = urllib.request.Request(
        BASE + "/api/" + path, data, {"Content-Type": "application/json"}
    )
    return json.load(urllib.request.urlopen(request, timeout=30))


def scale(xs, ys, top=PAD, bottom=H - PAD):
    """Functions that place a value on the picture."""
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    return lambda v: round(
        PAD + (v - x0) / (x1 - x0) * (W - 2 * PAD), 1
    ), lambda v: round(bottom - (v - y0) / (y1 - y0) * (bottom - top), 1)


def path(points):
    return "M" + "L".join(f"{x} {y}" for x, y in points)


def svg(inner):
    return f'<svg viewBox="0 0 {W} {H}" aria-hidden="true">{inner}</svg>'


def dots(points, r=5):
    return "".join(
        f'<circle class="mark" cx="{x}" cy="{y}" r="{r}"/>' for x, y in points
    )


def reports():
    line = lambda x, y, w, c="grey": (
        f'<rect class="{c}" x="{x}" y="{y}" width="{w}" height="8" rx="4"/>'
    )
    page = [150, 126, 158, 98, 0, 158, 146, 120, 0, 152, 134, 158, 74]
    lines = "".join(
        line(34, 34 + 18 * i, w, "hot" if i in (5, 6, 7) else "grey")
        for i, w in enumerate(page)
        if w
    )
    return svg(
        f'<rect class="sheet" x="8" y="8" width="210" height="274" rx="14"/>{lines}'
        '<path class="thin" d="M206 146H262"/><path class="thin" d="M255 139l7 7-7 7"/>'
        '<text class="say" x="280" y="118">Are assets pledged</text><text class="say" x="280" y="140">as security?</text><text class="big" x="278" y="188">Yes</text>'
    )


def texttrace():
    """The start of the example written by AI. The colour of a word is how hard it pushes the answer."""
    from PIL import ImageFont

    page = (ROOT / "projects/texttrace/page/page.js").read_text()
    text = re.search(r"\nai:\{.*?text:`(.*?)`", page, re.S)[1].replace("\\n", "\n")
    d = get("texttrace/read", {"text": text})
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 23)
    top = sorted(map(abs, d["push"]))[int(len(d["push"]) * 0.95)]
    x, y, words, bars = PAD, 34, "", ""
    for word, push in zip(d["words"], d["push"]):
        w = round(font.getlength(word), 1)
        if x + w > W - PAD:
            x, y = PAD, y + 41
        if y > H - 8:
            break
        side, strong = "mark" if push > 0 else "hot", min(1, abs(push) / top)
        words += (
            f'<rect class="{side}" fill-opacity="{0.06 + 0.4 * strong:.2f}" x="{x - 3:.1f}" y="{y - 23}" width="{w + 6:.1f}" height="31" rx="6"/>'
            f'<text class="word" x="{x:.1f}" y="{y}" textLength="{w}">{word}</text>'
        )
        # For the dots at the top of the home page: a word is a row of dots, grey if it says little
        bars += f'<rect class="{side if strong > 0.3 else "grey"}" x="{x:.1f}" y="{y - 12}" width="{w}" height="8" rx="4"/>'
        x += w + 10
    return svg(words), svg(bars)


def diabetes():
    # The page's starting answers: 245 of 442 people with a similar score had diabetes
    share = 245 / 442
    n = round(share * 100)
    return svg("".join(f'<circle class="{"full" if i < n else "grey"}" cx="{114 + i % 10 * 28}" cy="{19 + i // 10 * 28}" r="10"/>' for i in range(100)))


def bitcoin():
    rows = [r for r in get("bitcoin/windows?minutes=15")["rows"] if r[1]]
    x, y = scale([r[0] for r in rows], [r[1] for r in rows], 24, H - 40)
    p = [(x(r[0]), y(r[1])) for r in rows]
    day = dt.datetime.fromtimestamp(rows[-1][0] / 1000)
    return svg(
        f'<path class="area" d="{path(p)}L{p[-1][0]} {H}L{p[0][0]} {H}Z"/><path class="line" d="{path(p)}"/>'
    ), f"{day.day} {day:%B %Y}"


def kolding():
    h = get("kolding/day?date=2026-04-10")["hours"]
    x, y = scale([0, 23], [r[k] for r in h for k in ("upper", "lower", "occupancy")], 14)
    band = [(x(r["hour"]), y(r["upper"])) for r in h] + [
        (x(r["hour"]), y(r["lower"])) for r in reversed(h)
    ]
    p = [(x(r["hour"]), y(r["occupancy"])) for r in h]
    return svg(
        f'<path class="area" d="{path(band)}Z"/><path class="line" d="{path(p)}"/>'
        + dots([p[r["hour"]] for r in h if r["unusual"]], 7)
    )


def taipei():
    """The 58 sights at their places on the map. Used by the dots at the top of the home page."""
    with duckdb.connect(str(ROOT / "projects/taipei/data.duckdb"), read_only=True) as db:
        at = db.execute("select lng, lat from attraction").fetchall()
    # One degree of longitude is shorter than one of latitude this far north
    east, north = [a * math.cos(math.radians(25)) for a, _ in at], [b for _, b in at]
    size = min((W - 40) / (max(east) - min(east)), (H - 20) / (max(north) - min(north)))
    mid = lambda v: (min(v) + max(v)) / 2
    spots = [(round(W / 2 + (a - mid(east)) * size, 1), round(H / 2 - (b - mid(north)) * size, 1)) for a, b in zip(east, north)]
    return svg("".join(f'<circle class="full" cx="{x}" cy="{y}" r="4.5"/>' for x, y in spots)), len(at)


def bodyfat():
    waist = list(range(71, 127, 5))
    fit = [
        get(
            "bodyfat/predict",
            {"sex": "M", "height": 178, "abdomen": w, "age": 43, "wrist": 18.3},
        )
        for w in waist
    ]
    low, high = (
        [f["estimate"] - f["margin"] for f in fit],
        [f["estimate"] + f["margin"] for f in fit],
    )
    x, y = scale(waist, low + high)
    band = [(x(w), y(v)) for w, v in zip(waist, high)] + [
        (x(w), y(v)) for w, v in reversed(list(zip(waist, low)))
    ]
    return svg(
        f'<path class="area" d="{path(band)}Z"/><path class="line" d="{path([(x(w), y(f["estimate"])) for w, f in zip(waist, fit)])}"/>'
    )


def genes():
    c = get("genes/curve/HALLMARK_ALLOGRAFT_REJECTION")
    pts = c["points"]
    x, y = scale([0, c["ranked_genes"]], [e for _, e in pts], PAD, H - 62)
    p = [(x(r), y(e)) for r, e in pts]
    kept = p[:1] + [b for a, b in zip(p, p[1:]) if b != a]
    ticks = "".join(f"M{x(r)} {H - 40}v32" for r in c["ranks"])
    return svg(
        f'<path class="thin" d="M{PAD} {y(0)}H{W - PAD}"/><path class="line" d="{path(kept)}"/><path class="ticks" d="{ticks}"/>'
    )


def lifeexpectancy():
    s = get("lifeexpectancy/series/fin?kind=short&threshold=3&until=2019")
    assert s["years"][0] == 1800 or s["years"][0] == 1801, s["years"][0]
    x, y = scale(s["years"], s["values"], 14, H - 14)
    at = dict(zip(s["years"], [(x(a), y(b)) for a, b in zip(s["years"], s["values"])]))
    return svg(
        f'<path class="line" d="{path(at.values())}"/>'
        + dots([at[u] for u in s["unusual"]])
    )


price, day = bitcoin()
sights, n_sights = taipei()
photo = next(
    p
    for p in json.loads((ROOT / "projects/taipei/photos.json").read_text())
    if p["file"] == "File:Dadaocheng Wharf.jpg"
)
coloured, rows_of_words = texttrace()
covers = {
    "reports": [reports(), "A question, the answer, and the passage it came from."],
    "texttrace": [
        coloured,
        "The start of a text by AI. Red words sound like AI, grey words sound human.",
        rows_of_words,
        "Each group of dots is a word in a text by AI. Red sounds like AI, the other thick groups sound human.",
    ],
    "diabetes": [
        diabetes(),
        "Of 100 people with a similar score, about 55 had diabetes.",
    ],
    "bitcoin": [
        price,
        f"The average price every 10 seconds, over 15 minutes on {day}.",
    ],
    "kolding": [
        kolding(),
        "Simulated parking on 10 April 2026. The band is a normal day, the red dots are unusual hours.",
    ],
    "taipei": [
        f'<img src="{photo["photo"]}" alt="" width="960" height="600" loading="lazy">',
        f"Dadaocheng Wharf. Photo: {photo['author']}, {photo['licence']}.",
        sights,
        f"{n_sights} sights, each at its place on the map.",
    ],
    "bodyfat": [
        bodyfat(),
        "A bigger waist means more body fat. The band holds 95 in 100 men.",
    ],
    "genes": [
        genes(),
        "Each short line is one gene of the set. Most sit at the right end of the ranking.",
    ],
    "lifeexpectancy": [
        lifeexpectancy(),
        "Finland since 1800. The red dots are unusual years.",
    ],
}
text = (
    "/* Made by scripts/make_covers.py from the projects' own data. [picture, text below it, picture and text for the dots at the top if they differ] */\nconst covers="
    + json.dumps(covers, ensure_ascii=False, indent=0)
    + ";\n"
)
(ROOT / "site/covers.js").write_text(text)
print({k: len(v[0]) for k, v in covers.items()})
