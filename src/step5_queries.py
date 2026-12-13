import statistics
import time

from sqlalchemy import text

from db import QUERIES, RESULTS, get_engine, get_sid, save_json, save_text

# fayl adi -> parametrler
QUERY_FILES = {
    "scd2_history.sql": {},
    "a_monthly_by_branch.sql": {},
    "b_top_items_monthly.sql": {"top_n": 3},
    "c_monthly_growth.sql": {},
    "d_unused_items.sql": {},
    "d2_item_usage_check.sql": {},
    "e_scd2_vs_scd1.sql": {},
}


def to_md(columns, rows):
    lines = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    for r in rows:
        lines.append("| " + " | ".join(str(v) for v in r) + " |")
    return "\n".join(lines)


def run(conn, name, params):
    sql = (QUERIES / name).read_text(encoding="utf-8")
    res = conn.execute(text(sql), params)
    return list(res.keys()), res.fetchall()


def main():
    sid = get_sid()
    engine = get_engine(sid)
    timings = {}
    with engine.connect() as conn:
        for name, params in QUERY_FILES.items():
            cols, rows = run(conn, name, params)
            runs = []
            for _ in range(5):
                t0 = time.perf_counter()
                run(conn, name, params)
                runs.append(time.perf_counter() - t0)
            timings[name] = statistics.median(runs) * 1000
            shown = rows[:8]
            md = to_md(cols, shown)
            save_text(f"queries/{name.replace('.sql', '')}.md", f"Setir sayi: {len(rows)}\n\n{md}\n")
            print(f"\n== {name} ({len(rows)} setir, median {timings[name]:.1f} ms)")
            print(md)
    save_json("query_timings.json", timings)


if __name__ == "__main__":
    main()
