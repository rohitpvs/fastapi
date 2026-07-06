from app.db import get_conn


def main():
    with open("create_tables.sql", "r", encoding="utf-8") as f:
        sql = f.read()

    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(sql)
        print("OK: users table recreated.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()

