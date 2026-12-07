
import pytest

from game.ai_challenge_engine import (
    start_challenge,
    submit_challenge_action,
    finish_challenge,
    CHALLENGE_SESSIONS
)


# ==========================================
# 1. TEST CONFIGURATION
# ==========================================

@pytest.fixture(autouse=True)
def reset_sessions():

    CHALLENGE_SESSIONS.clear()

    yield

    CHALLENGE_SESSIONS.clear()


# ==========================================
# 2. HELPER
# ==========================================

def create_challenge(
    language="en",
    difficulty="easy",
    scenario_count=1
):

    challenge = start_challenge(
        language=language,
        difficulty=difficulty,
        scenario_count=scenario_count
    )

    scenario = challenge["scenarios"][0]

    return challenge, scenario


# ==========================================
# 3. START CHALLENGE TESTS
# ==========================================

def test_start_challenge_successfully():

    challenge = start_challenge(
        language="en",
        difficulty="easy",
        scenario_count=2
    )

    assert challenge["language"] == "en"
    assert challenge["total_scenarios"] == 2
    assert len(challenge["scenarios"]) == 2


def test_unique_session_ids():

    first = start_challenge(
        language="en",
        scenario_count=1
    )

    second = start_challenge(
        language="en",
        scenario_count=1
    )

    assert first["session_id"] != second["session_id"]


def test_malay_challenge_starts():

    challenge = start_challenge(
        language="ms",
        difficulty="easy",
        scenario_count=2
    )

    assert challenge["language"] == "ms"
    assert len(challenge["scenarios"]) == 2


def test_challenge_hides_answer_keys():

    challenge = start_challenge(
        language="en",
        scenario_count=2
    )

    for scenario in challenge["scenarios"]:

        assert "expected_tactics" not in scenario
        assert "evidence" not in scenario
        assert "explanation" not in scenario


def test_four_player_actions_available():

    challenge, scenario = create_challenge()

    assert len(scenario["choices"]) == 4

    action_ids = {
        choice["id"]
        for choice in scenario["choices"]
    }

    assert action_ids == {
        "verify_official",
        "ask_trusted",
        "comply",
        "report_block"
    }


def test_unsupported_language():

    with pytest.raises(ValueError):

        start_challenge(language="fr")


def test_unsupported_difficulty():

    with pytest.raises(ValueError):

        start_challenge(
            language="en",
            difficulty="expert"
        )


def test_invalid_scenario_count_type():

    with pytest.raises(TypeError):

        start_challenge(
            language="en",
            scenario_count="three"
        )


def test_boolean_scenario_count_rejected():

    with pytest.raises(TypeError):

        start_challenge(
            language="en",
            scenario_count=True
        )


def test_zero_scenario_count_rejected():

    with pytest.raises(ValueError):

        start_challenge(
            language="en",
            scenario_count=0
        )


def test_scenario_count_exceeds_available():

    with pytest.raises(ValueError):

        start_challenge(
            language="en",
            difficulty="easy",
            scenario_count=3
        )


# ==========================================
# 4. PLAYER ACTION TESTS
# ==========================================

def test_verify_official_awards_points_and_xp():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    assert result["decision"] == "safe"
    assert result["points_awarded"] == 10
    assert result["xp_awarded"] == 5


def test_ask_trusted_awards_points_and_xp():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "ask_trusted"
    )

    assert result["decision"] == "safe"
    assert result["points_awarded"] == 8
    assert result["xp_awarded"] == 4


def test_report_block_awards_points_and_xp():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "report_block"
    )

    assert result["decision"] == "safe"
    assert result["points_awarded"] == 10
    assert result["xp_awarded"] == 5


def test_comply_is_unsafe_decision():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "comply"
    )

    assert result["decision"] == "unsafe"
    assert result["points_awarded"] == -5
    assert result["xp_awarded"] == 0
    assert result["current_score"] == 0


def test_scammer_response_generated():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    assert isinstance(result["scammer_response"], str)
    assert len(result["scammer_response"]) > 0


def test_feedback_generated():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "ask_trusted"
    )

    assert isinstance(result["feedback"], str)
    assert len(result["feedback"]) > 0


def test_detected_tactics_returned():

    challenge, scenario = create_challenge()

    result = submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    assert isinstance(result["detected_tactics"], list)
    assert len(result["detected_tactics"]) > 0


# ==========================================
# 5. VALIDATION TESTS
# ==========================================

def test_invalid_action_rejected():

    challenge, scenario = create_challenge()

    with pytest.raises(ValueError):

        submit_challenge_action(
            challenge["session_id"],
            scenario["id"],
            "invalid_action"
        )


def test_invalid_action_type_rejected():

    challenge, scenario = create_challenge()

    with pytest.raises(TypeError):

        submit_challenge_action(
            challenge["session_id"],
            scenario["id"],
            123
        )


def test_unknown_session_rejected():

    with pytest.raises(ValueError):

        submit_challenge_action(
            "unknown_session",
            "en_easy_01",
            "verify_official"
        )


def test_wrong_scenario_rejected():

    challenge, scenario = create_challenge()

    with pytest.raises(ValueError):

        submit_challenge_action(
            challenge["session_id"],
            "unknown_scenario",
            "verify_official"
        )


def test_duplicate_answer_rejected():

    challenge, scenario = create_challenge()

    submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    with pytest.raises(ValueError):

        submit_challenge_action(
            challenge["session_id"],
            scenario["id"],
            "report_block"
        )


# ==========================================
# 6. SCORING AND COMPLETION TESTS
# ==========================================

def test_incomplete_challenge_cannot_finish():

    challenge = start_challenge(
        language="en",
        difficulty="easy",
        scenario_count=2
    )

    with pytest.raises(ValueError):

        finish_challenge(challenge["session_id"])


def test_perfect_safe_challenge_results():

    challenge, scenario = create_challenge()

    submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    result = finish_challenge(challenge["session_id"])

    results = result["results"]

    assert results["accuracy"] == 100.0
    assert results["safe_decisions"] == 1
    assert results["unsafe_decisions"] == 0
    assert results["score"] == 10
    assert results["xp_earned"] == 5


def test_unsafe_challenge_results():

    challenge, scenario = create_challenge()

    submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "comply"
    )

    result = finish_challenge(challenge["session_id"])

    results = result["results"]

    assert results["accuracy"] == 0.0
    assert results["safe_decisions"] == 0
    assert results["unsafe_decisions"] == 1
    assert results["score"] == 0
    assert results["xp_earned"] == 0


def test_scoring_independent_of_answer_order():

    challenge, first = create_challenge(
        difficulty="easy",
        scenario_count=2
    )

    second = challenge["scenarios"][1]

    submit_challenge_action(
        challenge["session_id"],
        first["id"],
        "comply"
    )

    submit_challenge_action(
        challenge["session_id"],
        second["id"],
        "verify_official"
    )

    result = finish_challenge(challenge["session_id"])

    assert result["results"]["score"] == 5


def test_completed_challenge_cannot_finish_again():

    challenge, scenario = create_challenge()

    submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    finish_challenge(challenge["session_id"])

    with pytest.raises(ValueError):

        finish_challenge(challenge["session_id"])


def test_completed_challenge_rejects_new_answers():

    challenge, scenario = create_challenge()

    submit_challenge_action(
        challenge["session_id"],
        scenario["id"],
        "verify_official"
    )

    finish_challenge(challenge["session_id"])

    with pytest.raises(ValueError):

        submit_challenge_action(
            challenge["session_id"],
            scenario["id"],
            "report_block"
        )
