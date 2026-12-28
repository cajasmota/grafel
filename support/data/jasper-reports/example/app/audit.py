import psycopg


def save(claim_id):
    with psycopg.connect("dbname=app") as conn:
        with conn.cursor() as cur:
            cur.execute("insert into billing.claim_audit (id) values (%s)", (claim_id,))
