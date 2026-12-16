import logging

from . import db

log = logging.getLogger(__name__)

# Any number works, it just has to be the same in every worker.
LOCK_ID = 7301


def delete_old_exports(conn, days=30, batch=1000, max_batches=20):
    # One batch per transaction, holding the lock only for that transaction, so a
    # failure can't leave it held. Stops after max_batches so the worker gets back
    # to its queues; whatever is left goes next time.
    if days < 1 or batch < 1:
        raise ValueError("days and batch must be at least 1")
    for _ in range(max_batches):
        with conn.transaction():
            if not conn.execute("SELECT pg_try_advisory_xact_lock(%s)", (LOCK_ID,)).fetchone()[0]:
                return  # another worker is on it
            conn.execute("SET LOCAL statement_timeout = '30s'")
            cur = conn.execute(
                "DELETE FROM exports WHERE id IN ("
                " SELECT id FROM exports WHERE status = 'done' AND finished_at < now() - make_interval(days => %s)"
                " LIMIT %s)",
                (days, batch),
            )
        if cur.rowcount < batch:
            return


def run_once():
    # True if it ran, False if it failed and should be tried again soon.
    try:
        with db.pool().connection() as conn:
            delete_old_exports(conn)
        return True
    except Exception:
        log.exception("cleanup failed")
        return False
