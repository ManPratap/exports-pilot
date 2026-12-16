import logging
import signal
import time

from . import cleanup, config, db, storage
from .render import render_report

log = logging.getLogger(__name__)

_stopping = False


class JobTimeout(Exception):
    pass


def _out_of_time(signum, frame):
    raise JobTimeout()


def _stop(signum, frame):
    # Kubernetes sends SIGTERM before stopping the pod: finish the current job, then exit.
    global _stopping
    _stopping = True


def handle(job, queue_client):
    signal.signal(signal.SIGALRM, _out_of_time)
    signal.alarm(config.JOB_TIMEOUT_SECONDS)
    try:
        with db.pool().connection() as conn:
            row = conn.execute("SELECT status FROM exports WHERE id = %s", (job["id"],)).fetchone()
            if row is None or row[0] == "done":
                log.info("export %s is gone or already done, skipping", job["id"])
            else:
                rows = conn.execute(
                    "SELECT id, title FROM export_rows WHERE export_id = %s ORDER BY id", (job["id"],)
                ).fetchall()
                key = storage.upload(job["id"], render_report({"id": r[0], "title": r[1]} for r in rows))
                conn.execute(
                    "UPDATE exports SET status = 'done', file_key = %s, finished_at = now() WHERE id = %s",
                    (key, job["id"]),
                )
    finally:
        signal.alarm(0)
    queue_client.delete(job["receipt"])


def run(queue_client):
    signal.signal(signal.SIGTERM, _stop)
    # Long polling only makes sense with one queue: with several, a long wait on
    # an empty one would hold up the others.
    wait = 20 if len(config.QUEUES) == 1 else 1
    next_cleanup = 0.0
    while not _stopping:
        if time.monotonic() >= next_cleanup:
            ok = cleanup.run_once()
            # once a day, or again in an hour if it failed
            next_cleanup = time.monotonic() + (24 * 60 * 60 if ok else 60 * 60)
        for queue in config.QUEUES:
            if _stopping:
                break
            try:
                jobs = list(queue_client.receive(queue, wait_seconds=wait))
            except Exception:
                # One bad queue shouldn't stop the others.
                log.exception("couldn't read from %s", queue)
                time.sleep(5)
                continue
            for job in jobs:
                try:
                    handle(job, queue_client)
                except Exception:
                    # Left on the queue: SQS retries it, and moves it to the
                    # dead-letter queue after a few failed tries.
                    log.exception("export %s failed", job.get("id"))
    db.close()
