"""Makes the static copy of the full hackathon dashboard in page/original/.

Usage: python -m projects.kolding.build_original PATH_TO/refactored_v2
Runs the original Python code once and stores its answers as JSON, so the site needs no pandas and no AI model.
What is different from the original: no AI chat or AI texts, no embedded Google forms, no municipality logo,
the "LIVE DATA" labels say what the data really is, the large photos had no known licence
and are replaced by photos of Kolding castle from Wikimedia Commons (linked, not stored), and a line at the top explains what the page is.
"""
import importlib
import json
import pathlib
import re
import shutil
import sys
import types

import pandas as pd
import plotly
from PIL import Image

src, out = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(__file__).parent / "page/original"
shutil.rmtree(out, ignore_errors=True)
(out / "data").mkdir(parents=True)
(out / "assets").mkdir()

# 1. The answers of the original backend
sys.path.insert(0, str(src / "backend"))
sys.dont_write_bytecode = True
sys.modules["ollama"] = types.ModuleType("ollama")  # the AI model is not used here
analysis, parking, forecast = (importlib.import_module(f"services.{n}") for n in ("analysis", "parking", "forecast"))
dump = lambda name, d: (out / "data" / f"{name}.json").write_text(json.dumps(d, separators=(",", ":"), ensure_ascii=False))
for name, f in {"overview": analysis.get_overview, "movement": analysis.get_movement, "stay": analysis.get_stay, "forecast": forecast.get_forecast_data}.items():
    dump(name, f())

template = None


def plain(x):
    """plotly packs numbers as base64. Plain lists are easier to check and zip better."""
    if isinstance(x, dict):
        if set(x) >= {"bdata", "dtype"}:
            import base64
            import numpy as np
            return [None if v != v else round(float(v), 4) for v in np.frombuffer(base64.b64decode(x["bdata"]), x["dtype"])]
        return {k: plain(v) for k, v in x.items()}
    return [plain(v) for v in x] if isinstance(x, list) else x


def figures(day):
    global template
    made = {"parking": plain(parking.get_parking_analytics(day)), "traffic": plain(parking.get_congestion_analytics(day))}
    for f in made.values():
        template = f["layout"].pop("template", None) or template
    return made


days = sorted(set(map(str, parking.df_cum["date"])) & set(map(str, parking.df_congestion["date"])))
special = {str(d) for d in parking.event_dates_set}
dump("days", {d: figures(d) for d in days})
# Days after the data only have the normal range, and there are four kinds of them
later = [d.date().isoformat() for d in pd.date_range("2026-05-09", "2026-12-31")]
kind = lambda d: ("weekend" if pd.Timestamp(d).dayofweek >= 5 else "weekday") + ("_special" if d in special else "_regular")
dump("later", {k: figures(next(d for d in later if kind(d) == k)) for k in sorted({kind(d) for d in later})})
dump("about", {"special": sorted(d for d in special if d > days[-1]), "first": days[0], "last": days[-1], "template": template})

# 2. Pages
plotly_js = pathlib.Path(plotly.__file__).parent / "package_data/plotly.min.js"
shutil.copy(plotly_js, pathlib.Path(__file__).parents[2] / "site/shared/plotly.min.js")  # TextTrace uses it too
NOTE = ('<div class="copy-note">Hackathon project. This is not an official site of Kolding Municipality. The data runs from 9 February to 8 May 2026, '
        'and parking use is simulated. The AI chat of the original is left out. <a href="/projects/kolding/">Back to the project page</a></div>')
CSS = '''<link rel="stylesheet" href="/shared/fonts.css"><style>.copy-note{background:#17324d;color:#fff;font:500 14px/1.45 Inter,system-ui,sans-serif;padding:10px 20px;text-align:center}.photo-by{margin:0;padding:18px 20px;text-align:center;font:400 14px/1.5 Inter,system-ui,sans-serif;color:#5b6675}.photo-by a{color:inherit}.copy-note a{color:#fff;text-decoration:underline;white-space:nowrap}
.navbar{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px 24px;height:auto}.nav-left{display:none}.nav-center{text-align:left}.nav-right{display:flex;flex-wrap:wrap;gap:4px 22px;margin:0}
.parking-hero .hero-content{background:rgba(23,50,77,.82);padding:28px 32px;margin-left:65px;border-radius:20px}.parking-hero .hero-content>*{margin-left:0;margin-right:0}
@media(max-width:768px){.navbar{padding:14px 20px!important;position:static}.nav-center h1{font-size:34px}.nav-right{justify-content:flex-start}section[class*=hero]{height:380px!important;padding:20px!important;box-sizing:border-box}
.hero-content{max-width:100%!important;margin:0!important}.hero-content h1{font-size:34px!important;line-height:1.15!important}.hero-content p{font-size:16px!important}.live-badge{display:none}.parking-main-card,.forecast-card{padding:20px 12px!important}}</style>'''
# page: old photo, new photo, its page on Commons, author, licence, link to the licence
PHOTOS = {
    'index': ('banner.jpg', 'https://upload.wikimedia.org/wikipedia/commons/thumb/8/8b/Kolding_-_Koldinghus3.JPG/1920px-Kolding_-_Koldinghus3.JPG',
        'https://commons.wikimedia.org/wiki/File:Kolding_-_Koldinghus3.JPG', 'Hubertus', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0'),
    'city': ('nice_pic.jpeg', 'https://upload.wikimedia.org/wikipedia/commons/thumb/1/1c/Koldinghus_set_fra_vejen.jpg/1920px-Koldinghus_set_fra_vejen.jpg',
        'https://commons.wikimedia.org/wiki/File:Koldinghus_set_fra_vejen.jpg', 'Charlotteshj', 'CC0', 'http://creativecommons.org/publicdomain/zero/1.0/deed.en'),
    'forecast': ('forecast_banner.jpg', 'https://upload.wikimedia.org/wikipedia/commons/thumb/e/e0/Koldinghus_-_Old_castle_in_Kolding_-_Denmark_017.jpg/1920px-Koldinghus_-_Old_castle_in_Kolding_-_Denmark_017.jpg',
        'https://commons.wikimedia.org/wiki/File:Koldinghus_-_Old_castle_in_Kolding_-_Denmark_017.jpg', 'S.Juhl', 'CC BY-SA 3.0', 'https://creativecommons.org/licenses/by-sa/3.0'),
    'kolding_quest': ('kc.png', 'https://upload.wikimedia.org/wikipedia/commons/thumb/2/26/Koldinghus_2018_01.jpg/1920px-Koldinghus_2018_01.jpg',
        'https://commons.wikimedia.org/wiki/File:Koldinghus_2018_01.jpg', 'Nirmal Dulal', 'CC BY-SA 4.0', 'https://creativecommons.org/licenses/by-sa/4.0'),
}
used = set()
for page in ("index", "city", "parking", "forecast", "kolding_quest"):
    s = (src / f"frontend/{page}.html").read_text()
    s = re.sub(r'<link[^>]*?fonts\.(googleapis|gstatic)\.com[^>]*?>', "", s, flags=re.S)
    s = s.replace("https://cdn.plot.ly/plotly-2.35.2.min.js", "/shared/plotly.min.js").replace('<script src="/shared/plotly.min.js"></script>', '<script src="/shared/plotly.min.js"></script><script src="plotly-2.js"></script>')
    s = re.sub(r'<div class="nav-left">.*?</div>', '<div class="nav-left"></div>', s, flags=re.S)
    s = re.sub(r'\s*<a href="event\.html">.*?</a>', "", s)
    s = re.sub(r'<button\s+id="chat-toggle".*?(?=<script)', "", s, flags=re.S)
    s = re.sub(r'<!-- ── Survey.*?</section>', "", s, flags=re.S)
    s = re.sub(r'<div\s+class="smart-card ai-card">.*?</p>\s*</div>', "", s, flags=re.S)
    s = s.replace("LIVE DATA", "FEB TO MAY 2026", 1).replace("LIVE DATA", "SIMULATED", 1)
    s = re.sub(r'<!-- AI \+ INSIGHT -->.*?(?=</section>)', "", s, flags=re.S)
    s = re.sub(r'<div class="insight-box">.*?</p>\s*</div>', "", s, flags=re.S)
    s = re.sub(r"Real-time parking access, EV charging and mobility support across the city\.", "Parking use and street traffic, hour by hour.", s)
    s = re.sub(r"AI-powered (\w)", lambda m: m[1].upper(), s)
    s = s.replace("</head>", CSS + '<link rel="icon" href="/favicon.svg"></head>', 1).replace("<body>", "<body>" + NOTE, 1)
    if page in PHOTOS:
        old, photo, about, author, licence, terms = PHOTOS[page]
        s = s.replace("assets/" + old, photo)
        by = f'Photo at the top: <a href="{about}">{author}</a>, ' + (f'<a href="{terms}">{licence}</a>' if terms else licence) + ", Wikimedia Commons"
    else:
        by = 'Map at the top: © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    s = s.replace("</body>", f'<p class="photo-by">{by}</p></body>')
    used |= set(re.findall(r"assets/([\w.-]+)", s))
    (out / f"{page}.html").write_text(s)
css = (src / "frontend/styles.css").read_text()
for old, photo, *_ in PHOTOS.values():
    css = css.replace("assets/" + old, photo)
css = re.sub(r"@import[^;]*googleapis[^;]*;", "", css)
used |= set(re.findall(r"assets/([\w.-]+)", css))

# 3. Pictures, made smaller. Both formats keep their name with a new ending.
renamed = {}
for name in sorted(used):
    if (src / "frontend/assets" / name).exists():
        im = Image.open(src / "frontend/assets" / name).convert("RGB")
        im.thumbnail((1800, 1800))
        renamed[name] = pathlib.Path(name).stem + ".webp"
        im.save(out / "assets" / renamed[name], quality=80)
    else:
        print("missing in the original:", name)
for f in list(out.glob("*.html")):
    s = f.read_text()
    for a, b in renamed.items():
        s = s.replace("assets/" + a, "assets/" + b)
    f.write_text(s)
for a, b in renamed.items():
    css = css.replace("assets/" + a, "assets/" + b)
(out / "styles.css").write_text(css)

# 4. The three heatmaps each held a full copy of plotly. They share one now.
(out / "plotly_heatmaps").mkdir()
for f in (src / "frontend/plotly_heatmaps").glob("*.html"):
    s = re.sub(r'<script type="text/javascript">/\*\*\s*\* plotly\.js.*?</script>', lambda m: '<script src="/shared/plotly.min.js"></script>', f.read_text(), count=1, flags=re.S)
    (out / "plotly_heatmaps" / f.name).write_text(s)

# 5. Script: same functions, but the data comes from the files above
js = (src / "frontend/app.js").read_text()
for a, b in (("`${API}/overview`", '"data/overview.json"'), ("`${API}/movement`", '"data/movement.json"'), ("`${API}/stay`", '"data/stay.json"'), ("`${API}/forecast-data`", '"data/forecast.json"')):
    assert js.count(a) == 1, a
    js = js.replace(a, b)
for name, key, part in (("loadParkingAnalysis", "parkingChart", "parking"), ("loadCongestionAnalysis", "congestionChart", "traffic")):
    start = js.index(f"async function {name}")
    end = js.index("\n}\n", start) + 3
    js = js[:start] + f'''async function {name}(date) {{
    const fig = await dayFigure(date || document.getElementById("parkingDate").value || "2026-02-14", "{part}");
    Plotly.newPlot("{key}", fig.data, fig.layout, {{ responsive: true, displayModeBar: false }});
}}
''' + js[end:]
for name in ("loadInsight", "loadCityInsight", "loadParkingInsight", "loadForecastInsight"):
    start = js.index(f"async function {name}")
    end = js.index("\n}\n", start) + 3
    js = js[:start] + f"function {name}() {{}} // the AI texts are not part of this copy\n" + js[end:]
js = js.replace('const API = "http://127.0.0.1:8000";', '''// Static copy: build_original.py stored the answers of the Python backend as files
let stored;
async function dayFigure(date, part) {
    stored ||= Promise.all(["days", "later", "about"].map(n => fetch(`data/${n}.json`).then(r => r.json())));
    const [days, later, about] = await stored;
    const weekend = [0, 6].includes(new Date(date + "T12:00:00").getDay());
    const kind = (weekend ? "weekend" : "weekday") + (about.special.includes(date) ? "_special" : "_regular");
    const fig = structuredClone((days[date] || later[kind] || later[kind.replace("special", "regular")])[part]);
    fig.layout.template = about.template;
    fig.layout.title.text = fig.layout.title.text.replace(/\\d{4}-\\d\\d-\\d\\d/, date);
    return fig;
}''')
js = js.replace("initialiseChat();", "")
(out / "app.js").write_text(js)
(out / "plotly-2.js").write_text('''// The pages were written for plotly 2, where a title could be plain text
for (const name of ["newPlot", "react"]) {
    const draw = Plotly[name];
    Plotly[name] = (el, data, layout = {}, ...rest) => {
        for (const part of [layout, ...Object.keys(layout).filter(k => /^[xy]axis/.test(k)).map(k => layout[k])])
            if (typeof part.title == "string") part.title = { text: part.title };
        for (const t of data) if (typeof t.colorbar?.title == "string") t.colorbar.title = { text: t.colorbar.title };
        return draw(el, data, layout, ...rest);
    };
}
''')
total = sum(f.stat().st_size for f in out.rglob("*") if f.is_file())
print(len(days), days[0], days[-1], "files", sum(1 for _ in out.rglob("*")), round(total / 1e6, 1), "MB")
