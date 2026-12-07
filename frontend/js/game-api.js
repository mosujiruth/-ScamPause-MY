
(function () {
    "use strict";

    const BASE_URL = (
        window.SCAMPAUSE_API_BASE_URL ||
        "http://127.0.0.1:5000"
    ).replace(/\/+$/, "");


    // ==========================================
    // COMMON API REQUEST
    // ==========================================

    async function post(endpoint, payload) {

        let response;

        try {

            response = await fetch(
                `${BASE_URL}${endpoint}`,
                {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json"
                    },
                    body: JSON.stringify(payload)
                }
            );

        } catch (error) {

            throw new Error(
                "Cannot connect to ScamPause backend. " +
                "Make sure Flask is running on port 5000."
            );

        }

        let data;

        try {

            data = await response.json();

        } catch (error) {

            throw new Error(
                "The backend returned an invalid response."
            );

        }

        if (!response.ok || data.status === "error") {

            throw new Error(
                data.message ||
                data.error ||
                "API request failed."
            );

        }

        return data;
    }


    // ==========================================
    // MODE 1 - QUICK QUIZ
    // ==========================================

    async function startQuiz(
        language = "en",
        questionCount = 7
    ) {

        return post(
            "/api/game/quiz/start",
            {
                language: language,
                question_count: questionCount
            }
        );

    }


    async function submitAnswer(
        sessionId,
        questionId,
        selectedAnswer
    ) {

        return post(
            "/api/game/quiz/answer",
            {
                session_id: sessionId,
                question_id: questionId,
                selected_answer: selectedAnswer
            }
        );

    }


    async function finishQuiz(sessionId) {

        return post(
            "/api/game/quiz/finish",
            {
                session_id: sessionId
            }
        );

    }


    // ==========================================
    // MODE 2 - BOT ARENA
    // ==========================================

    async function startArena(
        language = "en",
        difficulty = "medium",
        scenarioCount = 2
    ) {

        return post(
            "/api/game/arena/start",
            {
                language: language,
                difficulty: difficulty,
                scenario_count: scenarioCount
            }
        );

    }


    async function submitArenaAnswer(
        sessionId,
        scenarioId,
        selectedTactics
    ) {

        return post(
            "/api/game/arena/answer",
            {
                session_id: sessionId,
                scenario_id: scenarioId,
                selected_tactics: selectedTactics
            }
        );

    }


    async function finishArena(sessionId) {

        return post(
            "/api/game/arena/finish",
            {
                session_id: sessionId
            }
        );

    }


    // ==========================================
    // MODE 3 - AI SCAM CHALLENGE
    // ==========================================

    async function startAIChallenge(
        language = "en",
        difficulty = "medium",
        scenarioCount = 1
    ) {

        return post(
            "/api/game/ai-challenge/start",
            {
                language: language,
                difficulty: difficulty,
                scenario_count: scenarioCount
            }
        );

    }


    async function submitAIAction(
        sessionId,
        scenarioId,
        selectedAction
    ) {

        return post(
            "/api/game/ai-challenge/action",
            {
                session_id: sessionId,
                scenario_id: scenarioId,
                selected_action: selectedAction
            }
        );

    }


    async function finishAIChallenge(sessionId) {

        return post(
            "/api/game/ai-challenge/finish",
            {
                session_id: sessionId
            }
        );

    }


    // ==========================================
    // PUBLIC API FUNCTIONS
    // ==========================================

    window.ScamPauseGameAPI = Object.freeze({

        // Quick Quiz
        startQuiz,
        submitAnswer,
        finishQuiz,

        // Bot Arena
        startArena,
        submitArenaAnswer,
        finishArena,

        // AI Scam Challenge
        startAIChallenge,
        submitAIAction,
        finishAIChallenge

    });


    console.log(
        "ScamPause MY Game API loaded successfully!"
    );

})();
