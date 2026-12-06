
import pytest

from game.arena_engine import (
    start_arena,
    submit_arena_answer,
    finish_arena,
    ARENA_SESSIONS
)

from game.quiz_data import TACTIC_LABELS


# ==========================================
# FIXTURE
# ==========================================

@pytest.fixture(autouse=True)
def reset_arena_sessions():

    ARENA_SESSIONS.clear()

    yield

    ARENA_SESSIONS.clear()


# ==========================================
# HELPER
# ==========================================

def create_arena(
    language="en",
    difficulty="easy",
    scenario_count=1
):

    arena = start_arena(
        language=language,
        difficulty=difficulty,
        scenario_count=scenario_count
    )

    scenario = arena["scenarios"][0]

    private_scenario = next(
        item for item in ARENA_SESSIONS[
            arena["session_id"]
        ]["scenarios"]
        if item["id"] == scenario["id"]
    )

    return arena, scenario, private_scenario


# ==========================================
# 1. START ARENA TESTS
# ==========================================

def test_start_arena_successfully():

    arena = start_arena(
        language="en",
        difficulty="easy",
        scenario_count=2
    )

    assert arena["language"] == "en"
    assert arena["total_scenarios"] == 2
    assert len(arena["scenarios"]) == 2


def test_unique_session_ids():

    first = start_arena(
        language="en",
        scenario_count=1
    )

    second = start_arena(
        language="en",
        scenario_count=1
    )

    assert first["session_id"] != second["session_id"]


def test_answer_keys_are_hidden():

    arena = start_arena(
        language="en",
        scenario_count=2
    )

    for scenario in arena["scenarios"]:

        assert "expected_tactics" not in scenario
        assert "evidence" not in scenario
        assert "explanation" not in scenario


def test_malay_arena_starts_successfully():

    arena = start_arena(
        language="ms",
        difficulty="easy",
        scenario_count=2
    )

    assert arena["language"] == "ms"
    assert len(arena["scenarios"]) == 2


def test_difficulty_filter():

    arena = start_arena(
        language="en",
        difficulty="hard",
        scenario_count=2
    )

    for scenario in arena["scenarios"]:

        assert scenario["difficulty"] == "hard"


def test_all_tactic_options_available():

    arena = start_arena(
        language="en",
        scenario_count=1
    )

    options = arena["scenarios"][0]["options"]

    assert len(options) == 7

    assert {
        item["tactic"] for item in options
    } == set(TACTIC_LABELS)


def test_unsupported_language():

    with pytest.raises(ValueError):

        start_arena(language="fr")


def test_unsupported_difficulty():

    with pytest.raises(ValueError):

        start_arena(
            language="en",
            difficulty="expert"
        )


def test_invalid_scenario_count_type():

    with pytest.raises(TypeError):

        start_arena(
            language="en",
            scenario_count="five"
        )


def test_boolean_scenario_count_rejected():

    with pytest.raises(TypeError):

        start_arena(
            language="en",
            scenario_count=True
        )


def test_zero_scenario_count_rejected():

    with pytest.raises(ValueError):

        start_arena(
            language="en",
            scenario_count=0
        )


def test_scenario_count_exceeds_available():

    with pytest.raises(ValueError):

        start_arena(
            language="en",
            difficulty="easy",
            scenario_count=3
        )


# ==========================================
# 2. ANSWER SUBMISSION TESTS
# ==========================================

def test_perfect_answer_awards_points_and_xp():

    arena, scenario, private = create_arena()

    expected = private["expected_tactics"]

    result = submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        expected
    )

    assert result["is_perfect"] is True

    assert result["points_awarded"] == len(expected) * 10

    assert result["xp_awarded"] == len(expected) * 5


def test_partial_answer_awards_correct_points():

    arena, scenario, private = create_arena()

    expected = private["expected_tactics"]

    result = submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        expected[:1]
    )

    assert result["points_awarded"] == 10
    assert result["xp_awarded"] == 5

    assert len(result["missed_tactics"]) == len(expected) - 1


def test_wrong_answer_gets_zero_points():

    arena, scenario, private = create_arena()

    wrong_tactic = next(
        tactic for tactic in TACTIC_LABELS
        if tactic not in private["expected_tactics"]
    )

    result = submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        [wrong_tactic]
    )

    assert result["points_awarded"] == 0
    assert result["xp_awarded"] == 0


def test_duplicate_tactic_selection_rejected():

    arena, scenario, private = create_arena()

    tactic = private["expected_tactics"][0]

    with pytest.raises(ValueError):

        submit_arena_answer(
            arena["session_id"],
            scenario["id"],
            [tactic, tactic]
        )


def test_invalid_tactic_rejected():

    arena, scenario, private = create_arena()

    with pytest.raises(ValueError):

        submit_arena_answer(
            arena["session_id"],
            scenario["id"],
            ["invalid_tactic"]
        )


def test_invalid_tactic_type_rejected():

    arena, scenario, private = create_arena()

    with pytest.raises(TypeError):

        submit_arena_answer(
            arena["session_id"],
            scenario["id"],
            [123]
        )


def test_unknown_session_rejected():

    with pytest.raises(ValueError):

        submit_arena_answer(
            "unknown_session",
            "en_easy_01",
            ["urgency"]
        )


def test_wrong_scenario_rejected():

    arena, scenario, private = create_arena()

    with pytest.raises(ValueError):

        submit_arena_answer(
            arena["session_id"],
            "unknown_scenario",
            ["urgency"]
        )


def test_duplicate_scenario_answer_rejected():

    arena, scenario, private = create_arena()

    expected = private["expected_tactics"]

    submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        expected
    )

    with pytest.raises(ValueError):

        submit_arena_answer(
            arena["session_id"],
            scenario["id"],
            expected
        )


# ==========================================
# 3. GAME COMPLETION TESTS
# ==========================================

def test_incomplete_arena_cannot_finish():

    arena = start_arena(
        language="en",
        scenario_count=2
    )

    with pytest.raises(ValueError):

        finish_arena(arena["session_id"])


def test_perfect_arena_results():

    arena, scenario, private = create_arena()

    expected = private["expected_tactics"]

    submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        expected
    )

    result = finish_arena(arena["session_id"])

    results = result["results"]

    assert result["game_status"] == "completed"

    assert results["accuracy"] == 100.0

    assert results["perfect_scenarios"] == 1

    assert results["correctly_identified_tactics"] == len(expected)

    assert results["xp_earned"] == len(expected) * 5


def test_completed_arena_cannot_finish_again():

    arena, scenario, private = create_arena()

    submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        private["expected_tactics"]
    )

    finish_arena(arena["session_id"])

    with pytest.raises(ValueError):

        finish_arena(arena["session_id"])


def test_completed_arena_rejects_new_answers():

    arena, scenario, private = create_arena()

    submit_arena_answer(
        arena["session_id"],
        scenario["id"],
        private["expected_tactics"]
    )

    finish_arena(arena["session_id"])

    with pytest.raises(ValueError):

        submit_arena_answer(
            arena["session_id"],
            scenario["id"],
            private["expected_tactics"]
        )
