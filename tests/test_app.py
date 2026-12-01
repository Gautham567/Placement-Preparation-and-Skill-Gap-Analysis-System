import pytest
from app import app

FORM = {"aptitude": "2", "coding": "1", "technical": "3", "hr": "5", "days": "10", "hours": "2"}


@pytest.fixture
def client(tmp_path):
    app.config["TESTING"] = True
    app.config["RESULTS_PATH"] = str(tmp_path / "results.json")
    return app.test_client()


@pytest.mark.parametrize("url", ["/", "/assess", "/quiz", "/quiz/hr", "/progress", "/interview"])
def test_pages_load(client, url):
    assert client.get(url).status_code == 200


def test_assess_valid(client):
    response = client.post("/assess", data=FORM)
    assert response.status_code == 200
    assert b"Preparation plan" in response.data


def test_assess_invalid_rating(client):
    response = client.post("/assess", data={**FORM, "coding": "9"})
    assert response.status_code == 400
    assert b"Rating" in response.data


def test_assess_invalid_days(client):
    assert client.post("/assess", data={**FORM, "days": "0"}).status_code == 400


def test_quiz_submit_and_progress(client):
    response = client.post("/quiz/aptitude", data={"qid": ["apt1"], "q_apt1": "1"})
    assert response.status_code == 200
    assert b"1 / 1" in response.data
    assert b"100.0" in client.get("/progress").data


def test_quiz_invalid_category(client):
    assert client.get("/quiz/maths").status_code == 400


def test_quiz_empty_submission(client):
    assert client.post("/quiz/hr", data={}).status_code == 400


def test_interview_invalid_category(client):
    assert client.get("/interview?category=aptitude").status_code == 400


def test_unknown_page_is_404(client):
    response = client.get("/nope")
    assert response.status_code == 404
    assert b"Page not found" in response.data


def test_assess_keeps_values_after_error(client):
    response = client.post("/assess", data={**FORM, "days": "0", "coding": "5"})
    assert response.status_code == 400
    assert b'value="0"' in response.data


def test_dashboard_sections(client):
    html = client.get("/").data
    assert b"Skill profile" in html
    assert b"Practice areas" in html


def test_static_assets_served(client):
    for path in ("/static/css/style.css", "/static/js/app.js", "/static/js/radar.js"):
        assert client.get(path).status_code == 200


def test_progress_shows_history(client):
    client.post("/quiz/coding", data={"qid": ["cod1"], "q_cod1": "3"})
    html = client.get("/progress").data
    assert b'data-spark="100.0"' in html
