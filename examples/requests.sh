#!/usr/bin/env bash
# Example calls against a local stack (docker compose up -d).
# The agent workflow must be active before the /webhook/ URL answers.
N8N=${N8N_URL:-http://localhost:5678}
API=${API_URL:-http://localhost:8000}

echo "--- 0. ingest the course notes (once, and after each change to a note)"
curl -s -X POST "$N8N/webhook/ingest-course-notes" -o /dev/null -w "%{http_code}\n"

echo "--- 1. concept question (uses the RAG tool)"
curl -s -X POST "$N8N/webhook/course-assistant" \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the difference between a test and a production webhook URL in n8n?", "learner_id": "l001"}'

echo; echo "--- 2. learner progress (uses the HTTP tool, GET /learners/{id}/progress)"
curl -s -X POST "$N8N/webhook/course-assistant" \
  -H "Content-Type: application/json" \
  -d '{"question": "Where am I in the course and what should I study next?", "learner_id": "l001", "session_id": "demo-1"}'

echo; echo "--- 3. quiz grading (uses the HTTP tool, POST /quiz/grade)"
curl -s -X POST "$N8N/webhook/course-assistant" \
  -H "Content-Type: application/json" \
  -d '{"question": "For quiz-apis I answered q1: b, q2: a, q3: a. How did I do?", "learner_id": "l001"}'

echo; echo "--- 4. invalid input (400 from the validation branch)"
curl -s -w "\n%{http_code}\n" -X POST "$N8N/webhook/course-assistant" \
  -H "Content-Type: application/json" \
  -d '{"question": "", "learner_id": "not valid!"}'

echo; echo "--- the progress API can be called directly too"
curl -s "$API/learners/l001/progress"
echo
curl -s -X POST "$API/quiz/grade" -H "Content-Type: application/json" \
  -d '{"quiz_id": "quiz-apis", "answers": {"q1": "b", "q2": "c", "q3": "a"}}'
echo
