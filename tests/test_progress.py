from modules.progress import summarise, trend


def test_empty_results():
    s = summarise([])
    assert s["overall_average"] == 0.0
    assert s["weakest"] is None
    assert s["categories"]["hr"]["trend"] == "no data"


def test_trends():
    assert trend([50]) == "not enough data"
    assert trend([40, 60]) == "improving"
    assert trend([80, 50]) == "declining"
    assert trend([70, 72]) == "steady"


def test_summary_and_weakest():
    results = [
        {"category": "coding", "percentage": 50.0},
        {"category": "coding", "percentage": 100.0},
        {"category": "hr", "percentage": 75.0},
    ]
    s = summarise(results)
    assert s["categories"]["coding"]["average"] == 75.0
    assert s["categories"]["coding"]["trend"] == "improving"
    assert s["overall_average"] == 75.0
    assert s["weakest"] == "coding" or s["weakest"] == "hr"


def test_history_is_kept_in_order():
    results = [{"category": "hr", "percentage": 25.0}, {"category": "hr", "percentage": 75.0}]
    s = summarise(results)
    assert s["categories"]["hr"]["history"] == [25.0, 75.0]
    assert s["categories"]["coding"]["history"] == []
