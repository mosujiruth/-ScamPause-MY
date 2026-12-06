
import pytest

from game import quiz_engine
from game.quiz_data import get_questions


# ==========================================
# FIXTURE: RESET QUIZ SESSIONS
# ==========================================

@pytest.fixture(autouse=True)
def reset_sessions():

    quiz_engine.QUIZ_SESSIONS.clear()

    yield

    quiz_engine.QUIZ_SESSIONS.clear()


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def complete_quiz(session_id):

    session = quiz_engine.QUIZ_SESSIONS[session_id]

    for question in session["questions"]:

        quiz_engine.submit_answer(
            session_id,
            question["id"],
            question["correct_answer"]
        )


# ==========================================
# 1. QUIZ START TESTS
# ==========================================

def test_start_quiz_successfully():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    assert quiz["total_questions"] == 7
    assert len(quiz["questions"]) == 7
    assert quiz["language"] == "en"
    assert quiz["session_id"] in quiz_engine.QUIZ_SESSIONS


def test_unique_session_ids():

    quiz1 = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    quiz2 = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    assert quiz1["session_id"] != quiz2["session_id"]


def test_questions_have_unique_ids():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    ids = [
        question["id"]
        for question in quiz["questions"]
    ]

    assert len(ids) == len(set(ids))


def test_correct_answers_are_hidden():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    for question in quiz["questions"]:

        assert "correct_answer" not in question
        assert "explanation" not in question


def test_malay_quiz_starts_successfully():

    quiz = quiz_engine.start_quiz(
        language="ms",
        question_count=7
    )

    assert quiz["language"] == "ms"
    assert quiz["total_questions"] == 7


def test_tactic_specific_quiz():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1,
        tactic="urgency"
    )

    assert quiz["questions"][0]["tactic"] == "urgency"


# ==========================================
# 2. INPUT VALIDATION TESTS
# ==========================================

def test_unsupported_language():

    with pytest.raises(ValueError):

        quiz_engine.start_quiz(
            language="fr"
        )


def test_invalid_question_count_type():

    with pytest.raises(TypeError):

        quiz_engine.start_quiz(
            language="en",
            question_count="seven"
        )


def test_boolean_question_count_rejected():

    with pytest.raises(TypeError):

        quiz_engine.start_quiz(
            language="en",
            question_count=True
        )


def test_zero_question_count_rejected():

    with pytest.raises(ValueError):

        quiz_engine.start_quiz(
            language="en",
            question_count=0
        )


def test_question_count_exceeds_available():

    available = get_questions(language="en")

    with pytest.raises(ValueError):

        quiz_engine.start_quiz(
            language="en",
            question_count=len(available) + 1
        )


# ==========================================
# 3. ANSWER SUBMISSION TESTS
# ==========================================

def test_correct_answer_awards_points():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    question = quiz["questions"][0]

    private_question = next(
        item for item in
        quiz_engine.QUIZ_SESSIONS[quiz["session_id"]]["questions"]
        if item["id"] == question["id"]
    )

    result = quiz_engine.submit_answer(
        quiz["session_id"],
        question["id"],
        private_question["correct_answer"]
    )

    assert result["is_correct"] is True
    assert result["points_awarded"] == question["points"]
    assert result["current_score"] == question["points"]


def test_incorrect_answer_awards_zero_points():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    question = quiz["questions"][0]

    private_question = quiz_engine.QUIZ_SESSIONS[
        quiz["session_id"]
    ]["questions"][0]

    wrong_answer = (
        private_question["correct_answer"] + 1
    ) % len(question["options"])

    result = quiz_engine.submit_answer(
        quiz["session_id"],
        question["id"],
        wrong_answer
    )

    assert result["is_correct"] is False
    assert result["points_awarded"] == 0
    assert result["current_score"] == 0


def test_duplicate_answer_is_rejected():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    question = quiz["questions"][0]

    private_question = quiz_engine.QUIZ_SESSIONS[
        quiz["session_id"]
    ]["questions"][0]

    answer = private_question["correct_answer"]

    quiz_engine.submit_answer(
        quiz["session_id"],
        question["id"],
        answer
    )

    with pytest.raises(ValueError):

        quiz_engine.submit_answer(
            quiz["session_id"],
            question["id"],
            answer
        )


def test_unknown_session_is_rejected():

    with pytest.raises(ValueError):

        quiz_engine.submit_answer(
            "invalid_session",
            "en_urgency_01",
            0
        )


def test_question_not_in_session_is_rejected():

    available = get_questions(language="en")

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    selected_ids = {
        question["id"]
        for question in quiz["questions"]
    }

    foreign_question = next(
        question
        for question in available
        if question["id"] not in selected_ids
    )

    with pytest.raises(ValueError):

        quiz_engine.submit_answer(
            quiz["session_id"],
            foreign_question["id"],
            0
        )


def test_invalid_answer_type_is_rejected():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    question = quiz["questions"][0]

    with pytest.raises(TypeError):

        quiz_engine.submit_answer(
            quiz["session_id"],
            question["id"],
            True
        )


def test_answer_out_of_range_is_rejected():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=1
    )

    question = quiz["questions"][0]

    with pytest.raises(ValueError):

        quiz_engine.submit_answer(
            quiz["session_id"],
            question["id"],
            999
        )


# ==========================================
# 4. QUIZ COMPLETION TESTS
# ==========================================

def test_incomplete_quiz_cannot_finish():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    with pytest.raises(ValueError):

        quiz_engine.finish_quiz(
            quiz["session_id"]
        )


def test_perfect_quiz_results():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    complete_quiz(quiz["session_id"])

    result = quiz_engine.finish_quiz(
        quiz["session_id"]
    )

    results = result["results"]

    assert result["status"] == "completed"
    assert results["score"] == 70
    assert results["maximum_score"] == 70
    assert results["correct_answers"] == 7
    assert results["incorrect_answers"] == 0
    assert results["accuracy"] == 100.0
    assert results["xp_earned"] == 35


def test_completed_quiz_cannot_finish_again():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    complete_quiz(quiz["session_id"])

    quiz_engine.finish_quiz(
        quiz["session_id"]
    )

    with pytest.raises(ValueError):

        quiz_engine.finish_quiz(
            quiz["session_id"]
        )


def test_completed_quiz_rejects_new_answers():

    quiz = quiz_engine.start_quiz(
        language="en",
        question_count=7
    )

    session = quiz_engine.QUIZ_SESSIONS[
        quiz["session_id"]
    ]

    first_question = session["questions"][0]

    complete_quiz(quiz["session_id"])

    quiz_engine.finish_quiz(
        quiz["session_id"]
    )

    with pytest.raises(ValueError):

        quiz_engine.submit_answer(
            quiz["session_id"],
            first_question["id"],
            first_question["correct_answer"]
        )
