from exports.formats import to_csv, to_json_lines


def test_csv_has_header_and_rows():
    out = to_csv([{"id": 1, "title": "Q3", "created_at": "2026-10-01"}])
    assert out.splitlines() == ["id,title,created_at", "1,Q3,2026-10-01"]


def test_json_lines_one_per_row():
    assert len(to_json_lines([{"id": 1}, {"id": 2}]).splitlines()) == 2
