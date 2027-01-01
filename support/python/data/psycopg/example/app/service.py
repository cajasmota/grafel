import psycopg
import psycopg2

READ_SQL = "select * from billing.claim_log where id = %s"


def save():
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute("""insert into billing.claim_log (id) select id from claim_audit""")


def read_top():
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute(READ_SQL)


def write_local():
    with psycopg.connect("dbname=app") as conn:
        cur = conn.cursor()
        sql = "delete from billing.claim_log where id = %s"
        cur.execute(sql)


def read_many():
    with psycopg2.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.executemany("select * from claim_audit where id = %s", [(1,)])


def write_many():
    conn = psycopg2.connect("dbname=app")
    cur = conn.cursor()
    cur.executemany("update claim_log set status = %s where id = %s", [("a", 1)])


def conn_read():
    with psycopg.connect("dbname=app") as conn:
        conn.execute("select * from claim_audit")


def read_fstring(schema):
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute(f"select * from {schema}.orders")


def read_unknown(table):
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute("select * from " + table)


class Executor:
    def execute(self, sql):
        return sql


def other_type():
    ex = Executor()
    ex.execute("delete from ghost_claim")


def no_table():
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute("select 1")


def read_table_fstring(table):
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute(f"select * from {table}")


def write_fstring(ids):
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute(f"delete from orders where id in ({ids})")


def text_fstring(name):
    return f"hello {name}"
