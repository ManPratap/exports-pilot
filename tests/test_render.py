from exports.render import render_report


def test_rows_end_up_in_the_table():
    html = render_report([{"id": 7, "title": "Weekly"}])
    assert "<td>7</td><td>Weekly</td>" in html
