import statistics
import time

from sqlalchemy import text

from db import QUERIES, get_engine, get_sid, load_json, save_json, save_text

PARAMS = {"b_top_items_monthly.sql": {"top_n": 3}}


def explain(conn, sql, params):
    rows = conn.execute(text("EXPLAIN ANALYZE " + sql), params).fetchall()
    return "\n".join(str(r[-1]) for r in rows)


def median_ms(conn, sql, params, n=7):
    runs = []
    for _ in range(n):
        t0 = time.perf_counter()
        conn.execute(text(sql), params).fetchall()
        runs.append(time.perf_counter() - t0)
    return statistics.median(runs) * 1000


def main():
    sid = get_sid()
    engine = get_engine(sid)
    timings = load_json("query_timings.json")
    # ayliq qruplasdirma olmayan yoxlama sorgulari secilmir
    candidates = {k: v for k, v in timings.items() if k not in ("d2_item_usage_check.sql",)}
    slowest = max(candidates, key=candidates.get)
    sql = (QUERIES / slowest).read_text(encoding="utf-8")
    params = PARAMS.get(slowest, {})
    print("En yavas sorgu:", slowest, f"{candidates[slowest]:.1f} ms")

    with engine.begin() as conn:
        conn.exec_driver_sql("DROP INDEX IF EXISTS idx_fact_item; DROP INDEX IF EXISTS idx_fact_date")
        before_plan = explain(conn, sql, params)
        before_ms = median_ms(conn, sql, params)
        conn.exec_driver_sql((QUERIES / "f_index.sql").read_text(encoding="utf-8"))
        after_plan = explain(conn, sql, params)
        after_ms = median_ms(conn, sql, params)

    save_text("explain_before.txt", before_plan)
    save_text("explain_after.txt", after_plan)
    info = {"query": slowest, "before_ms": before_ms, "after_ms": after_ms,
            "plan_same": before_plan.count("Sequential Scan") == after_plan.count("Sequential Scan")}
    save_json("index.json", info)
    print(before_plan)
    print("-- indeksden sonra --")
    print(after_plan)
    print(info)


if __name__ == "__main__":
    main()
