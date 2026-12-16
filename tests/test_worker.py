import time

import pytest

from exports import config, storage, worker


class Result:
    def __init__(self, rows):
        self.rows = rows

    def fetchall(self):
        return self.rows

    def fetchone(self):
        return self.rows[0] if self.rows else None


class Conn:
    def __init__(self, rows, status="queued"):
        self.rows = rows
        self.status = status
        self.updates = []

    def execute(self, sql, params=()):
        if "FROM exports WHERE" in sql:
            return Result([] if self.status is None else [(self.status,)])
        if sql.lstrip().startswith("SELECT"):
            return Result(self.rows)
        self.updates.append(params)
        return Result([])

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False


class Pool:
    def __init__(self, conn):
        self.conn = conn

    def connection(self):
        return self.conn


class Queue:
    def __init__(self):
        self.deleted = []

    def delete(self, receipt):
        self.deleted.append(receipt)


@pytest.fixture
def conn(monkeypatch):
    c = Conn([(1, "Q3"), (2, "<b>Q4</b>")])
    monkeypatch.setattr(worker.db, "pool", lambda: Pool(c))
    return c


def test_job_is_uploaded_marked_done_and_deleted(conn, monkeypatch):
    uploaded = {}

    def upload(export_id, html):
        uploaded[export_id] = html
        return f"exports/{export_id}.html"

    monkeypatch.setattr(storage, "upload", upload)
    q = Queue()
    worker.handle({"id": 7, "receipt": ("exports-standard", "r1")}, q)
    assert "<td>2</td><td>&lt;b&gt;Q4&lt;/b&gt;</td>" in uploaded[7]
    assert conn.updates == [("exports/7.html", 7)]
    assert q.deleted == [("exports-standard", "r1")]


@pytest.mark.parametrize("status", [None, "done"])
def test_a_job_for_a_missing_or_finished_export_is_skipped(status, monkeypatch):
    c = Conn([(1, "Q3")], status=status)
    monkeypatch.setattr(worker.db, "pool", lambda: Pool(c))
    monkeypatch.setattr(storage, "upload", lambda i, html: pytest.fail("shouldn't upload"))
    q = Queue()
    worker.handle({"id": 7, "receipt": ("exports-standard", "r1")}, q)
    assert c.updates == []
    assert q.deleted == [("exports-standard", "r1")]


def test_slow_job_is_stopped_and_left_on_the_queue(conn, monkeypatch):
    monkeypatch.setattr(config, "JOB_TIMEOUT_SECONDS", 1)
    monkeypatch.setattr(storage, "upload", lambda i, html: time.sleep(3))
    q = Queue()
    started = time.monotonic()
    with pytest.raises(worker.JobTimeout):
        worker.handle({"id": 7, "receipt": ("exports-standard", "r1")}, q)
    assert time.monotonic() - started < 2
    assert q.deleted == []


class Stop(BaseException):
    pass


def test_a_queue_that_errors_doesnt_stop_the_others(monkeypatch):
    calls = []

    class Client:
        def receive(self, queue, wait_seconds):
            calls.append(queue)
            if queue == "broken":
                raise RuntimeError("access denied")
            if calls.count("working") > 1:
                raise Stop()
            yield {"id": 1, "receipt": (queue, "r1")}

    handled = []
    monkeypatch.setattr(config, "QUEUES", ["broken", "working"])
    monkeypatch.setattr(worker.time, "sleep", lambda s: None)
    monkeypatch.setattr(worker, "handle", lambda job, client: handled.append(job["id"]))
    monkeypatch.setattr(worker.cleanup, "run_once", lambda: True)
    with pytest.raises(Stop):
        worker.run(Client())
    assert handled == [1]
