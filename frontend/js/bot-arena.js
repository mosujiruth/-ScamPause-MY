
/* ==========================================
   SCAMPAUSE MY - BOT ARENA
   Backend-powered social engineering game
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

    let selectedTactics = new Set();

    let answered = false;
    let busy = false;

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
    // 1. HELPERS
    // ==========================================

    function tr(en, ms) {
        return language === "ms" ? ms : en;
    }

    function tacticKey(item) {
        return typeof item === "string"
            ? item
            : item.tactic;
    }

    function tacticLabel(item) {

        const key = tacticKey(item);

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
            "arena-setup",
            "arena-play",
            "arena-results"
        ].forEach(screen => {
            $(screen).hidden = screen !== id;
        });

        $(id).scrollIntoView({
            behavior: "smooth",
            block: "start"
        });
    }

    function showError(panel, message) {

        clearError(panel);

        const box = document.createElement("div");

        box.className = "arena-error";

        box.setAttribute("role", "alert");

        box.textContent = message;

        $(panel).prepend(box);
    }

    function clearError(panel) {

        $(panel)
            .querySelectorAll(".arena-error")
            .forEach(element => element.remove());

    }


    // ==========================================
    // 2. START BOT ARENA
    // ==========================================

    async function startArena() {

        if (busy) return;

        clearError("arena-setup");

        if (!API) {

            showError(
                "arena-setup",
                "Game API is missing. Check game-api.js."
            );

            return;
        }

        language = $("arena-language").value;

        difficulty = document.querySelector(
            'input[name="arena-difficulty"]:checked'
        ).value;

        busy = true;

        const button = $("arena-start");

        button.disabled = true;

        button.textContent = tr(
            "Starting...",
            "Memulakan..."
        );

        try {

            const response = await API.startArena(
                language,
                difficulty,
                2
            );

            if (
                !response.session_id ||
                !Array.isArray(response.scenarios) ||
                response.scenarios.length === 0
            ) {
                throw new Error(
                    "Invalid Bot Arena session."
                );
            }

            sessionId = response.session_id;

            scenarios = response.scenarios;

            history = [];

            currentIndex = 0;

            currentScore = 0;

            answered = false;

            selectedTactics.clear();

            $("arena-active-difficulty").textContent =
                getDifficultyLabel(difficulty);

            renderScenario();

            showScreen("arena-play");

        } catch (error) {

            showError(
                "arena-setup",
                error.message
            );

            console.error(error);

        } finally {

            busy = false;

            button.disabled = false;

            button.textContent = tr(
                "Enter Bot Arena",
                "Masuk Bot Arena"
            );

        }
    }


    // ==========================================
    // 3. RENDER CURRENT SCENARIO
    // ==========================================

    function renderScenario() {

        const scenario = scenarios[currentIndex];

        if (!scenario) return;

        answered = false;

        selectedTactics.clear();

        clearError("arena-play");

        $("arena-feedback").hidden = true;

        $("arena-feedback").classList.remove(
            "feedback-partial",
            "feedback-wrong"
        );

        $("arena-next").hidden = true;

        $("arena-next").disabled = false;

        $("arena-submit").hidden = false;

        $("arena-submit").disabled = true;

        $("arena-submit").textContent = tr(
            "Submit analysis",
            "Hantar analisis"
        );

        $("arena-round-label").textContent = tr(
            `Scenario ${currentIndex + 1} of ${scenarios.length}`,
            `Senario ${currentIndex + 1} daripada ${scenarios.length}`
        );

        $("arena-live-score").textContent = tr(
            `Score: ${currentScore}`,
            `Mata: ${currentScore}`
        );

        $("arena-progress-fill").style.width =
            ((currentIndex / scenarios.length) * 100) + "%";

        $("arena-message").textContent =
            scenario.message;

        renderOptions(scenario.options);

    }


    // ==========================================
    // 4. RENDER TACTIC OPTIONS
    // ==========================================

    function renderOptions(options) {

        const container = $("arena-options");

        container.replaceChildren();

        options.forEach(option => {

            const key = tacticKey(option);

            const label = document.createElement("label");

            label.className = "arena-tactic-option";

            label.dataset.tactic = key;

            const checkbox = document.createElement("input");

            checkbox.type = "checkbox";

            checkbox.value = key;

            const text = document.createElement("span");

            text.textContent = tacticLabel(option);

            checkbox.addEventListener("change", () => {

                if (answered || busy) return;

                if (checkbox.checked) {

                    selectedTactics.add(key);

                } else {

                    selectedTactics.delete(key);

                }

                label.classList.toggle(
                    "selected",
                    checkbox.checked
                );

                $("arena-submit").disabled =
                    selectedTactics.size === 0;

            });

            label.append(checkbox, text);

            container.appendChild(label);

        });
    }


    // ==========================================
    // 5. SUBMIT ANALYSIS
    // ==========================================

    async function submitAnalysis() {

        if (
            busy ||
            answered ||
            selectedTactics.size === 0
        ) return;

        clearError("arena-play");

        busy = true;

        const scenario = scenarios[currentIndex];

        const selected = Array.from(selectedTactics);

        const button = $("arena-submit");

        button.disabled = true;

        button.textContent = tr(
            "Analysing...",
            "Menganalisis..."
        );

        const inputs = document.querySelectorAll(
            "#arena-options input"
        );

        inputs.forEach(input => {
            input.disabled = true;
        });

        try {

            const result = await API.submitArenaAnswer(
                sessionId,
                scenario.id,
                selected
            );

            answered = true;

            currentScore = result.current_score;

            history.push({
                scenario: scenario,
                result: result,
                selected: selected
            });

            highlightOptions(result);

            renderFeedback(result);

            $("arena-live-score").textContent = tr(
                `Score: ${currentScore}`,
                `Mata: ${currentScore}`
            );

            $("arena-progress-fill").style.width =
                (((currentIndex + 1) / scenarios.length) * 100) + "%";

            button.hidden = true;

            $("arena-next").hidden = false;

            $("arena-next").textContent =
                currentIndex === scenarios.length - 1

                    ? tr(
                        "View results",
                        "Lihat keputusan"
                    )

                    : tr(
                        "Next scenario",
                        "Senario seterusnya"
                    );

        } catch (error) {

            showError(
                "arena-play",
                error.message
            );

            if (!answered) {

                inputs.forEach(input => {
                    input.disabled = false;
                });

                button.disabled =
                    selectedTactics.size === 0;

            }

            console.error(error);

        } finally {

            busy = false;

            button.textContent = tr(
                "Submit analysis",
                "Hantar analisis"
            );

        }
    }


    // ==========================================
    // 6. HIGHLIGHT TACTIC OPTIONS
    // ==========================================

    function highlightOptions(result) {

        const correct = new Set(
            (result.correct_tactics || []).map(tacticKey)
        );

        const incorrect = new Set(
            (result.incorrect_tactics || []).map(tacticKey)
        );

        const missed = new Set(
            (result.missed_tactics || []).map(tacticKey)
        );

        document.querySelectorAll(
            ".arena-tactic-option"
        ).forEach(option => {

            const key = option.dataset.tactic;

            option.classList.remove("selected");

            option.classList.add("locked");

            if (missed.has(key)) {

                option.classList.add("is-missed");

            } else if (incorrect.has(key)) {

                option.classList.add("is-wrong");

            } else if (
                correct.has(key) &&
                selectedTactics.has(key)
            ) {

                option.classList.add("is-correct");

            }

        });
    }


    // ==========================================
    // 7. RENDER TACTIC TAGS
    // ==========================================

    function renderTags(id, items, type) {

        const container = $(id);

        container.replaceChildren();

        if (!items || items.length === 0) {

            const empty = document.createElement("span");

            empty.className = "arena-empty";

            empty.textContent = tr("None", "Tiada");

            container.appendChild(empty);

            return;

        }

        items.forEach(item => {

            const tag = document.createElement("span");

            tag.className = "arena-tactic-tag " + type;

            tag.textContent = tacticLabel(item);

            container.appendChild(tag);

        });
    }


    // ==========================================
    // 8. RENDER EVIDENCE
    // ==========================================

    function renderEvidence(evidence) {

        const container = $("arena-evidence");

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

            const title = document.createElement("strong");

            title.textContent = tacticLabel(item);

            const message = document.createElement("p");

            message.textContent =
                item.matched_text ||
                item.text ||
                "";

            card.append(title, message);

            container.appendChild(card);

        });
    }


    // ==========================================
    // 9. DISPLAY BACKEND FEEDBACK
    // ==========================================

    function renderFeedback(result) {

        const feedback = $("arena-feedback");

        feedback.hidden = false;

        feedback.classList.toggle(
            "feedback-partial",
            !result.is_perfect
        );

        $("arena-feedback-title").textContent =
            result.is_perfect

                ? tr(
                    "Excellent analysis!",
                    "Analisis cemerlang!"
                )

                : tr(
                    "Analysis complete",
                    "Analisis selesai"
                );

        $("arena-feedback-text").textContent =
            result.is_perfect

                ? tr(
                    "You identified all the expected tactics correctly.",
                    "Anda mengenal pasti semua taktik yang dijangkakan dengan betul."
                )

                : tr(
                    "Review the correct, incorrect and missed tactics below.",
                    "Semak taktik betul, tidak tepat dan terlepas di bawah."
                );

        const missedKeys = new Set(
            (result.missed_tactics || []).map(tacticKey)
        );

        const identified = (result.correct_tactics || [])
            .filter(item =>
                selectedTactics.has(tacticKey(item)) &&
                !missedKeys.has(tacticKey(item))
            );

        renderTags(
            "arena-correct-tactics",
            identified,
            "correct"
        );

        renderTags(
            "arena-incorrect-tactics",
            result.incorrect_tactics,
            "incorrect"
        );

        renderTags(
            "arena-missed-tactics",
            result.missed_tactics,
            "missed"
        );

        renderEvidence(result.evidence);

        $("arena-explanation").textContent =
            result.explanation || "";

        $("arena-round-points").textContent =
            result.points_awarded;

        $("arena-round-xp").textContent =
            result.xp_awarded;

        feedback.scrollIntoView({
            behavior: "smooth",
            block: "nearest"
        });

    }


    // ==========================================
    // 10. NEXT SCENARIO
    // ==========================================

    async function nextScenario() {

        if (!answered || busy) return;

        if (currentIndex < scenarios.length - 1) {

            currentIndex++;

            renderScenario();

            showScreen("arena-play");

        } else {

            await finishArena();

        }
    }


    // ==========================================
    // 11. FINISH ARENA
    // ==========================================

    async function finishArena() {

        if (busy) return;

        clearError("arena-play");

        busy = true;

        const button = $("arena-next");

        button.disabled = true;

        button.textContent = tr(
            "Calculating results...",
            "Mengira keputusan..."
        );

        try {

            const response = await API.finishArena(
                sessionId
            );

            const results = response.results;

            if (!results) {
                throw new Error(
                    "Invalid results from backend."
                );
            }

            $("arena-final-score").textContent =
                `${results.score}/${results.maximum_score}`;

            $("arena-final-accuracy").textContent =
                `${results.accuracy}%`;

            $("arena-final-xp").textContent =
                results.xp_earned;

            $("arena-perfect-scenarios").textContent =
                `${results.perfect_scenarios}/${results.total_scenarios}`;

            $("arena-total-correct").textContent =
                results.correctly_identified_tactics;

            $("arena-total-missed").textContent =
                results.missed_tactics;

            $("arena-total-incorrect").textContent =
                results.incorrect_selections;

            $("arena-final-message").textContent =
                getFinalMessage(results.accuracy);

            renderReview();

            showScreen("arena-results");

            console.log(
                "Bot Arena completed:",
                results
            );

        } catch (error) {

            showError(
                "arena-play",
                error.message
            );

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
    // 12. PERFORMANCE MESSAGE
    // ==========================================

    function getFinalMessage(accuracy) {

        if (accuracy >= 90) {

            return tr(
                "Excellent! You demonstrated strong social engineering awareness.",
                "Cemerlang! Anda menunjukkan kesedaran kejuruteraan sosial yang tinggi."
            );
        }

        if (accuracy >= 70) {

            return tr(
                "Good work! Keep strengthening your ability to recognise manipulation.",
                "Bagus! Teruskan meningkatkan kemahiran mengenal pasti manipulasi."
            );
        }

        if (accuracy >= 50) {

            return tr(
                "A good start. Review the missed tactics and practise again.",
                "Permulaan yang baik. Semak taktik yang terlepas dan cuba lagi."
            );
        }

        return tr(
            "Keep learning. Every scenario is an opportunity to improve your scam awareness.",
            "Teruskan belajar. Setiap senario ialah peluang meningkatkan kesedaran penipuan."
        );
    }


    // ==========================================
    // 13. FINAL REVIEW
    // ==========================================

    function renderReview() {

        const container = $("arena-review");

        container.replaceChildren();

        history.forEach((entry, index) => {

            const scenario = entry.scenario;

            const result = entry.result;

            const article = document.createElement("article");

            article.className = "arena-review-item";

            const heading = document.createElement("h3");

            heading.textContent = tr(
                `Scenario ${index + 1}`,
                `Senario ${index + 1}`
            );

            const message = document.createElement("p");

            message.textContent = scenario.message;

            const selected = document.createElement("p");

            selected.textContent = tr(
                "Your selections: ",
                "Pilihan anda: "
            ) + entry.selected.map(tacticLabel).join(", ");

            const correct = document.createElement("p");

            correct.className = "review-correct";

            const identified = (result.correct_tactics || [])
                .filter(item =>
                    entry.selected.includes(tacticKey(item)) &&
                    !(result.missed_tactics || [])
                        .map(tacticKey)
                        .includes(tacticKey(item))
                );

            correct.textContent = tr(
                "Correctly identified: ",
                "Dikenal pasti dengan betul: "
            ) + (
                identified.map(tacticLabel).join(", ") ||
                tr("None", "Tiada")
            );

            const wrong = document.createElement("p");

            wrong.className = "review-wrong";

            wrong.textContent = tr(
                "Incorrect selections: ",
                "Pilihan tidak tepat: "
            ) + (
                (result.incorrect_tactics || [])
                    .map(tacticLabel)
                    .join(", ") ||
                tr("None", "Tiada")
            );

            const missed = document.createElement("p");

            missed.className = "review-missed";

            missed.textContent = tr(
                "Missed tactics: ",
                "Taktik terlepas: "
            ) + (
                (result.missed_tactics || [])
                    .map(tacticLabel)
                    .join(", ") ||
                tr("None", "Tiada")
            );

            const explanation = document.createElement("p");

            explanation.textContent =
                result.explanation || "";

            const rewards = document.createElement("p");

            rewards.textContent =
                tr("Points: ", "Mata: ") +
                result.points_awarded +
                " | XP: " +
                result.xp_awarded;

            article.append(
                heading,
                message,
                selected,
                correct,
                wrong,
                missed,
                explanation,
                rewards
            );

            container.appendChild(article);

        });
    }


    // ==========================================
    // 14. RESTART GAME
    // ==========================================

    function restartArena() {

        sessionId = null;

        scenarios = [];

        history = [];

        currentIndex = 0;

        currentScore = 0;

        selectedTactics.clear();

        answered = false;

        busy = false;

        $("arena-review").replaceChildren();

        $("arena-options").replaceChildren();

        $("arena-feedback").hidden = true;

        $("arena-progress-fill").style.width = "0%";

        clearError("arena-setup");

        clearError("arena-play");

        showScreen("arena-setup");

    }


    // ==========================================
    // 15. INITIALISE BOT ARENA
    // ==========================================

    function init() {

        if (!$("arena-setup")) return;

        $("arena-start").addEventListener(
            "click",
            startArena
        );

        $("arena-submit").addEventListener(
            "click",
            submitAnalysis
        );

        $("arena-next").addEventListener(
            "click",
            nextScenario
        );

        $("arena-retry").addEventListener(
            "click",
            restartArena
        );

        document.querySelectorAll(
            'input[name="arena-difficulty"]'
        ).forEach(input => {

            input.addEventListener("change", () => {

                document.querySelectorAll(
                    ".difficulty-option"
                ).forEach(option => {

                    const radio = option.querySelector("input");

                    option.classList.toggle(
                        "selected",
                        radio.checked
                    );

                });
            });
        });

        console.log(
            "ScamPause MY Bot Arena initialised successfully!"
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
