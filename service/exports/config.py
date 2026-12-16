import os


def _int(name, default):
    return int(os.environ.get(name, default))


# Database connection pool size.
DB_POOL_SIZE = _int("DB_POOL_SIZE", 10)
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://exports@db:5432/exports")

# Queues the worker reads from, comma separated.
QUEUES = [q for q in os.environ.get("EXPORT_QUEUES", "exports-standard").split(",") if q]

# How long one export job is allowed to run before the worker gives up on it.
JOB_TIMEOUT_SECONDS = _int("JOB_TIMEOUT_SECONDS", 45)

PORT = _int("PORT", 8080)
