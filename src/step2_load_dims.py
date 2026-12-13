from sqlalchemy import text

from db import FAR_FUTURE, FAR_PAST, csv_path, get_engine, get_sid, read_rows, save_json


def load_branches(conn, sid):
    names = set()
    for r in read_rows(csv_path(sid, "people")):
        names.add(r["branch"])
    for r in read_rows(csv_path(sid, "events")):
        names.add(r["branch"])
    for r in read_rows(csv_path(sid, "changes")):
        names.add(r["new_branch"])
    conn.execute(
        text("INSERT INTO dim_branch (branch_name) VALUES (:name)"),
        [{"name": n} for n in sorted(names)],
    )


def load_items(conn, sid):
    rows = [
        {"item_id": int(r["item_id"]), "title": r["title"], "category": r["category"], "price": r["price"]}
        for r in read_rows(csv_path(sid, "items"))
    ]
    conn.execute(
        text(
            "INSERT INTO dim_item (item_id, title, category, price) "
            "VALUES (:item_id, :title, :category, CAST(:price AS DECIMAL(10,2)))"
        ),
        rows,
    )


def load_persons(conn, sid):
    # her sexs ucun ilk versiya: kecmisden indiye qeder aciqdir
    rows = [
        {
            "person_id": int(r["person_id"]),
            "name": r["name"],
            "branch": r["branch"],
            "plan": r["plan"],
            "valid_from": FAR_PAST,
            "valid_to": FAR_FUTURE,
        }
        for r in read_rows(csv_path(sid, "people"))
    ]
    conn.execute(
        text(
            "INSERT INTO dim_person (person_id, name, branch, plan, valid_from, valid_to, is_current) "
            "VALUES (:person_id, :name, :branch, :plan, CAST(:valid_from AS DATE), CAST(:valid_to AS DATE), TRUE)"
        ),
        rows,
    )


def load_dates(conn, sid):
    # tarix araligi: hadiselerin ilinin 1 yanvarindan 31 dekabrina qeder
    lo, hi = conn.execute(
        text("SELECT MIN(event_date), MAX(event_date) FROM read_csv(:p, header = true)"),
        {"p": str(csv_path(sid, "events"))},
    ).one()
    start, end = f"{lo.year}-01-01", f"{hi.year}-12-31"
    conn.execute(
        text(
            """
            INSERT INTO dim_date
            SELECT CAST(strftime(d, '%Y%m%d') AS INTEGER), d, year(d), quarter(d), month(d),
                   monthname(d), day(d), isodow(d), isodow(d) >= 6
            FROM (
                SELECT CAST(range AS DATE) AS d
                FROM range(CAST(:start AS DATE), CAST(:end AS DATE) + 1, INTERVAL 1 DAY)
            )
            """
        ),
        {"start": start, "end": end},
    )
    return start, end


def main():
    sid = get_sid()
    engine = get_engine(sid)
    with engine.begin() as conn:
        load_branches(conn, sid)
        load_items(conn, sid)
        load_persons(conn, sid)
        start, end = load_dates(conn, sid)
        counts = {
            t: conn.execute(text(f"SELECT COUNT(*) FROM {t}")).scalar()
            for t in ["dim_date", "dim_branch", "dim_item", "dim_person"]
        }
    print("dim_date araligi:", start, "->", end)
    print(counts)
    save_json("dims_loaded.json", {"date_range": [start, end], "counts": counts})


if __name__ == "__main__":
    main()
