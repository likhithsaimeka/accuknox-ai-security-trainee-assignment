# Tests for Task 2. Only the cleaning step is tested, so no server is needed.
import scores_chart


def test_bad_scores_are_skipped():
    records = [
        {"name": "A", "score": 80},
        {"name": "B", "score": 120},        # above 100
        {"name": "C", "score": None},       # missing
        {"name": "D", "score": "absent"},   # not a number
        {"name": "E", "score": "90"},       # number sent as text, should be used
        {"name": "F", "score": "nan"},      # float() accepts it, but it is not a real score
    ]

    names, scores = scores_chart.clean_scores(records)

    assert names == ["A", "E"]
    assert scores == [80, 90]
