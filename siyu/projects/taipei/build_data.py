"""Builds data.duckdb: 58 sights from the original project, in English, with linked photos.

    python3 projects/taipei/build_data.py <path to Taipei-Day-Trip--DONE> [--check-photos]

Ids and coordinates come from raw_data/taipei-attractions.json in the source repository.
Text comes from attractions_en.json, translated by hand from the same file.
photos.json lists one freely licensed Wikimedia Commons photo per sight. The pictures stay there.
Authors are credited under the name they use on Commons, so one name is in Chinese.
"""

import json
import re
import sys
import time
import urllib.request
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
CHINESE = re.compile(r"[\u3000-\u303f\u3400-\u9fff\uff00-\uffef]")
LICENCE = re.compile(r"^(CC0|CC BY(-SA)? \d\.\d( \w+)?|Public domain)$")
COLUMNS = {
    "id": "INTEGER PRIMARY KEY",
    "name": "VARCHAR NOT NULL",
    "category": "VARCHAR NOT NULL",
    "station": "VARCHAR",
    "address": "VARCHAR NOT NULL",
    "directions": "VARCHAR NOT NULL",
    "description": "VARCHAR NOT NULL",
    "lat": "DOUBLE",
    "lng": "DOUBLE",
    "photo": "VARCHAR NOT NULL",
    "photo_small": "VARCHAR NOT NULL",
    "photo_alt": "VARCHAR NOT NULL",
    "photo_note": "VARCHAR",
    "photo_page": "VARCHAR NOT NULL",
    "photo_author": "VARCHAR NOT NULL",
    "photo_licence": "VARCHAR NOT NULL",
    "photo_licence_url": "VARCHAR",
}


def rows(source: Path) -> list[dict]:
    raw = json.loads(
        (source / "raw_data" / "taipei-attractions.json").read_text("utf-8")
    )["result"]["results"]
    english = {
        x["id"]: x
        for x in json.loads((HERE / "attractions_en.json").read_text("utf-8"))
    }
    photos = {x["id"]: x for x in json.loads((HERE / "photos.json").read_text("utf-8"))}
    ids = [x["_id"] for x in raw]
    assert len(ids) == 58 and set(ids) == set(english) == set(photos), (
        "the three files must hold the same 58 sights"
    )
    result = []
    for x in raw:
        e, p = english[x["_id"]], photos[x["_id"]]
        assert (x["MRT"] is None) == (e["station"] is None), e["name"]
        assert LICENCE.match(p["licence"]), (e["name"], p["licence"])
        assert all(
            p[k].startswith("https://upload.wikimedia.org/")
            for k in ("photo", "photo_small")
        ), e["name"]
        row = (
            e
            | {"lat": float(x["latitude"]), "lng": float(x["longitude"])}
            | {
                "photo": p["photo"],
                "photo_small": p["photo_small"],
                "photo_alt": p["alt"],
                "photo_note": p["note"],
                "photo_page": p["page"],
                "photo_author": p["author"],
                "photo_licence": p["licence"],
                "photo_licence_url": p["licence_url"],
            }
        )
        text = " ".join(str(v) for k, v in row.items() if k != "photo_author")
        assert not CHINESE.search(text), f"Chinese text left in {e['name']}"
        result.append(row)
    return result


def check_photos(data: list[dict]) -> None:
    """Every linked picture must answer 200. One request at a time, and wait when asked to."""
    for url in [r[k] for r in data for k in ("photo", "photo_small")]:
        for _ in range(5):
            request = urllib.request.Request(
                url, method="HEAD", headers={"User-Agent": "photo-link-check/1.0"}
            )
            try:
                with urllib.request.urlopen(request, timeout=20) as response:
                    print(response.status, url)
                    break
            except urllib.error.HTTPError as error:
                if error.code != 429:
                    raise SystemExit(f"{error.code} {url}")
                time.sleep(int(error.headers.get("Retry-After") or 20) + 1)
        else:
            raise SystemExit(f"still rate limited: {url}")
        time.sleep(0.5)


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit(__doc__)
    data = rows(Path(sys.argv[1]))
    if "--check-photos" in sys.argv:
        check_photos(data)
    target = HERE / "data.duckdb"
    target.unlink(missing_ok=True)
    with duckdb.connect(str(target)) as con:
        con.execute(
            f"CREATE TABLE attraction ({', '.join(f'{k} {v}' for k, v in COLUMNS.items())})"
        )
        con.executemany(
            f"INSERT INTO attraction ({', '.join(COLUMNS)}) VALUES ({', '.join('?' * len(COLUMNS))})",
            [[r[k] for k in COLUMNS] for r in data],
        )
        print(
            con.sql(
                "SELECT count(*) AS sights, count(DISTINCT station) AS stations, count(DISTINCT category) AS categories FROM attraction"
            )
        )
