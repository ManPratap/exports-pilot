import csv
import io


def to_csv(rows):
    out = io.StringIO()
    writer = csv.DictWriter(out, fieldnames=["id", "title", "created_at"])
    writer.writeheader()
    for row in rows:
        writer.writerow({k: row.get(k, "") for k in writer.fieldnames})
    return out.getvalue()


def to_json_lines(rows):
    import json
    return "\n".join(json.dumps(r, default=str) for r in rows)
