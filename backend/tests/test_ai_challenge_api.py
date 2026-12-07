
import pytest

from app import app

from game.ai_challenge_engine import CHALLENGE_SESSIONS


# ==========================================
# 1. TEST CONFIGURATION
# ==========================================

START_URL = "/api/game/ai-challenge/start"

ACTION_URL = "/api/game/ai-challenge/action"

FINISH_URL = "/api/game/ai-challenge/finish"


@pytest.fixture
def client():

    CHALLENGE_SESSIONS.clear()

    app.config.update(TESTING=True)

    with app.test_client() as test_client:
        yield test_client

    CHALLENGE_SESSIONS.clear()


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def start_one_scenario(client, language="en"):

    response = client.post(
        START_URL,
        json={
            "language": language,
            "difficulty": "easy",
            "scenario_count": 1
        }
    )

    assert response.status_code == 201

    return response.get_json()


def submit_action(
    client,
    session_id,
    scenario_id,
    action="verify_official"
):

    return client.post(
        ACTION_URL,
        json={
            "session_id": session_id,
            "scenario_id": scenario_id,
            "selected_action": action
        }
    )


# ==========================================
# 3. START CHALLENGE API TESTS
# ==========================================

def test_start_challenge_api_success(client):

    data = start_one_scenario(client)

    assert data["status"] == "success"

    assert "session_id" in data

    assert data["language"] == "en"

    assert data["total_scenarios"] == 1

    assert len(data["scenarios"]) == 1


def test_start_malay_challenge_api(client):

    data = start_one_scenario(
        client,
        language="ms"
    )

    assert data["status"] == "success"

    assert data["language"] == "ms"

    assert len(data["scenarios"]) == 1


def test_start_challenge_returns_four_choices_without_internal_data(client):

    data = start_one_scenario(client)

    scenario = data["scenarios"][0]

    assert len(scenario["choices"]) == 4

    choice_ids = [
        choice["id"]
        for choice in scenario["choices"]
    ]

    assert "verify_official" in choice_ids

    assert "ask_trusted" in choice_ids

    assert "comply" in choice_ids

    assert "report_block" in choice_ids

    # Internal answer information must not be exposed.

    assert "expected_tactics" not in scenario

    assert "evidence" not in scenario


def test_start_invalid_language(client):

    response = client.post(
        START_URL,
        json={
            "language": "fr",
            "difficulty": "easy",
            "scenario_count": 1
        }
    )

    assert response.status_code == 400

    assert response.get_json()["status"] == "error"


def test_start_invalid_difficulty(client):

    response = client.post(
        START_URL,
        json={
            "language": "en",
            "difficulty": "expert",
            "scenario_count": 1
        }
    )

    assert response.status_code == 400


def test_start_invalid_json(client):

    response = client.post(
        START_URL,
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_start_invalid_scenario_count(client):

    response = client.post(
        START_URL,
        json={
            "language": "en",
            "difficulty": "easy",
            "scenario_count": "one"
        }
    )

    assert response.status_code == 400


def test_start_boolean_scenario_count(client):

    response = client.post(
        START_URL,
        json={
            "language": "en",
            "difficulty": "easy",
            "scenario_count": True
        }
    )

    assert response.status_code == 400


# ==========================================
# 4. SUBMIT ACTION API TESTS
# ==========================================

def test_submit_safe_action(client):

    challenge = start_one_scenario(client)

    scenario_id = challenge["scenarios"][0]["id"]

    response = submit_action(
        client,
        challenge["session_id"],
        scenario_id,
        "verify_official"
    )

    data = response.get_json()

    assert response.status_code == 200

    assert data["status"] == "success"

    assert data["decision"] == "safe"

    assert data["points_awarded"] == 10

    assert data["xp_awarded"] == 5

    assert data["remaining_scenarios"] == 0


def test_submit_unsafe_action(client):

    challenge = start_one_scenario(client)

    scenario_id = challenge["scenarios"][0]["id"]

    response = submit_action(
        client,
        challenge["session_id"],
        scenario_id,
        "comply"
    )

    data = response.get_json()

    assert response.status_code == 200

    assert data["decision"] == "unsafe"

    assert data["points_awarded"] == -5

    assert data["xp_awarded"] == 0


def test_submit_invalid_action(client):

    challenge = start_one_scenario(client)

    scenario_id = challenge["scenarios"][0]["id"]

    response = submit_action(
        client,
        challenge["session_id"],
        scenario_id,
        "invalid_action"
    )

    assert response.status_code == 400

    assert response.get_json()["status"] == "error"


def test_submit_invalid_action_type(client):

    challenge = start_one_scenario(client)

    response = client.post(
        ACTION_URL,
        json={
            "session_id": challenge["session_id"],
            "scenario_id": challenge["scenarios"][0]["id"],
            "selected_action": None
        }
    )

    assert response.status_code == 400


def test_submit_unknown_session(client):

    challenge = start_one_scenario(client)

    response = submit_action(
        client,
        "unknown_session",
        challenge["scenarios"][0]["id"]
    )

    assert response.status_code == 400


def test_submit_wrong_scenario(client):

    challenge = start_one_scenario(client)

    response = submit_action(
        client,
        challenge["session_id"],
        "wrong_scenario_id"
    )

    assert response.status_code == 400


def test_duplicate_action_rejected(client):

    challenge = start_one_scenario(client)

    session_id = challenge["session_id"]

    scenario_id = challenge["scenarios"][0]["id"]

    first_response = submit_action(
        client,
        session_id,
        scenario_id,
        "verify_official"
    )

    second_response = submit_action(
        client,
        session_id,
        scenario_id,
        "report_block"
    )

    assert first_response.status_code == 200

    assert second_response.status_code == 400


# ==========================================
# 5. FINISH CHALLENGE API TESTS
# ==========================================

def test_finish_incomplete_challenge(client):

    response = client.post(
        START_URL,
        json={
            "language": "en",
            "difficulty": "easy",
            "scenario_count": 2
        }
    )

    challenge = response.get_json()

    finish_response = client.post(
        FINISH_URL,
        json={
            "session_id": challenge["session_id"]
        }
    )

    assert finish_response.status_code == 400


def test_finish_successful_challenge(client):

    challenge = start_one_scenario(client)

    submit_action(
        client,
        challenge["session_id"],
        challenge["scenarios"][0]["id"],
        "verify_official"
    )

    response = client.post(
        FINISH_URL,
        json={
            "session_id": challenge["session_id"]
        }
    )

    data = response.get_json()

    assert response.status_code == 200

    assert data["status"] == "success"

    assert data["game_status"] == "completed"

    assert data["results"]["score"] == 10

    assert data["results"]["accuracy"] == 100.0

    assert data["results"]["safe_decisions"] == 1

    assert data["results"]["unsafe_decisions"] == 0

    assert data["results"]["xp_earned"] == 5


def test_finish_unknown_session(client):

    response = client.post(
        FINISH_URL,
        json={
            "session_id": "unknown_session"
        }
    )

    assert response.status_code == 400


def test_finish_twice_rejected(client):

    challenge = start_one_scenario(client)

    session_id = challenge["session_id"]

    scenario_id = challenge["scenarios"][0]["id"]

    submit_action(
        client,
        session_id,
        scenario_id,
        "verify_official"
    )

    first_finish = client.post(
        FINISH_URL,
        json={"session_id": session_id}
    )

    second_finish = client.post(
        FINISH_URL,
        json={"session_id": session_id}
    )

    assert first_finish.status_code == 200

    assert second_finish.status_code == 400


def test_action_after_completion_rejected(client):

    challenge = start_one_scenario(client)

    session_id = challenge["session_id"]

    scenario_id = challenge["scenarios"][0]["id"]

    submit_action(
        client,
        session_id,
        scenario_id,
        "verify_official"
    )

    client.post(
        FINISH_URL,
        json={"session_id": session_id}
    )

    response = submit_action(
        client,
        session_id,
        scenario_id,
        "report_block"
    )

    assert response.status_code == 400
