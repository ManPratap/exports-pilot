import logging

from . import db

log = logging.getLogger(__name__)

# Any number works, it just has to be the same in every worker.
LOCK_ID = 7301


def delete_old_exports(conn, days=30, batch=1000):
    if days < 1:
        raise ValueError("days must be at least 1")
    while True:
        cur = conn.execute(
            "DELETE FROM exports WHERE id IN ("
            " SELECT id FROM exports WHERE created_at < now() - make_interval(days => %s) LIMIT %s)",
            (days, batch),
        )
        conn.commit()
        if cur.rowcount < batch:
            return


def run_once():
    try:
        with db.pool().connection() as conn:
            if not conn.execute("SELECT pg_try_advisory_lock(%s)", (LOCK_ID,)).fetchone()[0]:
                return  # another worker is already on it
            try:
                delete_old_exports(conn)
            finally:
                conn.execute("SELECT pg_advisory_unlock(%s)", (LOCK_ID,))
    except Exception:
        log.exception("cleanup failed, trying again tomorrow")
