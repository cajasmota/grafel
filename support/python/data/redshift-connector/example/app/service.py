import redshift_connector


def load():
    with redshift_connector.connect(host="h", database="d") as conn:
        with conn.cursor() as cur:
            cur.execute("select * from public.orders")
            cur.executemany("insert into public.orders (id) values (%s)", [(1,)])


def local_write():
    conn = redshift_connector.connect(host="h")
    cur = conn.cursor()
    statement = "update orders set status = %s"
    cur.execute(statement)
