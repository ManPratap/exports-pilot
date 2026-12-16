from html import escape
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"


def render_report(rows):
    rows = list(rows)
    template = (TEMPLATES / "report.html").read_text(encoding="utf-8")
    body = "\n".join(f"<tr><td>{r['id']}</td><td>{escape(str(r['title']))}</td></tr>" for r in rows)
    return template.replace("{{rows}}", body)
