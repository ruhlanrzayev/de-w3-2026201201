from sqlalchemy import create_engine, text

from db import DATA, get_engine, get_sid, save_json

TEST_DB = DATA / "injection_test.duckdb"


def prepare(sid):
    # ayrica lokal test bazasi: esas bazaya toxunulmur
    if TEST_DB.exists():
        TEST_DB.unlink()
    test = create_engine(f"duckdb:///{TEST_DB.as_posix()}")
    main = get_engine(sid)
    with main.connect() as src:
        rows = src.execute(
            text(
                "SELECT f.event_id, b.branch_name AS branch, f.revenue "
                "FROM fact_event f JOIN dim_branch b ON b.branch_key = f.branch_key"
            )
        ).fetchall()
    with test.begin() as conn:
        conn.exec_driver_sql("CREATE TABLE events (event_id INTEGER, branch VARCHAR, revenue DECIMAL(12,2))")
        conn.exec_driver_sql("CREATE TABLE admin_users (user_id INTEGER, secret VARCHAR)")
        conn.exec_driver_sql("INSERT INTO admin_users VALUES (1, 'gizli_parol_123')")
        conn.execute(
            text("INSERT INTO events VALUES (:e, :b, :r)"),
            [{"e": r[0], "b": r[1], "r": r[2]} for r in rows],
        )
    return test


def search_unsafe(conn, branch):
    # TEHLUKELI: giris birbasa sorgu metnine yapisdirilir
    query = f"SELECT event_id, branch, revenue FROM events WHERE branch = '{branch}'"
    return conn.exec_driver_sql(query).fetchall()


def search_safe(conn, branch):
    # TEHLUKESIZ: giris parametr kimi gonderilir, sorgunun hissesi olmur
    return conn.execute(
        text("SELECT event_id, branch, revenue FROM events WHERE branch = :branch"),
        {"branch": branch},
    ).fetchall()


def main():
    sid = get_sid()
    test = prepare(sid)
    normal = "Yasamal"
    attack_or = "x' OR '1'='1"
    attack_union = "x' UNION SELECT user_id, secret, 0 FROM admin_users --"

    result = {}
    with test.connect() as conn:
        result["normal_unsafe"] = len(search_unsafe(conn, normal))
        result["or_unsafe"] = len(search_unsafe(conn, attack_or))
        union_rows = search_unsafe(conn, attack_union)
        result["union_unsafe"] = [list(map(str, r)) for r in union_rows]
        result["normal_safe"] = len(search_safe(conn, normal))
        result["or_safe"] = len(search_safe(conn, attack_or))
        result["union_safe"] = len(search_safe(conn, attack_union))
    result["attack_or"] = attack_or
    result["attack_union"] = attack_union
    save_json("injection.json", result)
    for k, v in result.items():
        print(k, "->", v)


if __name__ == "__main__":
    main()
