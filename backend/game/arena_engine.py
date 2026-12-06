
import random
import uuid

from .arena_data import (
    get_scenarios,
    get_tactic_options,
    POINTS_PER_CORRECT_TACTIC,
    XP_PER_CORRECT_TACTIC
)

from .quiz_data import (
    TACTIC_LABELS,
    SUPPORTED_LANGUAGES
)


# ==========================================
# 1. BOT ARENA CONFIGURATION
# ==========================================

DEFAULT_SCENARIO_COUNT = 5

# Temporary in-memory session storage.
# Can migrate to database later.

ARENA_SESSIONS = {}


# ==========================================
# 2. PREPARE PUBLIC SCENARIO
# ==========================================

def prepare_public_scenario(scenario, options):

    # Never reveal expected tactics before submission.

    return {

        "id": scenario["id"],

        "language": scenario["language"],

        "difficulty": scenario["difficulty"],

        "message": scenario["message"],

        "options": options

    }


# ==========================================
# 3. START BOT ARENA
# ==========================================

def start_arena(
    language="en",
    difficulty=None,
    scenario_count=None
):

    if not isinstance(language, str):
        raise TypeError("Language must be a string.")

    language = language.strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported arena language.")

    if difficulty is not None:

        if not isinstance(difficulty, str):
            raise TypeError("Difficulty must be a string.")

        difficulty = difficulty.strip().lower()

    if scenario_count is not None:

        if (
            isinstance(scenario_count, bool)
            or not isinstance(scenario_count, int)
        ):
            raise TypeError("Scenario count must be an integer.")

        if scenario_count < 1:
            raise ValueError("Scenario count must be at least 1.")

    # Retrieve available scenarios.

    available_scenarios = get_scenarios(
        language=language,
        difficulty=difficulty
    )

    if not available_scenarios:
        raise ValueError("No scenarios available.")

    # Set default scenario count.

    if scenario_count is None:

        scenario_count = min(
            DEFAULT_SCENARIO_COUNT,
            len(available_scenarios)
        )

    if scenario_count > len(available_scenarios):

        raise ValueError(
            "Requested scenario count exceeds available scenarios."
        )

    # Randomly select scenarios.

    selected_scenarios = random.sample(
        available_scenarios,
        scenario_count
    )

    # Generate unique session ID.

    session_id = uuid.uuid4().hex

    # Get localized tactic options.

    options = get_tactic_options(language)

    public_options = [

        {
            "tactic": tactic,
            "label": options[tactic]
        }

        for tactic in TACTIC_LABELS

    ]

    # Store private session.

    ARENA_SESSIONS[session_id] = {

        "session_id": session_id,

        "language": language,

        "difficulty": difficulty,

        "scenarios": selected_scenarios,

        "answers": {},

        "score": 0,

        "xp_earned": 0,

        "status": "active"

    }

    return {

        "session_id": session_id,

        "language": language,

        "difficulty": difficulty or "mixed",

        "total_scenarios": scenario_count,

        "points_per_correct_tactic": (
            POINTS_PER_CORRECT_TACTIC
        ),

        "xp_per_correct_tactic": (
            XP_PER_CORRECT_TACTIC
        ),

        "scenarios": [

            prepare_public_scenario(
                scenario,
                public_options
            )

            for scenario in selected_scenarios

        ]

    }


# ==========================================
# 4. SUBMIT ARENA ANSWER
# ==========================================

def submit_arena_answer(
    session_id,
    scenario_id,
    selected_tactics
):

    # Validate session ID.

    if not isinstance(session_id, str) or not session_id:
        raise ValueError("Invalid session ID.")

    # Validate scenario ID.

    if not isinstance(scenario_id, str) or not scenario_id:
        raise ValueError("Invalid scenario ID.")

    # Validate selected tactics.

    if not isinstance(selected_tactics, list):
        raise TypeError("Selected tactics must be a list.")

    normalized_tactics = []

    for tactic in selected_tactics:

        if not isinstance(tactic, str):
            raise TypeError("Every selected tactic must be a string.")

        tactic = tactic.strip().lower()

        if tactic not in TACTIC_LABELS:
            raise ValueError("Unsupported selected tactic.")

        if tactic in normalized_tactics:
            raise ValueError("Duplicate tactic selection.")

        normalized_tactics.append(tactic)

    # Find session.

    session = ARENA_SESSIONS.get(session_id)

    if session is None:
        raise ValueError("Arena session not found.")

    if session["status"] != "active":
        raise ValueError("Arena session is no longer active.")

    # Find scenario belonging to session.

    scenario = next(

        (
            item for item in session["scenarios"]
            if item["id"] == scenario_id
        ),

        None

    )

    if scenario is None:
        raise ValueError("Scenario does not belong to this session.")

    # Prevent duplicate answers.

    if scenario_id in session["answers"]:
        raise ValueError("This scenario has already been answered.")

    # Compare selected tactics with actual answers.

    expected = set(scenario["expected_tactics"])

    selected = set(normalized_tactics)

    correct = expected.intersection(selected)

    incorrect = selected.difference(expected)

    missed = expected.difference(selected)

    # Calculate points.
    # Correct tactic: +10 points.
    # Incorrect tactic: -5 points.
    # Minimum score per scenario: 0.

    points_awarded = max(

        0,

        (
            len(correct) * POINTS_PER_CORRECT_TACTIC
            - len(incorrect) * 5
        )

    )

    # Calculate XP from correct tactics only.

    xp_awarded = (
        len(correct) * XP_PER_CORRECT_TACTIC
    )

    # Update session totals.

    session["score"] += points_awarded

    session["xp_earned"] += xp_awarded

    # Record answer privately.

    session["answers"][scenario_id] = {

        "selected_tactics": normalized_tactics,

        "correct_tactics": list(correct),

        "incorrect_tactics": list(incorrect),

        "missed_tactics": list(missed),

        "points_awarded": points_awarded,

        "xp_awarded": xp_awarded

    }

    answered = len(session["answers"])

    remaining = (
        len(session["scenarios"]) - answered
    )

    # Retrieve localized labels.

    labels = get_tactic_options(session["language"])

    return {

        "status": "success",

        "scenario_id": scenario_id,

        "is_perfect": selected == expected,

        "selected_tactics": [

            {
                "tactic": tactic,
                "label": labels[tactic]
            }

            for tactic in normalized_tactics

        ],

        "correct_tactics": [

            {
                "tactic": tactic,
                "label": labels[tactic]
            }

            for tactic in TACTIC_LABELS
            if tactic in correct

        ],

        "incorrect_tactics": [

            {
                "tactic": tactic,
                "label": labels[tactic]
            }

            for tactic in TACTIC_LABELS
            if tactic in incorrect

        ],

        "missed_tactics": [

            {
                "tactic": tactic,
                "label": labels[tactic]
            }

            for tactic in TACTIC_LABELS
            if tactic in missed

        ],

        "evidence": scenario["evidence"],

        "explanation": scenario["explanation"],

        "points_awarded": points_awarded,

        "xp_awarded": xp_awarded,

        "current_score": session["score"],

        "total_xp": session["xp_earned"],

        "answered_scenarios": answered,

        "remaining_scenarios": remaining

    }


# ==========================================
# 5. CALCULATE FINAL RESULTS
# ==========================================

def calculate_arena_results(session):

    total_tactics = sum(

        len(scenario["expected_tactics"])

        for scenario in session["scenarios"]

    )

    correctly_identified = sum(

        len(answer["correct_tactics"])

        for answer in session["answers"].values()

    )

    incorrect_selections = sum(

        len(answer["incorrect_tactics"])

        for answer in session["answers"].values()

    )

    missed_tactics = sum(

        len(answer["missed_tactics"])

        for answer in session["answers"].values()

    )

    perfect_scenarios = sum(

        1

        for answer in session["answers"].values()

        if (
            set(answer["selected_tactics"])
            == (
                set(answer["correct_tactics"])
                | set(answer["missed_tactics"])
            )
            and not answer["incorrect_tactics"]
            and not answer["missed_tactics"]
        )

    )

    accuracy = (

        round(
            (correctly_identified / total_tactics) * 100,
            2
        )

        if total_tactics > 0

        else 0

    )

    maximum_score = sum(

        len(scenario["expected_tactics"])
        * POINTS_PER_CORRECT_TACTIC

        for scenario in session["scenarios"]

    )

    return {

        "score": session["score"],

        "maximum_score": maximum_score,

        "accuracy": accuracy,

        "total_scenarios": len(session["scenarios"]),

        "perfect_scenarios": perfect_scenarios,

        "correctly_identified_tactics": correctly_identified,

        "incorrect_selections": incorrect_selections,

        "missed_tactics": missed_tactics,

        "total_tactics": total_tactics,

        "xp_earned": session["xp_earned"]

    }


# ==========================================
# 6. FINISH BOT ARENA
# ==========================================

def finish_arena(session_id):

    if not isinstance(session_id, str) or not session_id:
        raise ValueError("Invalid session ID.")

    session = ARENA_SESSIONS.get(session_id)

    if session is None:
        raise ValueError("Arena session not found.")

    if session["status"] != "active":
        raise ValueError("Arena session is already completed.")

    # Require every scenario to be answered.

    if len(session["answers"]) != len(session["scenarios"]):

        raise ValueError(
            "Complete all scenarios before finishing the arena."
        )

    # Calculate final results.

    results = calculate_arena_results(session)

    # Mark session completed.

    session["status"] = "completed"

    return {

        "status": "success",

        "session_id": session_id,

        "game_status": "completed",

        "results": results

    }


# ==========================================
# 7. MANUAL ENGINE TEST
# ==========================================

if __name__ == "__main__":

    print("\nSCAMPAUSE BOT ARENA - ENGINE TEST")

    print("=" * 55)

    # Start an Easy English arena.

    arena = start_arena(
        language="en",
        difficulty="easy",
        scenario_count=1
    )

    print("\nARENA STARTED SUCCESSFULLY!")

    print("Session ID:", arena["session_id"])

    print("Total scenarios:", arena["total_scenarios"])

    first_scenario = arena["scenarios"][0]

    print("\nSCENARIO:")

    print(first_scenario["message"])

    # Check answer key is hidden.

    assert "expected_tactics" not in first_scenario

    assert "correct_tactics" not in first_scenario

    print("\nANSWER KEY SECURITY CHECK: PASSED!")

    # Demonstration only:
    # Read the private expected answer for this local test.

    private_session = ARENA_SESSIONS[
        arena["session_id"]
    ]

    expected = private_session["scenarios"][0][
        "expected_tactics"
    ]

    # Submit answer.

    result = submit_arena_answer(

        arena["session_id"],

        first_scenario["id"],

        expected

    )

    print("\nANSWER SUBMITTED!")

    print("Perfect answer:", result["is_perfect"])

    print("Points awarded:", result["points_awarded"])

    print("XP awarded:", result["xp_awarded"])

    # Finish game.

    final_result = finish_arena(
        arena["session_id"]
    )

    print("\nFINAL RESULTS:")

    print(final_result["results"])

    print("\nBOT ARENA ENGINE TEST COMPLETED!")
