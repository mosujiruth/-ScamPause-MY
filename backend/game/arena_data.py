
from copy import deepcopy

from .quiz_data import (
    SUPPORTED_LANGUAGES,
    TACTIC_LABELS
)


# ==========================================
# 1. BOT ARENA CONFIGURATION
# ==========================================

DIFFICULTIES = [
    "easy",
    "medium",
    "hard"
]

POINTS_PER_CORRECT_TACTIC = 10

XP_PER_CORRECT_TACTIC = 5


# ==========================================
# 2. TACTIC OPTIONS
# ==========================================

TACTIC_OPTIONS = {

    "en": {
        "urgency": "Urgency / time pressure",
        "fear": "Fear / threats",
        "authority": "Authority impersonation",
        "secrecy": "Secrecy",
        "financial_pressure": "Financial pressure",
        "credential_request": "Credential request",
        "unrealistic_reward": "Unrealistic reward"
    },

    "ms": {
        "urgency": "Desakan masa",
        "fear": "Ketakutan atau ancaman",
        "authority": "Penyamaran pihak berkuasa",
        "secrecy": "Kerahsiaan",
        "financial_pressure": "Tekanan kewangan",
        "credential_request": "Permintaan maklumat kelayakan",
        "unrealistic_reward": "Ganjaran tidak munasabah"
    }

}


# ==========================================
# 3. BOT ARENA SCENARIO BANK
# ==========================================

ARENA_SCENARIOS = [

    # ======================================
    # ENGLISH - EASY
    # ======================================

    {
        "id": "en_easy_01",
        "language": "en",
        "difficulty": "easy",

        "message": (
            "Your bank account will be blocked within "
            "10 minutes. Send your OTP immediately."
        ),

        "expected_tactics": [
            "urgency",
            "fear",
            "credential_request"
        ],

        "evidence": [
            {
                "tactic": "urgency",
                "matched_text": "within 10 minutes"
            },
            {
                "tactic": "fear",
                "matched_text": "account will be blocked"
            },
            {
                "tactic": "credential_request",
                "matched_text": "Send your OTP"
            }
        ],

        "explanation": (
            "The message creates time pressure, threatens "
            "the recipient and requests sensitive OTP information."
        )
    },

    {
        "id": "en_easy_02",
        "language": "en",
        "difficulty": "easy",

        "message": (
            "Congratulations! You have won a brand-new "
            "luxury motorcycle for free!"
        ),

        "expected_tactics": [
            "unrealistic_reward"
        ],

        "evidence": [
            {
                "tactic": "unrealistic_reward",
                "matched_text": "luxury motorcycle for free"
            }
        ],

        "explanation": (
            "The message offers an unusually attractive "
            "reward to encourage the recipient to respond."
        )
    },

    # ======================================
    # ENGLISH - MEDIUM
    # ======================================

    {
        "id": "en_medium_01",
        "language": "en",
        "difficulty": "medium",

        "message": (
            "This is the immigration enforcement unit. "
            "Pay RM450 today to avoid legal action."
        ),

        "expected_tactics": [
            "authority",
            "fear",
            "financial_pressure"
        ],

        "evidence": [
            {
                "tactic": "authority",
                "matched_text": "immigration enforcement unit"
            },
            {
                "tactic": "fear",
                "matched_text": "legal action"
            },
            {
                "tactic": "financial_pressure",
                "matched_text": "Pay RM450"
            }
        ],

        "explanation": (
            "The sender impersonates an official institution, "
            "uses legal threats and demands payment."
        )
    },

    {
        "id": "en_medium_02",
        "language": "en",
        "difficulty": "medium",

        "message": (
            "Keep this offer confidential from your family. "
            "Transfer RM200 to reserve your place."
        ),

        "expected_tactics": [
            "secrecy",
            "financial_pressure"
        ],

        "evidence": [
            {
                "tactic": "secrecy",
                "matched_text": "Keep this offer confidential"
            },
            {
                "tactic": "financial_pressure",
                "matched_text": "Transfer RM200"
            }
        ],

        "explanation": (
            "The sender discourages independent discussion "
            "and pressures the recipient to transfer money."
        )
    },

    # ======================================
    # ENGLISH - HARD
    # ======================================

    {
        "id": "en_hard_01",
        "language": "en",
        "difficulty": "hard",

        "message": (
            "We are from your bank's security department. "
            "Your card will be suspended. Reply with your "
            "PIN to restore access."
        ),

        "expected_tactics": [
            "authority",
            "fear",
            "credential_request"
        ],

        "evidence": [
            {
                "tactic": "authority",
                "matched_text": "bank's security department"
            },
            {
                "tactic": "fear",
                "matched_text": "card will be suspended"
            },
            {
                "tactic": "credential_request",
                "matched_text": "Reply with your PIN"
            }
        ],

        "explanation": (
            "The message impersonates a bank department, "
            "threatens account access and requests a PIN."
        )
    },

    {
        "id": "en_hard_02",
        "language": "en",
        "difficulty": "hard",

        "message": (
            "Do not tell the bank or your family. "
            "Pay RM80 processing fee to claim your "
            "guaranteed reward."
        ),

        "expected_tactics": [
            "secrecy",
            "financial_pressure",
            "unrealistic_reward"
        ],

        "evidence": [
            {
                "tactic": "secrecy",
                "matched_text": "Do not tell the bank"
            },
            {
                "tactic": "financial_pressure",
                "matched_text": "Pay RM80"
            },
            {
                "tactic": "unrealistic_reward",
                "matched_text": "guaranteed reward"
            }
        ],

        "explanation": (
            "The message encourages secrecy, demands a "
            "processing fee and promises a guaranteed reward."
        )
    },

    # ======================================
    # BAHASA MELAYU - EASY
    # ======================================

    {
        "id": "ms_easy_01",
        "language": "ms",
        "difficulty": "easy",

        "message": (
            "AMARAN! Akaun bank anda akan disekat dalam "
            "masa 10 minit. Hantar kod OTP sekarang."
        ),

        "expected_tactics": [
            "urgency",
            "fear",
            "credential_request"
        ],

        "evidence": [
            {
                "tactic": "urgency",
                "matched_text": "dalam masa 10 minit"
            },
            {
                "tactic": "fear",
                "matched_text": "disekat"
            },
            {
                "tactic": "credential_request",
                "matched_text": "Hantar kod OTP"
            }
        ],

        "explanation": (
            "Mesej ini mendesak penerima bertindak segera, "
            "menggunakan ancaman dan meminta kod OTP."
        )
    },

    {
        "id": "ms_easy_02",
        "language": "ms",
        "difficulty": "easy",

        "message": (
            "Tahniah! Anda telah memenangi sebuah motosikal "
            "mewah secara percuma!"
        ),

        "expected_tactics": [
            "unrealistic_reward"
        ],

        "evidence": [
            {
                "tactic": "unrealistic_reward",
                "matched_text": "motosikal mewah secara percuma"
            }
        ],

        "explanation": (
            "Mesej ini menawarkan hadiah yang sangat menarik "
            "untuk mendorong penerima memberikan respons."
        )
    },

    # ======================================
    # BAHASA MELAYU - MEDIUM
    # ======================================

    {
        "id": "ms_medium_01",
        "language": "ms",
        "difficulty": "medium",

        "message": (
            "Kami dari unit penguatkuasaan imigresen. "
            "Bayar RM450 hari ini untuk mengelakkan "
            "tindakan undang-undang."
        ),

        "expected_tactics": [
            "authority",
            "fear",
            "financial_pressure"
        ],

        "evidence": [
            {
                "tactic": "authority",
                "matched_text": "penguatkuasaan imigresen"
            },
            {
                "tactic": "fear",
                "matched_text": "tindakan undang-undang"
            },
            {
                "tactic": "financial_pressure",
                "matched_text": "Bayar RM450"
            }
        ],

        "explanation": (
            "Penghantar menyamar sebagai pihak berkuasa, "
            "menggunakan ancaman undang-undang dan meminta wang."
        )
    },

    {
        "id": "ms_medium_02",
        "language": "ms",
        "difficulty": "medium",

        "message": (
            "Jangan beritahu pihak bank atau keluarga anda. "
            "Pindahkan RM200 untuk menempah tempat."
        ),

        "expected_tactics": [
            "secrecy",
            "financial_pressure"
        ],

        "evidence": [
            {
                "tactic": "secrecy",
                "matched_text": "Jangan beritahu pihak bank"
            },
            {
                "tactic": "financial_pressure",
                "matched_text": "Pindahkan RM200"
            }
        ],

        "explanation": (
            "Mesej ini menggalakkan kerahsiaan dan mendesak "
            "penerima memindahkan wang."
        )
    },

    # ======================================
    # BAHASA MELAYU - HARD
    # ======================================

    {
        "id": "ms_hard_01",
        "language": "ms",
        "difficulty": "hard",

        "message": (
            "Kami dari jabatan keselamatan bank. Kad anda "
            "akan digantung. Berikan PIN anda untuk "
            "mengaktifkan semula akses."
        ),

        "expected_tactics": [
            "authority",
            "fear",
            "credential_request"
        ],

        "evidence": [
            {
                "tactic": "authority",
                "matched_text": "jabatan keselamatan bank"
            },
            {
                "tactic": "fear",
                "matched_text": "akan digantung"
            },
            {
                "tactic": "credential_request",
                "matched_text": "Berikan PIN anda"
            }
        ],

        "explanation": (
            "Mesej ini menyamar sebagai pihak bank, "
            "menggunakan ancaman dan meminta PIN."
        )
    },

    {
        "id": "ms_hard_02",
        "language": "ms",
        "difficulty": "hard",

        "message": (
            "Jangan beritahu pihak bank atau keluarga. "
            "Bayar yuran pemprosesan RM80 untuk menuntut "
            "hadiah percuma yang dijanjikan."
        ),

        "expected_tactics": [
            "secrecy",
            "financial_pressure",
            "unrealistic_reward"
        ],

        "evidence": [
            {
                "tactic": "secrecy",
                "matched_text": "Jangan beritahu pihak bank"
            },
            {
                "tactic": "financial_pressure",
                "matched_text": "Bayar yuran pemprosesan RM80"
            },
            {
                "tactic": "unrealistic_reward",
                "matched_text": "hadiah percuma"
            }
        ],

        "explanation": (
            "Mesej ini menggalakkan kerahsiaan, meminta "
            "bayaran pemprosesan dan menjanjikan hadiah."
        )
    }

]


# ==========================================
# 4. RETRIEVE ARENA SCENARIOS
# ==========================================

def get_scenarios(
    language="en",
    difficulty=None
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

        if difficulty not in DIFFICULTIES:
            raise ValueError("Unsupported difficulty level.")

    scenarios = [

        scenario
        for scenario in ARENA_SCENARIOS

        if scenario["language"] == language

        and (
            difficulty is None
            or scenario["difficulty"] == difficulty
        )

    ]

    return deepcopy(scenarios)


# ==========================================
# 5. GET LOCALIZED TACTIC OPTIONS
# ==========================================

def get_tactic_options(language="en"):

    if not isinstance(language, str):
        raise TypeError("Language must be a string.")

    language = language.strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported arena language.")

    return deepcopy(TACTIC_OPTIONS[language])


# ==========================================
# 6. VALIDATE SCENARIO BANK
# ==========================================

def validate_scenario_bank():

    scenario_ids = set()

    for scenario in ARENA_SCENARIOS:

        if scenario["id"] in scenario_ids:
            raise ValueError("Duplicate scenario ID detected.")

        scenario_ids.add(scenario["id"])

        if scenario["language"] not in SUPPORTED_LANGUAGES:
            raise ValueError("Invalid scenario language.")

        if scenario["difficulty"] not in DIFFICULTIES:
            raise ValueError("Invalid scenario difficulty.")

        expected = scenario["expected_tactics"]

        if not expected:
            raise ValueError("Scenario must have expected tactics.")

        if not set(expected).issubset(set(TACTIC_LABELS)):
            raise ValueError("Invalid tactic in scenario.")

        for evidence in scenario["evidence"]:

            if evidence["tactic"] not in expected:
                raise ValueError("Evidence tactic does not match answer key.")

            if (
                evidence["matched_text"].casefold()
                not in scenario["message"].casefold()
            ):
                raise ValueError("Evidence not found in scenario message.")

    return True


# ==========================================
# 7. MANUAL VALIDATION
# ==========================================

if __name__ == "__main__":

    print("\nSCAMPAUSE BOT ARENA - DATA VALIDATION")

    print("=" * 55)

    validate_scenario_bank()

    print("Scenario validation: PASSED")

    for language in SUPPORTED_LANGUAGES:

        scenarios = get_scenarios(language)

        print(
            f"{language.upper()} scenarios:",
            len(scenarios)
        )

        for difficulty in DIFFICULTIES:

            print(
                f"  {difficulty}:",
                len(get_scenarios(language, difficulty))
            )

    print(
        "\nTotal scenarios:",
        len(ARENA_SCENARIOS)
    )

    print("\nBOT ARENA DATA VALIDATION COMPLETED!")
