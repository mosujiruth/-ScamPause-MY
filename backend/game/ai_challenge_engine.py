
import random
import uuid

from .arena_data import get_scenarios, get_tactic_options
from .quiz_data import SUPPORTED_LANGUAGES


# ==========================================
# 1. CHALLENGE CONFIGURATION
# ==========================================

DEFAULT_SCENARIO_COUNT = 3

CHALLENGE_SESSIONS = {}


# ==========================================
# 2. PLAYER ACTIONS
# ==========================================

PLAYER_ACTIONS = {

    "en": [
        {
            "id": "verify_official",
            "label": "Contact the organisation through its official channel."
        },
        {
            "id": "ask_trusted",
            "label": "Pause and ask someone I trust."
        },
        {
            "id": "comply",
            "label": "Follow the sender's instructions immediately."
        },
        {
            "id": "report_block",
            "label": "Block and report the suspicious sender."
        }
    ],

    "ms": [
        {
            "id": "verify_official",
            "label": "Hubungi organisasi melalui saluran rasmi."
        },
        {
            "id": "ask_trusted",
            "label": "Berhenti seketika dan minta pendapat orang dipercayai."
        },
        {
            "id": "comply",
            "label": "Ikut arahan penghantar dengan segera."
        },
        {
            "id": "report_block",
            "label": "Sekat dan laporkan penghantar yang mencurigakan."
        }
    ]

}


# ==========================================
# 3. SCORING SYSTEM
# ==========================================

ACTION_POINTS = {

    "verify_official": 10,

    "ask_trusted": 8,

    "comply": -5,

    "report_block": 10

}


ACTION_XP = {

    "verify_official": 5,

    "ask_trusted": 4,

    "comply": 0,

    "report_block": 5

}


# ==========================================
# 4. SIMULATED SCAMMER RESPONSES
# ==========================================

BOT_RESPONSES = {

    "en": {

        "verify_official":
            "You don't need to contact the organisation. "
            "There is very little time left. Act now!",

        "ask_trusted":
            "Please keep this matter confidential. "
            "There is no need to involve anyone else.",

        "comply":
            "Thank you for cooperating. "
            "Please continue following the instructions.",

        "report_block":
            "The suspicious interaction has been stopped. "
            "You have protected yourself by reporting it."

    },

    "ms": {

        "verify_official":
            "Anda tidak perlu menghubungi organisasi tersebut. "
            "Masa semakin suntuk. Bertindak sekarang!",

        "ask_trusted":
            "Sila rahsiakan perkara ini. "
            "Tidak perlu melibatkan orang lain.",

        "comply":
            "Terima kasih kerana memberikan kerjasama. "
            "Sila teruskan mengikut arahan.",

        "report_block":
            "Interaksi mencurigakan telah dihentikan. "
            "Anda telah melindungi diri dengan membuat laporan."

    }

}


# ==========================================
# 5. PLAYER FEEDBACK
# ==========================================

ACTION_FEEDBACK = {

    "en": {

        "verify_official":
            "Excellent! Always independently verify messages "
            "using official contact channels.",

        "ask_trusted":
            "Good decision! A second opinion can help "
            "prevent manipulation.",

        "comply":
            "Dangerous decision! Never follow suspicious "
            "instructions or share sensitive information.",

        "report_block":
            "Excellent! Blocking and reporting suspicious "
            "senders helps protect you."

    },

    "ms": {

        "verify_official":
            "Bagus! Sentiasa sahkan mesej melalui saluran rasmi.",

        "ask_trusted":
            "Keputusan yang baik! Pendapat kedua dapat "
            "membantu mengelakkan manipulasi.",

        "comply":
            "Keputusan berbahaya! Jangan ikut arahan "
            "mencurigakan atau berkongsi maklumat sensitif.",

        "report_block":
            "Bagus! Menyekat dan melaporkan penghantar "
            "mencurigakan membantu melindungi anda."

    }

}


# ==========================================
# 6. START AI CHALLENGE
# ==========================================

def start_challenge(
    language="en",
    difficulty=None,
    scenario_count=None
):

    if not isinstance(language, str):
        raise TypeError("Language must be a string.")

    language = language.strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported challenge language.")

    if scenario_count is not None:

        if (
            isinstance(scenario_count, bool)
            or not isinstance(scenario_count, int)
        ):

            raise TypeError(
                "Scenario count must be an integer."
            )

        if scenario_count < 1:
            raise ValueError(
                "Scenario count must be at least 1."
            )

    # Retrieve available scenarios

    available = get_scenarios(
        language=language,
        difficulty=difficulty
    )

    if not available:
        raise ValueError(
            "No challenge scenarios available."
        )

    if scenario_count is None:

        scenario_count = min(
            DEFAULT_SCENARIO_COUNT,
            len(available)
        )

    if scenario_count > len(available):

        raise ValueError(
            "Scenario count exceeds available scenarios."
        )

    # Random scenario selection

    selected = random.sample(
        available,
        scenario_count
    )

    # Generate session ID

    session_id = uuid.uuid4().hex

    # Store private session

    CHALLENGE_SESSIONS[session_id] = {

        "session_id": session_id,

        "language": language,

        "difficulty": difficulty,

        "scenarios": selected,

        "answers": {},

        "score": 0,

        "xp": 0,

        "status": "active"

    }

    # Public response

    return {

        "session_id": session_id,

        "language": language,

        "difficulty": difficulty or "mixed",

        "total_scenarios": scenario_count,

        "scenarios": [

            {
                "id": scenario["id"],

                "difficulty": scenario["difficulty"],

                "message": scenario["message"],

                "choices": PLAYER_ACTIONS[language]

            }

            for scenario in selected

        ]

    }


# ==========================================
# 7. SUBMIT PLAYER DECISION
# ==========================================

def submit_challenge_action(
    session_id,
    scenario_id,
    selected_action
):

    # Validate session ID

    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("Invalid session ID.")

    # Validate scenario ID

    if not isinstance(scenario_id, str) or not scenario_id.strip():
        raise ValueError("Invalid scenario ID.")

    # Validate action

    if not isinstance(selected_action, str):
        raise TypeError("Selected action must be a string.")

    # Find session

    session = CHALLENGE_SESSIONS.get(session_id)

    if session is None:
        raise ValueError("Challenge session not found.")

    if session["status"] != "active":
        raise ValueError("Challenge session is no longer active.")

    # Find scenario

    scenario = next(

        (
            item for item in session["scenarios"]
            if item["id"] == scenario_id
        ),

        None

    )

    if scenario is None:
        raise ValueError(
            "Scenario does not belong to this session."
        )

    # Prevent duplicate answers

    if scenario_id in session["answers"]:
        raise ValueError(
            "Scenario already answered."
        )

    # Validate action

    if selected_action not in ACTION_POINTS:
        raise ValueError("Invalid player action.")

    # Retrieve language

    language = session["language"]

    # Calculate points and XP

    points = ACTION_POINTS[selected_action]

    xp = ACTION_XP[selected_action]

    safe_decision = selected_action != "comply"

    # IMPORTANT:
    # Keep the raw score to preserve penalties.
    # Clamp only the displayed/final score.

    session["score"] += points

    session["xp"] += xp

    # Record player answer

    session["answers"][scenario_id] = {

        "selected_action": selected_action,

        "safe_decision": safe_decision,

        "points_awarded": points,

        "xp_awarded": xp

    }

    # Retrieve tactic labels

    labels = get_tactic_options(language)

    detected_tactics = [

        {
            "tactic": tactic,

            "label": labels[tactic]

        }

        for tactic in scenario["expected_tactics"]

    ]

    # Return feedback

    return {

        "status": "success",

        "scenario_id": scenario_id,

        "selected_action": selected_action,

        "decision": (
            "safe" if safe_decision else "unsafe"
        ),

        "feedback": ACTION_FEEDBACK[language][selected_action],

        "scammer_response": BOT_RESPONSES[language][selected_action],

        "detected_tactics": detected_tactics,

        "evidence": scenario["evidence"],

        "explanation": scenario["explanation"],

        "points_awarded": points,

        "xp_awarded": xp,

        "current_score": max(0, session["score"]),

        "total_xp": session["xp"],

        "remaining_scenarios": (
            len(session["scenarios"])
            - len(session["answers"])
        )

    }


# ==========================================
# 8. FINISH CHALLENGE
# ==========================================

def finish_challenge(session_id):

    if not isinstance(session_id, str) or not session_id.strip():
        raise ValueError("Invalid session ID.")

    # Find session

    session = CHALLENGE_SESSIONS.get(session_id)

    if session is None:
        raise ValueError("Challenge session not found.")

    if session["status"] != "active":
        raise ValueError("Challenge already completed.")

    # Validate completion

    total = len(session["scenarios"])

    answered = len(session["answers"])

    if answered != total:
        raise ValueError(
            "Complete all scenarios before finishing."
        )

    # Calculate safe and unsafe decisions

    safe = sum(

        1 for answer in session["answers"].values()

        if answer["safe_decision"]

    )

    unsafe = total - safe

    # Calculate decision accuracy

    accuracy = round(
        (safe / total) * 100,
        2
    ) if total > 0 else 0

    # Calculate final score

    final_score = max(
        0,
        session["score"]
    )

    # Prepare results

    results = {

        "score": final_score,

        "maximum_score": total * 10,

        "accuracy": accuracy,

        "total_scenarios": total,

        "safe_decisions": safe,

        "unsafe_decisions": unsafe,

        "xp_earned": session["xp"]

    }

    # Mark session completed

    session["status"] = "completed"

    # Return final summary

    return {

        "status": "success",

        "game_status": "completed",

        "session_id": session_id,

        "results": results

    }


# ==========================================
# 9. MANUAL TEST
# ==========================================

if __name__ == "__main__":

    print("\nSCAMPAUSE - AI SCAM CHALLENGE")

    print("=" * 55)

    challenge = start_challenge(
        language="en",
        difficulty="easy",
        scenario_count=1
    )

    scenario = challenge["scenarios"][0]

    print("\nCHALLENGE STARTED!")

    print("Session:", challenge["session_id"])

    print("\nSCAMMER MESSAGE:")

    print(scenario["message"])

    print("\nPLAYER OPTIONS:")

    for choice in scenario["choices"]:

        print(
            choice["id"],
            "-",
            choice["label"]
        )

    # Demonstration: verify through official channels

    result = submit_challenge_action(

        challenge["session_id"],

        scenario["id"],

        "verify_official"

    )

    print("\nPLAYER DECISION:")

    print(result["decision"])

    print("\nSCAMMER RESPONSE:")

    print(result["scammer_response"])

    print("\nPLAYER FEEDBACK:")

    print(result["feedback"])

    print("\nPOINTS:", result["points_awarded"])

    print("XP:", result["xp_awarded"])

    # Finish challenge

    final = finish_challenge(
        challenge["session_id"]
    )

    print("\nFINAL RESULTS:")

    print(final["results"])

    print("\nAI CHALLENGE TEST COMPLETED!")
