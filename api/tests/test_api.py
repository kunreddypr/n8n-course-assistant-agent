from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_progress_known_learner():
    r = client.get("/learners/l001/progress")
    assert r.status_code == 200
    body = r.json()
    assert body["learner_id"] == "l001"
    assert 0 <= body["completion_pct"] <= 100
    assert body["next_module"] is not None
    assert body["next_module"]["id"] not in body["completed_modules"]


def test_progress_unknown_learner_404():
    r = client.get("/learners/nobody/progress")
    assert r.status_code == 404


def test_quiz_does_not_leak_answers():
    r = client.get("/quizzes/quiz-apis")
    assert r.status_code == 200
    for q in r.json()["questions"]:
        assert "answer" not in q
        assert "explanation" not in q


def test_grade_all_correct():
    r = client.post(
        "/quiz/grade",
        json={"quiz_id": "quiz-apis", "answers": {"q1": "b", "q2": "c", "q3": "a"}},
    )
    assert r.status_code == 200
    body = r.json()
    assert body["score"] == body["total"] == 3
    assert body["percent"] == 100


def test_grade_partial_and_missing_answer():
    r = client.post(
        "/quiz/grade",
        json={"quiz_id": "quiz-apis", "answers": {"q1": "B", "q2": "a"}},
    )
    body = r.json()
    assert body["score"] == 1
    assert body["results"][2]["answered"] is False


def test_grade_unknown_quiz_404():
    r = client.post("/quiz/grade", json={"quiz_id": "nope", "answers": {}})
    assert r.status_code == 404


def test_grade_bad_payload_422():
    r = client.post("/quiz/grade", json={"quiz_id": "quiz-apis"})
    assert r.status_code == 422
