
import random
import uuid

from game.quiz_data import (
    get_questions,
    POINTS_PER_QUESTION,
    SUPPORTED_LANGUAGES
)


# ==========================================
# 1. GAME CONFIGURATION
# ==========================================

DEFAULT_QUESTION_COUNT = 7

XP_PER_CORRECT_ANSWER = 5

# Temporary in-memory session storage.
# Later, we can migrate this to a database.

QUIZ_SESSIONS = {}


# ==========================================
# 2. PREPARE PUBLIC QUESTION
# ==========================================

def prepare_public_question(question):

    # Never expose the correct answer
    # before the player submits an answer.

    return {

        "id": question["id"],

        "language": question["language"],

        "tactic": question["tactic"],

        "question": question["question"],

        "scenario": question["scenario"],

        "options": question["options"],

        "points": question["points"]

    }


# ==========================================
# 3. START QUIZ
# ==========================================

def start_quiz(
    language="en",
    question_count=None,
    tactic=None
):

    if question_count is not None:

        if (
            isinstance(question_count, bool)
            or not isinstance(question_count, int)
        ):

            raise TypeError(
                "Question count must be an integer."
            )

        if question_count < 1:

            raise ValueError(
                "Question count must be at least 1."
            )

    # Retrieve available questions

    available_questions = get_questions(
        language=language,
        tactic=tactic
    )

    if not available_questions:

        raise ValueError(
            "No questions available for this quiz."
        )

    if question_count is None:

        question_count = min(
            DEFAULT_QUESTION_COUNT,
            len(available_questions)
        )

    if question_count > len(available_questions):

        raise ValueError(
            "Requested question count exceeds available questions."
        )

    # Randomly select questions

    selected_questions = random.sample(
        available_questions,
        question_count
    )

    # Generate unique session ID

    session_id = uuid.uuid4().hex

    # Store private game session

    QUIZ_SESSIONS[session_id] = {

        "session_id": session_id,

        "language": language,

        "questions": selected_questions,

        "answers": {},

        "score": 0,

        "status": "active",

        "total_questions": question_count

    }

    # Return questions without answer keys

    return {

        "session_id": session_id,

        "language": language,

        "total_questions": question_count,

        "points_per_question": POINTS_PER_QUESTION,

        "xp_per_correct_answer": XP_PER_CORRECT_ANSWER,

        "questions": [

            prepare_public_question(question)

            for question in selected_questions

        ]

    }


# ==========================================
# 4. SUBMIT ANSWER
# ==========================================

def submit_answer(
    session_id,
    question_id,
    selected_answer
):

    # Validate session ID

    if not isinstance(session_id, str) or not session_id:

        raise ValueError("Invalid session ID.")

    # Validate question ID

    if not isinstance(question_id, str) or not question_id:

        raise ValueError("Invalid question ID.")

    # Validate answer

    if (
        isinstance(selected_answer, bool)
        or not isinstance(selected_answer, int)
    ):

        raise TypeError(
            "Selected answer must be an integer."
        )

    # Find session

    session = QUIZ_SESSIONS.get(session_id)

    if session is None:

        raise ValueError(
            "Quiz session not found."
        )

    if session["status"] != "active":

        raise ValueError(
            "Quiz session is no longer active."
        )

    # Find question inside current session

    question = next(

        (
            item for item in session["questions"]
            if item["id"] == question_id
        ),

        None

    )

    if question is None:

        raise ValueError(
            "Question does not belong to this session."
        )

    # Prevent answering twice

    if question_id in session["answers"]:

        raise ValueError(
            "This question has already been answered."
        )

    # Validate answer range

    if not 0 <= selected_answer < len(question["options"]):

        raise ValueError(
            "Selected answer is out of range."
        )

    # Check answer

    correct_answer = question["correct_answer"]

    is_correct = (
        selected_answer == correct_answer
    )

    # Calculate points

    points_awarded = (

        question["points"]

        if is_correct

        else 0

    )

    # Update score

    session["score"] += points_awarded

    # Record player's answer

    session["answers"][question_id] = {

        "selected_answer": selected_answer,

        "is_correct": is_correct,

        "points_awarded": points_awarded

    }

    answered_questions = len(session["answers"])

    remaining_questions = (

        session["total_questions"]
        - answered_questions

    )

    # Return feedback

    return {

        "question_id": question_id,

        "is_correct": is_correct,

        "selected_answer": selected_answer,

        "correct_answer": correct_answer,

        "correct_option": question["options"][correct_answer],

        "explanation": question["explanation"],

        "points_awarded": points_awarded,

        "current_score": session["score"],

        "answered_questions": answered_questions,

        "remaining_questions": remaining_questions

    }


# ==========================================
# 5. CALCULATE SCORE
# ==========================================

def calculate_score(session):

    correct_answers = sum(

        1 for answer in session["answers"].values()

        if answer["is_correct"]

    )

    incorrect_answers = (

        len(session["answers"])
        - correct_answers

    )

    total_questions = session["total_questions"]

    accuracy = (

        round(
            (correct_answers / total_questions) * 100,
            2
        )

        if total_questions > 0

        else 0

    )

    xp_earned = (

        correct_answers * XP_PER_CORRECT_ANSWER

    )

    return {

        "score": session["score"],

        "maximum_score": (
            total_questions * POINTS_PER_QUESTION
        ),

        "correct_answers": correct_answers,

        "incorrect_answers": incorrect_answers,

        "total_questions": total_questions,

        "accuracy": accuracy,

        "xp_earned": xp_earned

    }


# ==========================================
# 6. FINISH QUIZ
# ==========================================

def finish_quiz(session_id):

    if not isinstance(session_id, str) or not session_id:

        raise ValueError("Invalid session ID.")

    session = QUIZ_SESSIONS.get(session_id)

    if session is None:

        raise ValueError("Quiz session not found.")

    if session["status"] != "active":

        raise ValueError("Quiz session is already completed.")

    # Require every question to be answered

    if len(session["answers"]) != session["total_questions"]:

        raise ValueError(
            "Answer all questions before finishing the quiz."
        )

    # Calculate final results

    results = calculate_score(session)

    # Mark session as completed

    session["status"] = "completed"

    # Return final summary

    return {

        "status": "completed",

        "session_id": session_id,

        "results": results

    }


# ==========================================
# 7. MANUAL ENGINE TEST
# ==========================================

if __name__ == "__main__":

    print("\nSCAMPAUSE CHALLENGE - QUIZ ENGINE TEST")

    print("=" * 55)

    # Start quiz

    quiz = start_quiz(
        language="en",
        question_count=7
    )

    print("\nQUIZ STARTED SUCCESSFULLY!")

    print("Session ID:", quiz["session_id"])

    print("Total questions:", quiz["total_questions"])

    print("\nFIRST QUESTION:")

    first_question = quiz["questions"][0]

    print(first_question["scenario"])

    print("\nOPTIONS:")

    for index, option in enumerate(
        first_question["options"]
    ):

        print(f"{index}. {option}")

    # Verify answers are hidden

    assert all(
        "correct_answer" not in question
        for question in quiz["questions"]
    )

    print("\nANSWER KEY SECURITY CHECK: PASSED!")

    # Submit first answer for demonstration

    demo_answer = submit_answer(

        quiz["session_id"],

        first_question["id"],

        0

    )

    print("\nDEMO ANSWER SUBMITTED!")

    print("Correct:", demo_answer["is_correct"])

    print("Points awarded:", demo_answer["points_awarded"])

    print("Current score:", demo_answer["current_score"])

    print("\nQUIZ ENGINE BASIC TEST COMPLETED!")
