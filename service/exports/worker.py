import logging
import signal
import time

from . import cleanup, config, db, storage
from .render import render_report

log = logging.getLogger(__name__)


class JobTimeout(Exception):
    pass


def _out_of_time(signum, frame):
    raise JobTimeout()


def handle(job, queue_client):
    signal.signal(signal.SIGALRM, _out_of_time)
    signal.alarm(config.JOB_TIMEOUT_SECONDS)
    try:
        with db.pool().connection() as conn:
            rows = conn.execute(
                "SELECT id, title FROM export_rows WHERE export_id = %s ORDER BY id", (job["id"],)
            ).fetchall()
            key = storage.upload(job["id"], render_report([{"id": r[0], "title": r[1]} for r in rows]))
            conn.execute("UPDATE exports SET status = 'done', file_key = %s WHERE id = %s", (key, job["id"]))
    finally:
        signal.alarm(0)
    queue_client.delete(job["receipt"])


def run(queue_client):
    # Long polling only makes sense with one queue: with several, a long wait on
    # an empty one would hold up the others.
    wait = 20 if len(config.QUEUES) == 1 else 1
    last_cleanup = None
    while True:
        if last_cleanup is None or time.monotonic() - last_cleanup > 24 * 60 * 60:
            cleanup.run_once()
            last_cleanup = time.monotonic()
        for queue in config.QUEUES:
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
