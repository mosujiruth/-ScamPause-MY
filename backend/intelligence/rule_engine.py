
import re


# ==========================================
# 1. TACTIC RULE DEFINITIONS
# ==========================================

TACTIC_RULES = {

    "urgency": {
        "patterns": [
            r"\b(?:urgent|urgently|immediately|right now|act now|last chance)\b",
            r"\bwithin\s+\d+\s+(?:seconds?|minutes?|hours?|days?)\b",
            r"\b(?:today only|before it is too late|expires tonight)\b",
            r"\b(?:segera|sekarang|hari ini sahaja|dalam masa \d+ minit)\b"
        ],
        "explanation": "The message creates time pressure to encourage a rushed decision."
    },

    "fear": {
        "patterns": [
            r"\b(?:legal action|arrest|prosecution|penalty|fine|criminal charges)\b",
            r"\b(?:account|access|card|portal)\b.{0,40}\b(?:blocked|suspended|disabled|locked|terminated)\b",
            r"\b(?:disekat|digantung|ditamatkan|ditangkap|denda|tindakan undang-undang)\b"
        ],
        "explanation": "The message uses possible negative consequences to create fear."
    },

    "authority": {
        "patterns": [
            r"\b(?:this is|we are|i am|calling from|contacting you from|message from)\b.{0,60}\b(?:bank|police|immigration|customs|government|court|lhdn|mcmc)\b",
            r"\b(?:kami dari|saya dari|pegawai daripada|pihak)\b.{0,60}\b(?:bank|polis|imigresen|kastam|kerajaan|mahkamah|lhdn|mcmc)\b",
            r"\b(?:immigration|police|bank|government)\s+(?:officer|enforcement unit|department|representative)\b"
        ],
        "explanation": "The message may impersonate an institution or person of authority."
    },

    "secrecy": {
        "patterns": [
            r"\bkeep\s+(?:this|the offer|this offer|the matter)\s+(?:secret|confidential)\b",
            r"\bkeep\s+this\s+between\s+us\b",
            r"\bdo not tell\s+(?:anyone|your family|the bank|the police)\b",
            r"\bdon't tell\s+(?:anyone|your family|the bank|the police)\b",
            r"\b(?:jangan beritahu|jangan maklumkan)\s+(?:keluarga|sesiapa|pihak bank|polis)\b",
            r"\brahsia daripada keluarga\b"
        ],
        "explanation": "The message encourages secrecy to prevent independent verification."
    },

    "financial_pressure": {
        "patterns": [
            r"\b(?:pay|transfer|send|deposit|wire|bayar|pindahkan|masukkan|buat bayaran)\b.{0,60}\b(?:RM\s?\d[\d,]*(?:\.\d{2})?|\d[\d,]*(?:\.\d{2})?\s*(?:ringgit|myr))",
            r"\b(?:registration|processing|release|delivery|administration)\s+fee\b",
            r"\b(?:yuran pendaftaran|yuran pemprosesan|bayaran pendahuluan)\b"
        ],
        "explanation": "The message pressures the recipient to make a payment or transfer money."
    },

    "credential_request": {
        "patterns": [
            r"\b(?:send|share|provide|give|enter|confirm|verify|submit|reply with|key in|masukkan|berikan|kongsi|hantar|sahkan)\b.{0,50}\b(?:your\s+)?(?:otp|one[- ]time password|tac|pin|password|passcode|login details|bank details|kod\s+otp|kata laluan|butiran log masuk)\b",
            r"\b(?:otp|tac|pin|password|passcode)\b.{0,35}\b(?:now|immediately|segera|sekarang)\b"
        ],
        "explanation": "The message requests sensitive authentication or account information."
    },

    "unrealistic_reward": {
        "patterns": [
            r"\b(?:you have won|you've won|congratulations.{0,50}(?:won|selected|free|prize|reward))\b",
            r"\bselected\s+(?:to receive|for)\b.{0,50}\b(?:prize|reward|gift|cash|motorcycle)\b",
            r"\b(?:free prize|free gift|free luxury motorcycle|guaranteed reward|claim your reward)\b",
            r"\b(?:anda telah memenangi|hadiah percuma|tahniah.{0,40}menang)\b"
        ],
        "explanation": "The message offers an unusually attractive reward that may be deceptive."
    }
}


# ==========================================
# 2. PROTECTIVE CONTEXT CHECK
# ==========================================

PROTECTIVE_CREDENTIAL_PATTERNS = [

    r"\b(?:never|don't|do not|dont)\s+(?:share|send|give|provide|disclose|reveal)\b.{0,40}\b(?:otp|tac|pin|password|passcode|kod)\b",

    r"\b(?:jangan|usah)\s+(?:kongsi|hantar|berikan|dedahkan)\b.{0,40}\b(?:otp|tac|pin|kata laluan|kod)\b",

    r"\b(?:otp|tac|pin|password)\b.{0,30}\b(?:should never be shared|must never be shared)\b"
]


def is_protective_credential_context(sentence):

    for pattern in PROTECTIVE_CREDENTIAL_PATTERNS:

        if re.search(pattern, sentence, re.IGNORECASE):
            return True

    return False


# ==========================================
# 3. EXTRACT SENTENCE AROUND MATCH
# ==========================================

def get_sentence(text, start, end):

    boundaries = [
        text.rfind(mark, 0, start)
        for mark in [".", "!", "?", ";", "\n"]
    ]

    left = max(boundaries) + 1

    endings = [
        text.find(mark, end)
        for mark in [".", "!", "?", ";", "\n"]
        if text.find(mark, end) != -1
    ]

    right = min(endings) if endings else len(text)

    return text[left:right].strip()


# ==========================================
# 4. RULE-BASED DETECTION ENGINE
# ==========================================

def detect_rules(message):

    if not isinstance(message, str):
        raise TypeError("Message must be a string.")

    message = message.strip()

    if not message:
        raise ValueError("Message cannot be empty.")

    detected_tactics = []

    evidence = []

    tactic_matches = {
        tactic: False
        for tactic in TACTIC_RULES
    }

    for tactic, rule in TACTIC_RULES.items():

        for pattern in rule["patterns"]:

            matches = re.finditer(
                pattern,
                message,
                re.IGNORECASE
            )

            for match in matches:

                sentence = get_sentence(
                    message,
                    match.start(),
                    match.end()
                )

                # Avoid treating protective OTP advice
                # as a request for credentials.
                if (
                    tactic == "credential_request"
                    and is_protective_credential_context(sentence)
                ):
                    continue

                tactic_matches[tactic] = True

                if tactic not in detected_tactics:
                    detected_tactics.append(tactic)

                item = {
                    "tactic": tactic,
                    "matched_text": match.group(0),
                    "context": sentence,
                    "explanation": rule["explanation"],
                    "source": "rule_engine"
                }

                # Avoid duplicate evidence.
                if item not in evidence:
                    evidence.append(item)

    return {

        "detected_tactics": detected_tactics,

        "tactic_matches": tactic_matches,

        "evidence": evidence,

        "rule_count": len(evidence)

    }


# ==========================================
# 5. MANUAL TESTING
# ==========================================

if __name__ == "__main__":

    test_messages = [

        "Your bank account will be blocked within 10 minutes. "
        "Send your OTP immediately.",

        "This is the immigration enforcement unit. "
        "Pay RM450 today to avoid legal action.",

        "Keep this offer confidential from your family. "
        "Transfer RM200 to reserve your place.",

        "Congratulations! You have been selected for "
        "a free luxury motorcycle.",

        "Jangan kongsi kod OTP dengan sesiapa. "
        "Hubungi bank melalui nombor rasmi di belakang kad.",

        "Hey, are we meeting for lunch tomorrow?"

    ]

    print("\nSCAMPAUSE MY - RULE ENGINE TEST")
    print("=" * 65)

    for message in test_messages:

        print("\nMESSAGE:")
        print(message)

        result = detect_rules(message)

        print("\nDETECTED TACTICS:")
        print(result["detected_tactics"])

        print("\nEVIDENCE:")

        for item in result["evidence"]:

            print(
                f"[{item['tactic']}] "
                f"{item['matched_text']}"
            )

        if not result["evidence"]:
            print("No rule matches found.")

        print("-" * 65)

    print("\nRULE ENGINE TEST COMPLETED!")
