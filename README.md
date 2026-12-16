# exports

Generates customer exports (HTML reports for now) from the exports database, one file per export.

- `service/exports/api.py`: small HTTP API, health check for the cluster
- `service/exports/worker.py`: takes export jobs from SQS, renders them and uploads the file to S3
- `db/schema.sql`: database tables
- `deploy/k8s/`: Kubernetes manifests for the `exports` namespace
- `deploy/apply.sh`: applies the manifests and restarts the pods
- `infra/terraform/`: AWS resources (database, queues, worker role, bucket)

The `exports-db` secret (the database URL) is created by the platform team and isn't kept in this repo.

Run the tests with `PYTHONPATH=service pytest tests`.
