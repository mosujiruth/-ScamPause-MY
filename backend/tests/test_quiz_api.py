
import pytest

from app import app
from game import quiz_engine


# ==========================================
# FIXTURES
# ==========================================

@pytest.fixture(autouse=True)
def reset_sessions():

    quiz_engine.QUIZ_SESSIONS.clear()

    yield

    quiz_engine.QUIZ_SESSIONS.clear()


@pytest.fixture
def client():

    app.config["TESTING"] = True

    with app.test_client() as test_client:

        yield test_client


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def start_quiz(client, language="en", count=7):

    response = client.post(
        "/api/game/quiz/start",
        json={
            "language": language,
            "question_count": count
        }
    )

    return response


def get_private_question(session_id, question_id):

    session = quiz_engine.QUIZ_SESSIONS[session_id]

    return next(
        question
        for question in session["questions"]
        if question["id"] == question_id
    )


def answer_all_questions(client, quiz):

    for question in quiz["questions"]:

        private_question = get_private_question(
            quiz["session_id"],
            question["id"]
        )

        response = client.post(
            "/api/game/quiz/answer",
            json={
                "session_id": quiz["session_id"],
                "question_id": question["id"],
                "selected_answer": private_question["correct_answer"]
            }
        )

        assert response.status_code == 200


# ==========================================
# 1. START QUIZ API TESTS
# ==========================================

def test_start_quiz_api_success(client):

    response = start_quiz(client)

    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["total_questions"] == 7
    assert len(data["questions"]) == 7
    assert data["session_id"]


def test_start_malay_quiz_api(client):

    response = start_quiz(
        client,
        language="ms"
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["language"] == "ms"
    assert data["total_questions"] == 7


def test_quiz_api_hides_correct_answers(client):

    response = start_quiz(client)

    data = response.get_json()

    for question in data["questions"]:

        assert "correct_answer" not in question
        assert "explanation" not in question


def test_start_quiz_invalid_language(client):

    response = client.post(
        "/api/game/quiz/start",
        json={
            "language": "fr",
            "question_count": 7
        }
    )

    assert response.status_code == 400
    assert response.get_json()["status"] == "error"


def test_start_quiz_invalid_count(client):

    response = client.post(
        "/api/game/quiz/start",
        json={
            "language": "en",
            "question_count": 0
        }
    )

    assert response.status_code == 400


def test_start_quiz_invalid_json(client):

    response = client.post(
        "/api/game/quiz/start",
        json=[]
    )

    assert response.status_code == 400


# ==========================================
# 2. SUBMIT ANSWER API TESTS
# ==========================================

def test_submit_correct_answer_api(client):

    quiz = start_quiz(
        client,
        count=1
    ).get_json()

    question = quiz["questions"][0]

    private_question = get_private_question(
        quiz["session_id"],
        question["id"]
    )

    response = client.post(
        "/api/game/quiz/answer",
        json={
            "session_id": quiz["session_id"],
            "question_id": question["id"],
            "selected_answer": private_question["correct_answer"]
        }
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["is_correct"] is True
    assert data["points_awarded"] == 10


def test_submit_incorrect_answer_api(client):

    quiz = start_quiz(
        client,
        count=1
    ).get_json()

    question = quiz["questions"][0]

    private_question = get_private_question(
        quiz["session_id"],
        question["id"]
    )

    wrong_answer = (
        private_question["correct_answer"] + 1
    ) % len(question["options"])

    response = client.post(
        "/api/game/quiz/answer",
        json={
            "session_id": quiz["session_id"],
            "question_id": question["id"],
            "selected_answer": wrong_answer
        }
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["is_correct"] is False
    assert data["points_awarded"] == 0


def test_submit_answer_unknown_session(client):

    response = client.post(
        "/api/game/quiz/answer",
        json={
            "session_id": "invalid_session",
            "question_id": "en_urgency_01",
            "selected_answer": 0
        }
    )

    assert response.status_code == 400


def test_submit_answer_missing_fields(client):

    response = client.post(
        "/api/game/quiz/answer",
        json={}
    )

    assert response.status_code == 400


def test_duplicate_answer_api_rejected(client):

    quiz = start_quiz(
        client,
        count=1
    ).get_json()

    question = quiz["questions"][0]

    private_question = get_private_question(
        quiz["session_id"],
        question["id"]
    )

    body = {
        "session_id": quiz["session_id"],
        "question_id": question["id"],
        "selected_answer": private_question["correct_answer"]
    }

    first_response = client.post(
        "/api/game/quiz/answer",
        json=body
    )

    second_response = client.post(
        "/api/game/quiz/answer",
        json=body
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


# ==========================================
# 3. FINISH QUIZ API TESTS
# ==========================================

def test_finish_incomplete_quiz_rejected(client):

    quiz = start_quiz(client).get_json()

    response = client.post(
        "/api/game/quiz/finish",
        json={
            "session_id": quiz["session_id"]
        }
    )

    assert response.status_code == 400


def test_finish_perfect_quiz_api(client):

    quiz = start_quiz(client).get_json()

    answer_all_questions(client, quiz)

    response = client.post(
        "/api/game/quiz/finish",
        json={
            "session_id": quiz["session_id"]
        }
    )

    data = response.get_json()

    assert response.status_code == 200
    assert data["status"] == "success"
    assert data["quiz_status"] == "completed"

    assert data["results"]["score"] == 70
    assert data["results"]["maximum_score"] == 70
    assert data["results"]["correct_answers"] == 7
    assert data["results"]["incorrect_answers"] == 0
    assert data["results"]["accuracy"] == 100.0
    assert data["results"]["xp_earned"] == 35


def test_finish_unknown_session_api(client):

    response = client.post(
        "/api/game/quiz/finish",
        json={
            "session_id": "invalid_session"
        }
    )

    assert response.status_code == 400


def test_finish_quiz_twice_api(client):

    quiz = start_quiz(client).get_json()

    answer_all_questions(client, quiz)

    body = {
        "session_id": quiz["session_id"]
    }

    first_response = client.post(
        "/api/game/quiz/finish",
        json=body
    )

    second_response = client.post(
        "/api/game/quiz/finish",
        json=body
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 400


def test_answer_after_completion_api(client):

    quiz = start_quiz(client).get_json()

    answer_all_questions(client, quiz)

    first_question = quiz["questions"][0]

    private_question = get_private_question(
        quiz["session_id"],
        first_question["id"]
    )

    client.post(
        "/api/game/quiz/finish",
        json={
            "session_id": quiz["session_id"]
        }
    )

    response = client.post(
        "/api/game/quiz/answer",
        json={
            "session_id": quiz["session_id"],
            "question_id": first_question["id"],
            "selected_answer": private_question["correct_answer"]
        }
    )

    assert response.status_code == 400
