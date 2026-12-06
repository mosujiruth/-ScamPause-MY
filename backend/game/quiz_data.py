
from copy import deepcopy


# ==========================================
# 1. GAME CONFIGURATION
# ==========================================

SUPPORTED_LANGUAGES = ["en", "ms"]

TACTIC_LABELS = [
    "urgency",
    "fear",
    "authority",
    "secrecy",
    "financial_pressure",
    "credential_request",
    "unrealistic_reward"
]

POINTS_PER_QUESTION = 10


# ==========================================
# 2. QUIZ QUESTION BANK
# ==========================================

QUIZ_QUESTIONS = [

    # ======================================
    # ENGLISH QUESTIONS
    # ======================================

    {
        "id": "en_urgency_01",
        "language": "en",
        "tactic": "urgency",
        "question": "Which manipulation tactic is being used?",
        "scenario": "Your bank account will be blocked in 10 minutes. Act immediately!",
        "options": [
            "Authority impersonation",
            "Urgency / time pressure",
            "Secrecy",
            "Unrealistic reward"
        ],
        "correct_answer": 1,
        "explanation": "The message creates a short deadline to pressure the recipient into making a rushed decision.",
        "points": 10
    },

    {
        "id": "en_fear_01",
        "language": "en",
        "tactic": "fear",
        "question": "Which manipulation tactic is being used?",
        "scenario": "Pay immediately or you will face legal action and possible arrest.",
        "options": [
            "Financial pressure",
            "Secrecy",
            "Fear / threats",
            "Unrealistic reward"
        ],
        "correct_answer": 2,
        "explanation": "The message uses threats and frightening consequences to influence the recipient.",
        "points": 10
    },

    {
        "id": "en_authority_01",
        "language": "en",
        "tactic": "authority",
        "question": "Which manipulation tactic is being used?",
        "scenario": "This is the police enforcement department. We require your immediate cooperation.",
        "options": [
            "Authority impersonation",
            "Urgency",
            "Secrecy",
            "Financial pressure"
        ],
        "correct_answer": 0,
        "explanation": "The sender claims to represent an official authority to gain trust and influence the recipient.",
        "points": 10
    },

    {
        "id": "en_secrecy_01",
        "language": "en",
        "tactic": "secrecy",
        "question": "Which manipulation tactic is being used?",
        "scenario": "Keep this transaction confidential. Do not tell your family or bank.",
        "options": [
            "Urgency",
            "Unrealistic reward",
            "Fear",
            "Secrecy"
        ],
        "correct_answer": 3,
        "explanation": "The sender discourages the recipient from discussing the situation with others or seeking independent verification.",
        "points": 10
    },

    {
        "id": "en_financial_01",
        "language": "en",
        "tactic": "financial_pressure",
        "question": "Which manipulation tactic is being used?",
        "scenario": "Transfer RM500 immediately to secure your registration.",
        "options": [
            "Authority impersonation",
            "Financial pressure",
            "Secrecy",
            "Credential request"
        ],
        "correct_answer": 1,
        "explanation": "The message pressures the recipient to transfer money to secure an opportunity.",
        "points": 10
    },

    {
        "id": "en_credential_01",
        "language": "en",
        "tactic": "credential_request",
        "question": "Which manipulation tactic is being used?",
        "scenario": "Please send your banking password and OTP to verify your account.",
        "options": [
            "Urgency",
            "Fear",
            "Credential request",
            "Unrealistic reward"
        ],
        "correct_answer": 2,
        "explanation": "The message requests sensitive authentication information such as passwords and OTPs.",
        "points": 10
    },

    {
        "id": "en_reward_01",
        "language": "en",
        "tactic": "unrealistic_reward",
        "question": "Which manipulation tactic is being used?",
        "scenario": "Congratulations! You have won a brand-new luxury motorcycle for free!",
        "options": [
            "Unrealistic reward",
            "Secrecy",
            "Authority",
            "Financial pressure"
        ],
        "correct_answer": 0,
        "explanation": "The message uses an unusually attractive reward to encourage the recipient to engage.",
        "points": 10
    },


    # ======================================
    # BAHASA MELAYU QUESTIONS
    # ======================================

    {
        "id": "ms_urgency_01",
        "language": "ms",
        "tactic": "urgency",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Akaun bank anda akan disekat dalam masa 10 minit. Bertindak sekarang!",
        "options": [
            "Penyamaran pihak berkuasa",
            "Desakan masa",
            "Kerahsiaan",
            "Ganjaran tidak munasabah"
        ],
        "correct_answer": 1,
        "explanation": "Mesej ini mewujudkan had masa yang singkat untuk mendesak penerima membuat keputusan dengan tergesa-gesa.",
        "points": 10
    },

    {
        "id": "ms_fear_01",
        "language": "ms",
        "tactic": "fear",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Bayar sekarang atau anda akan dikenakan tindakan undang-undang dan mungkin ditangkap.",
        "options": [
            "Tekanan kewangan",
            "Kerahsiaan",
            "Ketakutan atau ancaman",
            "Ganjaran tidak munasabah"
        ],
        "correct_answer": 2,
        "explanation": "Mesej ini menggunakan ancaman dan akibat yang menakutkan untuk mempengaruhi penerima.",
        "points": 10
    },

    {
        "id": "ms_authority_01",
        "language": "ms",
        "tactic": "authority",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Ini ialah jabatan penguatkuasaan polis. Kami memerlukan kerjasama anda dengan segera.",
        "options": [
            "Penyamaran pihak berkuasa",
            "Desakan masa",
            "Kerahsiaan",
            "Tekanan kewangan"
        ],
        "correct_answer": 0,
        "explanation": "Penghantar mendakwa mewakili pihak berkuasa rasmi untuk mendapatkan kepercayaan dan mempengaruhi penerima.",
        "points": 10
    },

    {
        "id": "ms_secrecy_01",
        "language": "ms",
        "tactic": "secrecy",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Pastikan transaksi ini dirahsiakan. Jangan beritahu keluarga atau pihak bank.",
        "options": [
            "Desakan masa",
            "Ganjaran tidak munasabah",
            "Ketakutan",
            "Kerahsiaan"
        ],
        "correct_answer": 3,
        "explanation": "Penghantar menghalang penerima daripada berbincang dengan orang lain atau mendapatkan pengesahan bebas.",
        "points": 10
    },

    {
        "id": "ms_financial_01",
        "language": "ms",
        "tactic": "financial_pressure",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Pindahkan RM500 sekarang untuk mengesahkan pendaftaran anda.",
        "options": [
            "Penyamaran pihak berkuasa",
            "Tekanan kewangan",
            "Kerahsiaan",
            "Permintaan maklumat kelayakan"
        ],
        "correct_answer": 1,
        "explanation": "Mesej ini mendesak penerima memindahkan wang untuk mendapatkan sesuatu peluang.",
        "points": 10
    },

    {
        "id": "ms_credential_01",
        "language": "ms",
        "tactic": "credential_request",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Sila hantarkan kata laluan perbankan dan kod OTP anda untuk mengesahkan akaun.",
        "options": [
            "Desakan masa",
            "Ketakutan",
            "Permintaan maklumat kelayakan",
            "Ganjaran tidak munasabah"
        ],
        "correct_answer": 2,
        "explanation": "Mesej ini meminta maklumat pengesahan sensitif seperti kata laluan dan kod OTP.",
        "points": 10
    },

    {
        "id": "ms_reward_01",
        "language": "ms",
        "tactic": "unrealistic_reward",
        "question": "Apakah taktik manipulasi yang digunakan?",
        "scenario": "Tahniah! Anda telah memenangi sebuah motosikal mewah baharu secara percuma!",
        "options": [
            "Ganjaran tidak munasabah",
            "Kerahsiaan",
            "Penyamaran pihak berkuasa",
            "Tekanan kewangan"
        ],
        "correct_answer": 0,
        "explanation": "Mesej ini menggunakan tawaran hadiah yang sangat menarik untuk mendorong penerima memberikan respons.",
        "points": 10
    }

]


# ==========================================
# 3. RETRIEVE QUESTIONS
# ==========================================

def get_questions(language="en", tactic=None):

    if not isinstance(language, str):
        raise TypeError("Language must be a string.")

    language = language.strip().lower()

    if language not in SUPPORTED_LANGUAGES:
        raise ValueError("Unsupported quiz language.")

    if tactic is not None:

        if not isinstance(tactic, str):
            raise TypeError("Tactic must be a string.")

        if tactic not in TACTIC_LABELS:
            raise ValueError("Unsupported social engineering tactic.")

    questions = [
        question
        for question in QUIZ_QUESTIONS
        if question["language"] == language
        and (tactic is None or question["tactic"] == tactic)
    ]

    return deepcopy(questions)


# ==========================================
# 4. GET QUESTION BY ID
# ==========================================

def get_question_by_id(question_id):

    if not isinstance(question_id, str):
        raise TypeError("Question ID must be a string.")

    for question in QUIZ_QUESTIONS:

        if question["id"] == question_id:
            return deepcopy(question)

    return None


# ==========================================
# 5. BASIC VALIDATION
# ==========================================

if __name__ == "__main__":

    print("\nSCAMPAUSE CHALLENGE - QUIZ QUESTION BANK")

    print("=" * 50)

    english_questions = get_questions("en")

    malay_questions = get_questions("ms")

    print("English questions:", len(english_questions))

    print("Malay questions:", len(malay_questions))

    print("Total questions:", len(QUIZ_QUESTIONS))

    print("\nAvailable tactics:")

    for tactic in TACTIC_LABELS:

        print("-", tactic)

    print("\nQUESTION BANK VALIDATION COMPLETED!")
