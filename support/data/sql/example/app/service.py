import psycopg


def load():
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute("select * from claim")
