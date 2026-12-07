
/* ==========================================
   SCAMPAUSE MY - AI SCAM CHALLENGE
   Backend-powered decision-making simulation
========================================== */

(function () {

    "use strict";

    const API = window.ScamPauseGameAPI;
    const $ = id => document.getElementById(id);

    let sessionId = null;
    let language = "en";
    let difficulty = "medium";

    let scenarios = [];
    let history = [];

    let currentIndex = 0;
    let currentScore = 0;

    let busy = false;
    let answered = false;


    // ==========================================
    // 1. TACTIC LABELS
    // ==========================================

    const LABELS = {

        en: {
            urgency: "Urgency / Time Pressure",
            fear: "Fear / Threats",
            authority: "Authority Impersonation",
            authority_impersonation: "Authority Impersonation",
            secrecy: "Secrecy",
            financial_pressure: "Financial Pressure",
            credential_request: "Credential Request",
            unrealistic_reward: "Unrealistic Reward"
        },

        ms: {
            urgency: "Desakan Masa",
            fear: "Ketakutan / Ancaman",
            authority: "Penyamaran Pihak Berkuasa",
            authority_impersonation: "Penyamaran Pihak Berkuasa",
            secrecy: "Kerahsiaan",
            financial_pressure: "Tekanan Kewangan",
            credential_request: "Permintaan Maklumat Kelayakan",
            unrealistic_reward: "Ganjaran Tidak Munasabah"
        }

    };


    // ==========================================
    // 2. HELPER FUNCTIONS
    // ==========================================

    function tr(en, ms) {

        return language === "ms" ? ms : en;

    }


    function tacticLabel(item) {

        const key = typeof item === "string"
            ? item
            : item.tactic;

        return item.label ||
            LABELS[language][key] ||
            String(key).replace(/_/g, " ");

    }


    function getDifficultyLabel(value) {

        const labels = {

            easy: tr("Beginner", "Pemula"),

            medium: tr("Intermediate", "Pertengahan"),

            hard: tr("Advanced", "Lanjutan")

        };

        return labels[value] || value;

    }


    function showScreen(id) {

        [
            "ai-setup",
            "ai-play",
            "ai-results"
        ].forEach(screen => {

            $(screen).hidden = screen !== id;

        });

        $(id).scrollIntoView({

            behavior: "smooth",

            block: "start"

        });

    }


    // ==========================================
    // 3. ERROR HANDLING
    // ==========================================

    function clearError(panel) {

        $(panel)
            .querySelectorAll(".ai-error")
            .forEach(item => item.remove());

    }


    function showError(panel, message) {

        clearError(panel);

        const error = document.createElement("div");

        error.className = "ai-error";

        error.setAttribute("role", "alert");

        error.textContent = message;

        $(panel).prepend(error);

        error.scrollIntoView({

            behavior: "smooth",

            block: "nearest"

        });

    }


    // ==========================================
    // 4. START CHALLENGE
    // ==========================================

    async function startChallenge() {

        if (busy) return;

        clearError("ai-setup");

        if (!API) {

            showError(
                "ai-setup",
                "Game API is missing. Check game-api.js."
            );

            return;

        }

        language = $("ai-language").value === "ms"
            ? "ms"
            : "en";

        difficulty = document.querySelector(
            'input[name="ai-difficulty"]:checked'
        ).value;

        busy = true;

        const button = $("ai-start");

        button.disabled = true;

        button.textContent = tr(
            "Starting challenge...",
            "Memulakan cabaran..."
        );

        try {

            const response = await API.startAIChallenge(

                language,
                difficulty,
                1

            );

            if (
                !response.session_id ||
                !Array.isArray(response.scenarios) ||
                response.scenarios.length === 0
            ) {

                throw new Error(
                    "Invalid challenge session."
                );

            }

            sessionId = response.session_id;

            scenarios = response.scenarios;

            history = [];

            currentIndex = 0;

            currentScore = 0;

            answered = false;

            $("ai-active-difficulty").textContent =
                getDifficultyLabel(difficulty);

            renderScenario();

            showScreen("ai-play");

        } catch (error) {

            showError("ai-setup", error.message);

            console.error(error);

        } finally {

            busy = false;

            button.disabled = false;

            button.textContent = tr(
                "Start challenge",
                "Mulakan cabaran"
            );

        }

    }


    // ==========================================
    // 5. CREATE CHAT MESSAGE
    // ==========================================

    function appendChatMessage(
        sender,
        message,
        type = "sender"
    ) {

        const row = document.createElement("div");

        row.className = "ai-chat-message";

        if (type === "player") {

            row.classList.add("ai-player-message");

        }

        if (type === "response") {

            row.classList.add("simulated-response");

        }

        const avatar = document.createElement("span");

        avatar.className = "bot-avatar";

        avatar.textContent = type === "player"
            ? tr("YOU", "ANDA")
            : "SP";

        const content = document.createElement("div");

        content.className = "ai-chat-content";

        const name = document.createElement("span");

        name.className = "ai-sender";

        name.textContent = sender;

        const bubble = document.createElement("div");

        bubble.className = "ai-chat-bubble";

        bubble.textContent = message;

        content.append(name, bubble);

        row.append(avatar, content);

        $("ai-conversation").appendChild(row);

    }


    // ==========================================
    // 6. RENDER SCENARIO
    // ==========================================

    function renderScenario() {

        const scenario = scenarios[currentIndex];

        if (!scenario) return;

        answered = false;

        clearError("ai-play");

        $("ai-feedback").hidden = true;

        $("ai-feedback").classList.remove(
            "feedback-safe",
            "feedback-unsafe"
        );

        $("ai-next").hidden = true;

        $("ai-next").disabled = false;

        $("ai-round-label").textContent = tr(

            `Scenario ${currentIndex + 1} of ${scenarios.length}`,

            `Senario ${currentIndex + 1} daripada ${scenarios.length}`

        );

        $("ai-live-score").textContent = tr(

            `Score: ${currentScore}`,

            `Mata: ${currentScore}`

        );

        $("ai-progress-fill").style.width =

            ((currentIndex / scenarios.length) * 100) + "%";

        $("ai-conversation").replaceChildren();

        appendChatMessage(

            tr(
                "Simulated suspicious sender",
                "Penghantar mencurigakan simulasi"
            ),

            scenario.message,

            "sender"

        );

        renderActions(scenario.choices);

    }


    // ==========================================
    // 7. RENDER PLAYER ACTIONS
    // ==========================================

    function renderActions(choices) {

        const container = $("ai-options");

        container.replaceChildren();

        choices.forEach((choice, index) => {

            const button = document.createElement("button");

            button.type = "button";

            button.className = "ai-action-option";

            button.dataset.action = choice.id;

            const letter = document.createElement("span");

            letter.className = "ai-action-letter";

            letter.textContent =
                String.fromCharCode(65 + index);

            const text = document.createElement("span");

            text.className = "ai-action-text";

            text.textContent = choice.label;

            button.append(letter, text);

            button.addEventListener("click", () => {

                submitAction(choice);

            });

            container.appendChild(button);

        });

    }


    // ==========================================
    // 8. SUBMIT PLAYER DECISION
    // ==========================================

    async function submitAction(choice) {

        if (busy || answered) return;

        clearError("ai-play");

        busy = true;

        const scenario = scenarios[currentIndex];

        const buttons = document.querySelectorAll(
            "#ai-options button"
        );

        buttons.forEach(button => {

            button.disabled = true;

        });

        try {

            const result = await API.submitAIAction(

                sessionId,

                scenario.id,

                choice.id

            );

            answered = true;

            currentScore = result.current_score;

            history.push({

                scenario: scenario,

                choice: choice,

                result: result

            });


            // Display player's decision

            appendChatMessage(

                tr("You", "Anda"),

                choice.label,

                "player"

            );


            // Display scripted response from backend

            if (result.scammer_response) {

                appendChatMessage(

                    tr(
                        "Simulated sender response",
                        "Respons penghantar simulasi"
                    ),

                    result.scammer_response,

                    "response"

                );

            }


            // Highlight selected action

            buttons.forEach(button => {

                if (button.dataset.action === choice.id) {

                    button.classList.add(

                        result.decision === "safe"

                            ? "is-safe"

                            : "is-unsafe"

                    );

                }

            });


            renderFeedback(result);

            $("ai-live-score").textContent = tr(

                `Score: ${currentScore}`,

                `Mata: ${currentScore}`

            );

            $("ai-progress-fill").style.width =

                (((currentIndex + 1) / scenarios.length) * 100) + "%";

            $("ai-next").hidden = false;

            $("ai-next").textContent =

                currentIndex === scenarios.length - 1

                    ? tr("View results", "Lihat keputusan")

                    : tr("Next scenario", "Senario seterusnya");

        } catch (error) {

            showError("ai-play", error.message);

            if (!answered) {

                buttons.forEach(button => {

                    button.disabled = false;

                });

            }

            console.error(error);

        } finally {

            busy = false;

        }

    }


    // ==========================================
    // 9. RENDER DETECTED TACTICS
    // ==========================================

    function renderTactics(tactics) {

        const container = $("ai-detected-tactics");

        container.replaceChildren();

        if (!tactics || tactics.length === 0) {

            const empty = document.createElement("p");

            empty.className = "arena-empty";

            empty.textContent = tr(
                "No tactics available.",
                "Tiada taktik tersedia."
            );

            container.appendChild(empty);

            return;

        }

        tactics.forEach(item => {

            const tag = document.createElement("span");

            tag.className = "arena-tactic-tag";

            tag.textContent = tacticLabel(item);

            container.appendChild(tag);

        });

    }


    // ==========================================
    // 10. RENDER EVIDENCE
    // ==========================================

    function renderEvidence(evidence) {

        const container = $("ai-evidence");

        container.replaceChildren();

        if (!evidence || evidence.length === 0) {

            const empty = document.createElement("p");

            empty.className = "arena-empty";

            empty.textContent = tr(

                "No additional evidence available.",

                "Tiada bukti tambahan."

            );

            container.appendChild(empty);

            return;

        }

        evidence.forEach(item => {

            const card = document.createElement("div");

            card.className = "arena-evidence-item";

            const heading = document.createElement("strong");

            heading.textContent = tacticLabel(item);

            const text = document.createElement("p");

            text.textContent =
                item.matched_text ||
                item.text ||
                "";

            card.append(heading, text);

            container.appendChild(card);

        });

    }


    // ==========================================
    // 11. DISPLAY DECISION FEEDBACK
    // ==========================================

    function renderFeedback(result) {

        const safe = result.decision === "safe";

        const feedback = $("ai-feedback");

        feedback.hidden = false;

        feedback.classList.toggle(
            "feedback-safe",
            safe
        );

        feedback.classList.toggle(
            "feedback-unsafe",
            !safe
        );

        $("ai-feedback-title").textContent = safe

            ? tr("Safe decision!", "Keputusan selamat!")

            : tr("Unsafe decision", "Keputusan tidak selamat");


        $("ai-feedback-text").textContent =
            result.feedback || "";


        renderTactics(result.detected_tactics);

        renderEvidence(result.evidence);


        $("ai-explanation").textContent =
            result.explanation || "";


        const points = Number(
            result.points_awarded || 0
        );

        $("ai-round-points").textContent =
            points > 0 ? `+${points}` : points;

        $("ai-round-points").classList.toggle(
            "negative",
            points < 0
        );

        $("ai-round-xp").textContent =
            `+${result.xp_awarded || 0} XP`;


        feedback.scrollIntoView({

            behavior: "smooth",

            block: "nearest"

        });

    }


    // ==========================================
    // 12. NEXT SCENARIO
    // ==========================================

    async function nextScenario() {

        if (busy || !answered) return;

        if (currentIndex < scenarios.length - 1) {

            currentIndex++;

            renderScenario();

            showScreen("ai-play");

        } else {

            await finishChallenge();

        }

    }


    // ==========================================
    // 13. FINISH CHALLENGE
    // ==========================================

    async function finishChallenge() {

        if (busy) return;

        clearError("ai-play");

        busy = true;

        const button = $("ai-next");

        button.disabled = true;

        button.textContent = tr(

            "Calculating results...",

            "Mengira keputusan..."

        );

        try {

            const response = await API.finishAIChallenge(
                sessionId
            );

            const results = response.results;

            if (!results) {

                throw new Error(
                    "Invalid results from backend."
                );

            }


            $("ai-final-score").textContent =

                `${results.score}/${results.maximum_score}`;


            $("ai-final-accuracy").textContent =

                `${results.accuracy}%`;


            $("ai-final-xp").textContent =

                results.xp_earned;


            $("ai-safe-decisions").textContent =

                results.safe_decisions;


            $("ai-unsafe-decisions").textContent =

                results.unsafe_decisions;


            $("ai-total-scenarios").textContent =

                results.total_scenarios;


            $("ai-final-message").textContent =

                getFinalMessage(results.accuracy);


            renderReview();

            showScreen("ai-results");

            console.log(
                "AI Scam Challenge completed:",
                results
            );

        } catch (error) {

            showError("ai-play", error.message);

            console.error(error);

        } finally {

            busy = false;

            button.disabled = false;

            button.textContent = tr(

                "View results",

                "Lihat keputusan"

            );

        }

    }


    // ==========================================
    // 14. FINAL PERFORMANCE MESSAGE
    // ==========================================

    function getFinalMessage(accuracy) {

        if (accuracy >= 90) {

            return tr(

                "Excellent! You demonstrated safe decision-making skills.",

                "Cemerlang! Anda menunjukkan kemahiran membuat keputusan yang selamat."

            );

        }

        if (accuracy >= 50) {

            return tr(

                "Good progress. Review the explanations and continue practising safe responses.",

                "Kemajuan yang baik. Semak penerangan dan teruskan berlatih."

            );

        }

        return tr(

            "Keep learning. Always pause and independently verify suspicious requests before taking action.",

            "Teruskan belajar. Sentiasa berhenti seketika dan sahkan permintaan mencurigakan sebelum bertindak."

        );

    }


    // ==========================================
    // 15. FINAL DECISION REVIEW
    // ==========================================

    function renderReview() {

        const container = $("ai-review");

        container.replaceChildren();

        history.forEach((entry, index) => {

            const result = entry.result;

            const safe = result.decision === "safe";

            const article = document.createElement("article");

            article.className = "ai-review-item";


            const heading = document.createElement("h3");

            heading.textContent = tr(

                `Scenario ${index + 1}`,

                `Senario ${index + 1}`

            );


            const message = document.createElement("p");

            message.textContent =
                entry.scenario.message;


            const choice = document.createElement("p");

            choice.textContent = tr(

                "Your decision: ",

                "Keputusan anda: "

            ) + entry.choice.label;


            const outcome = document.createElement("p");

            outcome.className = safe

                ? "review-safe"

                : "review-unsafe";

            outcome.textContent = safe

                ? tr("Safe decision", "Keputusan selamat")

                : tr("Unsafe decision", "Keputusan tidak selamat");


            const tactics = document.createElement("p");

            tactics.textContent = tr(

                "Manipulation tactics: ",

                "Taktik manipulasi: "

            ) + (

                (result.detected_tactics || [])
                    .map(tacticLabel)
                    .join(", ") ||

                tr("None", "Tiada")

            );


            const feedback = document.createElement("p");

            feedback.textContent =
                result.feedback || "";


            const explanation = document.createElement("p");

            explanation.textContent =
                result.explanation || "";


            const reward = document.createElement("p");

            reward.textContent =

                tr("Points: ", "Mata: ") +

                result.points_awarded +

                " | XP: " +

                result.xp_awarded;


            article.append(

                heading,

                message,

                choice,

                outcome,

                tactics,

                feedback,

                explanation,

                reward

            );

            container.appendChild(article);

        });

    }


    // ==========================================
    // 16. RESTART CHALLENGE
    // ==========================================

    function restartChallenge() {

        sessionId = null;

        scenarios = [];

        history = [];

        currentIndex = 0;

        currentScore = 0;

        answered = false;

        busy = false;

        $("ai-conversation").replaceChildren();

        $("ai-options").replaceChildren();

        $("ai-review").replaceChildren();

        $("ai-feedback").hidden = true;

        $("ai-progress-fill").style.width = "0%";

        clearError("ai-setup");

        clearError("ai-play");

        showScreen("ai-setup");

    }


    // ==========================================
    // 17. INITIALISE CHALLENGE
    // ==========================================

    function init() {

        if (!$("ai-setup")) return;


        $("ai-start").addEventListener(

            "click",

            startChallenge

        );


        $("ai-next").addEventListener(

            "click",

            nextScenario

        );


        $("ai-retry").addEventListener(

            "click",

            restartChallenge

        );


        document.querySelectorAll(

            'input[name="ai-difficulty"]'

        ).forEach(input => {

            input.addEventListener("change", () => {

                document.querySelectorAll(

                    ".difficulty-option"

                ).forEach(option => {

                    const radio =
                        option.querySelector("input");

                    option.classList.toggle(

                        "selected",

                        radio.checked

                    );

                });

            });

        });


        console.log(

            "ScamPause MY AI Scam Challenge initialised successfully!"

        );

    }


    if (document.readyState === "loading") {

        document.addEventListener(

            "DOMContentLoaded",

            init

        );

    } else {

        init();

    }

})();
