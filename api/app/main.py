"""Small learner progress / quiz API used as a tool by the n8n agent."""
import json
from pathlib import Path

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

app = FastAPI(title="Learner progress API", version="0.1.0")


def _load(name: str):
    with open(DATA_DIR / name, encoding="utf-8") as f:
        return json.load(f)


LEARNERS = {l["learner_id"]: l for l in _load("learners.json")}
QUIZZES = {q["quiz_id"]: q for q in _load("quizzes.json")}
MODULES = _load("modules.json")


class GradeRequest(BaseModel):
    quiz_id: str = Field(min_length=1, max_length=50)
    answers: dict[str, str] = Field(
        description="question id -> chosen option letter, e.g. {'q1': 'b'}"
    )


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/learners/{learner_id}/progress")
def learner_progress(learner_id: str):
    learner = LEARNERS.get(learner_id)
    if learner is None:
        raise HTTPException(status_code=404, detail=f"unknown learner '{learner_id}'")

    done = learner["completed_modules"]
    remaining = [m for m in MODULES if m["id"] not in done]
    next_module = remaining[0] if remaining else None
    return {
        "learner_id": learner_id,
        "name": learner["name"],
        "track": learner["track"],
        "completed_modules": done,
        "total_modules": len(MODULES),
        "completion_pct": round(100 * len(done) / len(MODULES)),
        "next_module": next_module,
        "quiz_scores": learner["quiz_scores"],
        "last_activity": learner["last_activity"],
    }


@app.get("/quizzes/{quiz_id}")
def get_quiz(quiz_id: str):
    quiz = QUIZZES.get(quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail=f"unknown quiz '{quiz_id}'")
    # never expose the answer key
    questions = [
        {"id": q["id"], "question": q["question"], "options": q["options"]}
        for q in quiz["questions"]
    ]
    return {"quiz_id": quiz_id, "title": quiz["title"], "questions": questions}


@app.post("/quiz/grade")
def grade_quiz(req: GradeRequest):
    quiz = QUIZZES.get(req.quiz_id)
    if quiz is None:
        raise HTTPException(status_code=404, detail=f"unknown quiz '{req.quiz_id}'")

    results = []
    score = 0
    for q in quiz["questions"]:
        given = req.answers.get(q["id"])
        correct = given is not None and given.strip().lower() == q["answer"]
        score += int(correct)
        results.append(
            {
                "question_id": q["id"],
                "answered": given is not None,
                "correct": correct,
                "explanation": q["explanation"],
            }
        )
    total = len(quiz["questions"])
    return {
        "quiz_id": req.quiz_id,
        "score": score,
        "total": total,
        "percent": round(100 * score / total),
        "results": results,
    }
