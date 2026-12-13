from sqlalchemy import text

from db import csv_path, get_engine, get_sid, read_rows, save_json

INSERT_FACTS = """
INSERT INTO fact_event (event_id, date_key, person_key, item_key, branch_key, quantity, revenue)
SELECT e.event_id, d.date_key, p.person_key, i.item_key, b.branch_key, e.quantity,
       CAST(e.quantity * i.price AS DECIMAL(12,2))
FROM read_csv(:path, header = true, columns = {
        'event_id': 'INTEGER', 'person_id': 'INTEGER', 'item_id': 'INTEGER',
        'branch': 'VARCHAR', 'event_date': 'DATE', 'quantity': 'INTEGER'}) AS e
JOIN dim_date d ON d.full_date = e.event_date
JOIN dim_person p ON p.person_id = e.person_id
                 AND e.event_date >= p.valid_from AND e.event_date < p.valid_to
JOIN dim_item i ON i.item_id = e.item_id
JOIN dim_branch b ON b.branch_name = e.branch
"""


def main():
    sid = get_sid()
    engine = get_engine(sid)
    path = csv_path(sid, "events")
    expected = sum(1 for _ in read_rows(path))
    with engine.begin() as conn:
        conn.execute(text(INSERT_FACTS), {"path": str(path)})
        counts = {
            t: conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
            for t in ["dim_date", "dim_branch", "dim_item", "dim_person", "fact_event"]
        }
        total_revenue = conn.execute(text("SELECT SUM(revenue) FROM fact_event")).scalar()
    if counts["fact_event"] != expected:
        raise RuntimeError(f"Setir itdi: CSV {expected}, fakt {counts['fact_event']}")
    print(counts, "gelir:", total_revenue)
    save_json("row_counts.json", {"counts": counts, "csv_event_rows": expected, "total_revenue": total_revenue})


if __name__ == "__main__":
    main()
