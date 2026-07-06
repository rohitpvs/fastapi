import os
import psycopg2


def get_conn():
    """
    Uses the same psycopg2.connect(...) shape you provided,
    but reads values from environment variables for safety.
    """
    return psycopg2.connect(
        host=os.getenv("PGHOST", "localhost"),
        database=os.getenv("PGDATABASE", "pythonflask"),
        user=os.getenv("PGUSER", "postgres"),
        password=os.getenv("PGPASSWORD", "0346"),
        port=os.getenv("PGPORT", "5432"),
    )


def init_db():
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    with open(schema_path, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = get_conn()
    try:
        with conn:
            with conn.cursor() as cur:
                cur.execute(schema_sql)
    finally:
        conn.close()

