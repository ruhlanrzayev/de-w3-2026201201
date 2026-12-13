import csv
import json
import sys
from pathlib import Path

from sqlalchemy import create_engine

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
RESULTS = ROOT / "results"
QUERIES = ROOT / "queries"
FAR_FUTURE = "9999-12-31"
FAR_PAST = "1900-01-01"


def get_sid():
    return int(sys.argv[1])


def db_path(sid):
    return DATA / f"star_{sid}.duckdb"


def get_engine(sid):
    return create_engine(f"duckdb:///{db_path(sid).as_posix()}")


def csv_path(sid, name):
    found = list(DATA.glob(f"*_{name}_{sid}.csv"))
    if len(found) != 1:
        raise FileNotFoundError(f"{name} faylı tapilmadi: data/*_{name}_{sid}.csv")
    return found[0]


def read_rows(path):
    with open(path, encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)


def save_json(name, obj):
    RESULTS.mkdir(exist_ok=True)
    with open(RESULTS / name, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)


def save_text(name, text):
    (RESULTS / name).parent.mkdir(parents=True, exist_ok=True)
    with open(RESULTS / name, "w", encoding="utf-8") as f:
        f.write(text)


def load_json(name):
    with open(RESULTS / name, encoding="utf-8") as f:
        return json.load(f)
