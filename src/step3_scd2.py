from sqlalchemy import text

from db import FAR_FUTURE, csv_path, get_engine, get_sid, read_rows, save_json

# eyni atributlu "deyisiklik" yeni versiya yaratmasin (3 setir bele ola biler)
SKIP_NOOP = True


def main():
    sid = get_sid()
    engine = get_engine(sid)
    changes = list(read_rows(csv_path(sid, "changes")))
    # tarixe gore siralanir, eyni tarixde fayldaki sira saxlanir
    changes.sort(key=lambda r: r["changed_at"])

    applied, skipped = 0, 0
    with engine.begin() as conn:
        for ch in changes:
            current = conn.execute(
                text(
                    "SELECT person_key, name, branch, plan, valid_from FROM dim_person "
                    "WHERE person_id = :pid AND is_current"
                ),
                {"pid": int(ch["person_id"])},
            ).one()
            same = current.branch == ch["new_branch"] and current.plan == ch["new_plan"]
            if SKIP_NOOP and same:
                skipped += 1
                continue
            if str(current.valid_from) >= ch["changed_at"]:
                skipped += 1
                continue
            conn.execute(
                text(
                    "UPDATE dim_person SET valid_to = CAST(:d AS DATE), is_current = FALSE "
                    "WHERE person_key = :k"
                ),
                {"d": ch["changed_at"], "k": current.person_key},
            )
            conn.execute(
                text(
                    "INSERT INTO dim_person (person_id, name, branch, plan, valid_from, valid_to, is_current) "
                    "VALUES (:pid, :name, :branch, :plan, CAST(:d AS DATE), CAST(:far AS DATE), TRUE)"
                ),
                {
                    "pid": int(ch["person_id"]),
                    "name": current.name,
                    "branch": ch["new_branch"],
                    "plan": ch["new_plan"],
                    "d": ch["changed_at"],
                    "far": FAR_FUTURE,
                },
            )
            applied += 1
        total_versions = conn.execute(text("SELECT COUNT(*) FROM dim_person")).scalar()
        current_rows = conn.execute(text("SELECT COUNT(*) FROM dim_person WHERE is_current")).scalar()
        persons = conn.execute(text("SELECT COUNT(DISTINCT person_id) FROM dim_person")).scalar()

    info = {
        "changes_in_file": len(changes),
        "applied": applied,
        "skipped_noop": skipped,
        "dim_person_rows": total_versions,
        "current_rows": current_rows,
        "distinct_persons": persons,
    }
    print(info)
    save_json("scd2.json", info)


if __name__ == "__main__":
    main()
