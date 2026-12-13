import sys

from db import ROOT, db_path, get_engine, get_sid


def main():
    sid = get_sid()
    path = db_path(sid)
    if path.exists():
        path.unlink()
    engine = get_engine(sid)
    ddl = (ROOT / "schema.sql").read_text(encoding="utf-8")
    with engine.begin() as conn:
        conn.exec_driver_sql(ddl)
        tables = conn.exec_driver_sql(
            "SELECT table_name FROM information_schema.tables ORDER BY table_name"
        ).fetchall()
    print("Yaradilan cedveller:", [t[0] for t in tables])


if __name__ == "__main__":
    main()
