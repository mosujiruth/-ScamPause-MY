
import pytest

from app import app
from game.arena_engine import ARENA_SESSIONS
from game.quiz_data import TACTIC_LABELS


# ==========================================
# 1. TEST CONFIGURATION
# ==========================================

@pytest.fixture(autouse=True)
def reset_sessions():

    ARENA_SESSIONS.clear()

    yield

    ARENA_SESSIONS.clear()


@pytest.fixture
def client():

    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def start_game(client, count=1, language="en"):

    response = client.post(
        "/api/game/arena/start",
        json={
            "language": language,
            "difficulty": "easy",
            "scenario_count": count
        }
    )

    assert response.status_code == 201

    return response.get_json()


def get_expected_tactics(session_id, scenario_id):

    session = ARENA_SESSIONS[session_id]

    scenario = next(
        item for item in session["scenarios"]
        if item["id"] == scenario_id
    )

    return scenario["expected_tactics"]


def submit_correct_answer(client, game, scenario):

    expected = get_expected_tactics(
        game["session_id"],
        scenario["id"]
    )

    return client.post(
        "/api/game/arena/answer",
        json={
            "session_id": game["session_id"],
            "scenario_id": scenario["id"],
            "selected_tactics": expected
        }
    )


# ==========================================
# 3. START API TESTS
# ==========================================

def test_start_arena_api_success(client):

    game = start_game(client, count=2)

    assert game["status"] == "success"
    assert game["total_scenarios"] == 2
    assert len(game["scenarios"]) == 2
    assert game["session_id"]


def test_start_malay_arena_api(client):

    game = start_game(
        client,
        count=2,
        language="ms"
    )

    assert game["language"] == "ms"
    assert len(game["scenarios"]) == 2


def test_start_arena_hides_answer_keys(client):

    game = start_game(client)

    for scenario in game["scenarios"]:

        assert "expected_tactics" not in scenario
        assert "evidence" not in scenario
        assert "explanation" not in scenario


def test_start_arena_invalid_language(client):

    response = client.post(
        "/api/game/arena/start",
        json={
            "language": "fr",
            "scenario_count": 1
        }
    )

    assert response.status_code == 400


def test_start_arena_invalid_difficulty(client):

    response = client.post(
        "/api/game/arena/start",
        json={
            "language": "en",
            "difficulty": "expert",
            "scenario_count": 1
        }
    )

    assert response.status_code == 400


def test_start_arena_invalid_count(client):

    response = client.post(
        "/api/game/arena/start",
        json={
            "language": "en",
            "difficulty": "easy",
            "scenario_count": "five"
        }
    )

    assert response.status_code == 400


def test_start_arena_invalid_json(client):

    response = client.post(
        "/api/game/arena/start",
        data="invalid json",
        content_type="application/json"
    )

    assert response.status_code == 400


# ==========================================
# 4. ANSWER API TESTS
# ==========================================

def test_submit_correct_answer_api(client):

    game = start_game(client)

    scenario = game["scenarios"][0]

    response = submit_correct_answer(
        client,
        game,
        scenario
    )

    result = response.get_json()

    assert response.status_code == 200
    assert result["status"] == "success"
    assert result["is_perfect"] is True
    assert result["points_awarded"] > 0


def test_submit_incorrect_answer_api(client):

    game = start_game(client)

    scenario = game["scenarios"][0]

    expected = get_expected_tactics(
        game["session_id"],
        scenario["id"]
    )

    wrong_tactic = next(
        tactic for tactic in TACTIC_LABELS
        if tactic not in expected
    )

    response = client.post(
        "/api/game/arena/answer",
        json={
            "session_id": game["session_id"],
            "scenario_id": scenario["id"],
            "selected_tactics": [wrong_tactic]
        }
    )

    result = response.get_json()

    assert response.status_code == 200
    assert result["is_perfect"] is False
    assert result["points_awarded"] == 0


def test_submit_answer_unknown_session(client):

    response = client.post(
        "/api/game/arena/answer",
        json={
            "session_id": "unknown_session",
            "scenario_id": "en_easy_01",
            "selected_tactics": ["urgency"]
        }
    )

    assert response.status_code == 400


def test_submit_answer_missing_fields(client):

    response = client.post(
        "/api/game/arena/answer",
        json={}
    )

    assert response.status_code == 400


def test_duplicate_answer_api_rejected(client):

    game = start_game(client)

    scenario = game["scenarios"][0]

    first = submit_correct_answer(
        client,
        game,
        scenario
    )

    assert first.status_code == 200

    second = submit_correct_answer(
        client,
        game,
        scenario
    )

    assert second.status_code == 400


# ==========================================
# 5. FINISH API TESTS
# ==========================================

def test_finish_incomplete_arena_rejected(client):

    game = start_game(client, count=2)

    response = client.post(
        "/api/game/arena/finish",
        json={
            "session_id": game["session_id"]
        }
    )

    assert response.status_code == 400


def test_finish_perfect_arena_api(client):

    game = start_game(client)

    scenario = game["scenarios"][0]

    answer = submit_correct_answer(
        client,
        game,
        scenario
    )

    assert answer.status_code == 200

    response = client.post(
        "/api/game/arena/finish",
        json={
            "session_id": game["session_id"]
        }
    )

    result = response.get_json()

    assert response.status_code == 200
    assert result["game_status"] == "completed"
    assert result["results"]["accuracy"] == 100.0
    assert result["results"]["perfect_scenarios"] == 1


def test_finish_unknown_session(client):

    response = client.post(
        "/api/game/arena/finish",
        json={
            "session_id": "unknown_session"
        }
    )

    assert response.status_code == 400


def test_finish_arena_twice_rejected(client):

    game = start_game(client)

    scenario = game["scenarios"][0]

    submit_correct_answer(
        client,
        game,
        scenario
    )

    first = client.post(
        "/api/game/arena/finish",
        json={
            "session_id": game["session_id"]
        }
    )

    assert first.status_code == 200

    second = client.post(
        "/api/game/arena/finish",
        json={
            "session_id": game["session_id"]
        }
    )

    assert second.status_code == 400


def test_answer_after_completion_rejected(client):

    game = start_game(client)

    scenario = game["scenarios"][0]

    submit_correct_answer(
        client,
        game,
        scenario
    )

    client.post(
        "/api/game/arena/finish",
        json={
            "session_id": game["session_id"]
        }
    )

    response = submit_correct_answer(
        client,
        game,
        scenario
    )

    assert response.status_code == 400
