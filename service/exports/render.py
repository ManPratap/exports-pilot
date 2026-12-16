from datetime import date
from html import escape
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[2] / "templates"


def render_summary(rows, day):
    template = (TEMPLATES / "summary.html").read_text(encoding="utf-8")
    return template.replace("{{count}}", str(len(rows))).replace("{{date}}", day.isoformat())


def render_report(rows):
    rows = list(rows)
    template = (TEMPLATES / "report.html").read_text(encoding="utf-8")
    summary = render_summary(rows, date.today())
    body = "\n".join(f"<tr><td>{r['id']}</td><td>{escape(str(r['title']))}</td></tr>" for r in rows)
    return template.replace("{{summary}}", summary).replace("{{rows}}", body)
