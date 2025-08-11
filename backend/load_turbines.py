"""
Load turbine CSV data into a single MongoDB collection: turbine_readings.

Expected CSV columns per file:
- timestamp or ts
- wind_speed
- power
- turbine_id (if missing, use CLI arg or infer from filename)

The script accepts local file paths or HTTP(S) URLs.
Usage:
  python load_turbines.py --files T1.csv T2.csv
  python load_turbines.py --files https://.../file1.csv --turbine T1
"""

import argparse
import csv
import io
import os
import re
from datetime import datetime
from typing import List, Optional
from urllib.parse import urlparse

import requests
from dateutil import parser as dtparser
from pymongo import MongoClient, ASCENDING

MONGO_URI = os.getenv("MONGO_URI", "mongodb://root:example@localhost:27017")
DB_NAME = os.getenv("MONGO_DB", "turbit")

def read_csv_any(src: str) -> str:
    # Return CSV text contents from a local path or URL
    p = urlparse(src)
    if p.scheme in ("http", "https"):
        r = requests.get(src, timeout=60)
        r.raise_for_status()
        return r.text
    with open(src, "r", encoding="utf-8") as f:
        return f.read()

def infer_tid_from_name(name: str) -> Optional[str]:
    m = re.search(r'(T(?:urbine)?\s*[-_ ]?(\d+))', name, re.IGNORECASE)
    if m:
        # Prefer simple T{n}
        n = m.group(2)
        return f"T{n}"
    return None

def normalize_row(row: dict, default_tid: Optional[str]) -> Optional[dict]:
    # column aliases
    ts_keys = ["timestamp", "ts", "time", "date"]
    ws_keys = ["wind_speed", "wind", "windspeed", "v"]
    p_keys = ["power", "p", "kw"]

    def pick(d: dict, keys: List[str]):
        for k in keys:
            if k in d and d[k] not in (None, ""):
                return d[k]
        return None

    ts_raw = pick(row, ts_keys)
    ws_raw = pick(row, ws_keys)
    p_raw = pick(row, p_keys)

    if ts_raw is None or ws_raw is None or p_raw is None:
        return None

    try:
        ts = dtparser.isoparse(ts_raw) if isinstance(ts_raw, str) else ts_raw
    except Exception:
        try:
            # try common numeric timestamp in seconds
            ts = datetime.fromtimestamp(float(ts_raw))
        except Exception:
            return None

    try:
        wind_speed = float(ws_raw)
        power = float(p_raw)
    except Exception:
        return None

    tid = row.get("turbine_id") or row.get("turbine") or default_tid
    if not tid:
        tid = "T1"

    return {
        "turbine_id": str(tid),
        "ts": ts,
        "wind_speed": wind_speed,
        "power": power,
    }

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--files", nargs="+", required=True, help="CSV files or URLs")
    ap.add_argument("--turbine", required=False, help="Override turbine id for all rows")
    args = ap.parse_args()

    client = MongoClient(MONGO_URI)
    db = client[DB_NAME]
    coll = db.turbine_readings
    coll.create_index([("turbine_id", ASCENDING), ("ts", ASCENDING)])

    to_insert = []

    for path in args.files:
        default_tid = args.turbine or infer_tid_from_name(path)
        csv_text = read_csv_any(path)
        reader = csv.DictReader(io.StringIO(csv_text))
        for row in reader:
            doc = normalize_row({k.strip(): v for k, v in row.items()}, default_tid)
            if doc:
                to_insert.append(doc)

    if to_insert:
        # Clear existing docs for these turbine ids to avoid duplicates
        tids = sorted(set(d["turbine_id"] for d in to_insert))
        coll.delete_many({"turbine_id": {"$in": tids}})
        coll.insert_many(to_insert, ordered=False)
        print(f"Inserted {len(to_insert)} rows for turbines {tids}")
    else:
        print("No valid rows were found")

if __name__ == "__main__":
    main()
