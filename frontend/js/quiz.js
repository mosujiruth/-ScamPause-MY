
(function () {
    "use strict";

    const API = window.ScamPauseGameAPI;

    const TACTIC_LABELS = {
        en: {
            urgency: "Urgency / Time Pressure",
            fear: "Fear / Threats",
            authority: "Authority Impersonation",
            secrecy: "Secrecy",
            financial_pressure: "Financial Pressure",
            credential_request: "Credential Request",
            unrealistic_reward: "Unrealistic Reward"
        },
        ms: {
            urgency: "Desakan Masa",
            fear: "Ketakutan / Ancaman",
            authority: "Penyamaran Pihak Berkuasa",
            secrecy: "Kerahsiaan",
            financial_pressure: "Tekanan Kewangan",
            credential_request: "Permintaan Maklumat Kelayakan",
            unrealistic_reward: "Ganjaran Tidak Munasabah"
        }
    };

    function getScoreMessage(accuracy, language) {

        if (language === "ms") {
            if (accuracy >= 90)
                return "Cemerlang! Anda mengenali kebanyakan tanda amaran.";

            if (accuracy >= 70)
                return "Bagus! Teruskan mengukuhkan kemahiran anda.";

            if (accuracy >= 50)
                return "Permulaan yang baik. Semak penerangan dan cuba lagi.";

            return "Terus belajar. Ulang kaji penerangan dan cuba sekali lagi.";
        }

        if (accuracy >= 90)
            return "Excellent! You recognised most of the warning signs.";

        if (accuracy >= 70)
            return "Good work! Keep strengthening your scam-awareness skills.";

        if (accuracy >= 50)
            return "A good start. Review the explanations and try again.";

        return "Keep learning. Review the explanations and try again.";
    }

    window.ScamPauseQuiz = Object.freeze({
        getScoreMessage
    });


    function init() {

        const setup = document.getElementById("quiz-setup");

        if (!setup) return;

        const playScreen = document.getElementById("quiz-play");
        const resultScreen = document.getElementById("quiz-results");

        const languageSelect = document.getElementById("quiz-language");
        const startButton = document.getElementById("quiz-start");

        const questionNumber = document.getElementById("question-number");
        const progressText = document.getElementById("quiz-progress-text");
        const progressBar = document.getElementById("quiz-progress-fill");

        const category = document.getElementById("quiz-category");
        const questionText = document.getElementById("quiz-question");
        const optionsBox = document.getElementById("quiz-options");

        const feedback = document.getElementById("quiz-feedback");
        const feedbackTitle = document.getElementById("feedback-title");
        const feedbackText = document.getElementById("feedback-text");

        const nextButton = document.getElementById("quiz-next");

        const finalScore = document.getElementById("final-score");
        const finalTotal = document.getElementById("final-total");
        const finalPercent = document.getElementById("final-percent");
        const finalMessage = document.getElementById("final-message");

        const reviewList = document.getElementById("quiz-review");
        const retryButton = document.getElementById("quiz-retry");

        let language = "en";
        let sessionId = null;

        let questions = [];
        let answers = [];

        let currentIndex = 0;
        let currentScore = 0;
        let pointsPerQuestion = 10;

        let isSubmitting = false;
        let isFinishing = false;


        // =====================================
        // LANGUAGE HELPERS
        // =====================================

        function translate(english, malay) {
            return language === "ms" ? malay : english;
        }

        function getTacticLabel(tactic) {

            return (
                TACTIC_LABELS[language][tactic] ||
                translate("Social Engineering", "Kejuruteraan Sosial")
            );
        }


        // =====================================
        // DISPLAY QUESTION
        // =====================================

        function renderQuestion() {

            const question = questions[currentIndex];

            if (!question) return;

            const total = questions.length;

            questionNumber.textContent =
                `${currentIndex + 1} / ${total}`;

            progressText.textContent = translate(
                `Question ${currentIndex + 1} of ${total}`,
                `Soalan ${currentIndex + 1} daripada ${total}`
            );

            progressBar.style.width =
                Math.round((currentIndex / total) * 100) + "%";

            category.textContent = translate(
                "Social Engineering Scenario",
                "Senario Kejuruteraan Sosial"
            );

            questionText.textContent =
                question.question + "\n\n" + question.scenario;

            questionText.style.whiteSpace = "pre-line";

            optionsBox.replaceChildren();

            feedback.hidden = true;
            nextButton.hidden = true;

            isSubmitting = false;

            question.options.forEach((option, index) => {

                const button = document.createElement("button");

                button.type = "button";
                button.className = "quiz-option";

                button.textContent =
                    String.fromCharCode(65 + index) + ". " + option;

                button.addEventListener("click", function () {
                    chooseAnswer(index);
                });

                optionsBox.appendChild(button);
            });
        }


        // =====================================
        // SUBMIT ANSWER TO BACKEND
        // =====================================

        async function chooseAnswer(selectedIndex) {

            if (isSubmitting || answers[currentIndex]) return;

            isSubmitting = true;

            const question = questions[currentIndex];

            const buttons = Array.from(
                optionsBox.querySelectorAll("button")
            );

            buttons.forEach(button => {
                button.disabled = true;
            });

            try {

                const result = await API.submitAnswer(
                    sessionId,
                    question.id,
                    selectedIndex
                );

                const correct = result.is_correct;

                currentScore = result.current_score;

                answers[currentIndex] = {

                    selected: selectedIndex,

                    correct: correct,

                    correctAnswer: result.correct_answer,

                    correctOption: result.correct_option,

                    explanation: result.explanation,

                    pointsAwarded: result.points_awarded

                };


                // Highlight correct and incorrect answers

                buttons.forEach((button, index) => {

                    if (index === result.correct_answer) {
                        button.classList.add("is-correct");
                    }

                    if (index === selectedIndex && !correct) {
                        button.classList.add("is-wrong");
                    }

                });


                // Display feedback

                feedback.hidden = false;

                feedback.classList.toggle(
                    "feedback-correct",
                    correct
                );

                feedback.classList.toggle(
                    "feedback-wrong",
                    !correct
                );

                feedbackTitle.textContent = correct
                    ? translate("Correct!", "Betul!")
                    : translate("Not quite", "Belum tepat");

                feedbackText.textContent =

                    translate(
                        "Correct answer: ",
                        "Jawapan betul: "
                    ) + result.correct_option +

                    "\n\n" + result.explanation +

                    "\n\n" + translate(
                        `Points awarded: +${result.points_awarded}`,
                        `Mata diperoleh: +${result.points_awarded}`
                    );

                feedbackText.style.whiteSpace = "pre-line";


                // Update progress

                progressBar.style.width =
                    Math.round(
                        (result.answered_questions / questions.length) * 100
                    ) + "%";


                // Show next button

                nextButton.hidden = false;

                nextButton.textContent =
                    currentIndex === questions.length - 1

                        ? translate("View results", "Lihat keputusan")

                        : translate("Next question", "Soalan seterusnya");


            } catch (error) {

                buttons.forEach(button => {
                    button.disabled = false;
                });

                alert(error.message);

            } finally {

                isSubmitting = false;

            }
        }


        // =====================================
        // REVIEW ANSWERS
        // =====================================

        function renderReview() {

            reviewList.replaceChildren();

            questions.forEach((question, index) => {

                const answer = answers[index];

                const article = document.createElement("article");

                article.className = "quiz-review-item";

                const heading = document.createElement("h3");

                heading.textContent =
                    `${index + 1}. ${question.scenario}`;

                const outcome = document.createElement("p");

                outcome.className = answer.correct
                    ? "review-correct"
                    : "review-wrong";

                outcome.textContent = answer.correct
                    ? translate(
                        "Your answer was correct.",
                        "Jawapan anda betul."
                    )
                    : translate(
                        "Your answer was incorrect.",
                        "Jawapan anda tidak tepat."
                    );

                const selected = document.createElement("p");

                selected.textContent =
                    translate("Your answer: ", "Jawapan anda: ") +
                    question.options[answer.selected];

                const correct = document.createElement("p");

                correct.textContent =
                    translate("Correct answer: ", "Jawapan betul: ") +
                    answer.correctOption;

                const explanation = document.createElement("p");

                explanation.className = "review-explanation";

                explanation.textContent = answer.explanation;

                const points = document.createElement("p");

                points.textContent =
                    translate("Points: ", "Mata: ") +
                    answer.pointsAwarded;

                article.append(
                    heading,
                    outcome,
                    selected,
                    correct,
                    explanation,
                    points
                );

                reviewList.appendChild(article);

            });
        }


        // =====================================
        // FINISH QUIZ
        // =====================================

        async function finishQuiz() {

            if (isFinishing) return;

            isFinishing = true;

            nextButton.disabled = true;

            nextButton.textContent = translate(
                "Calculating results...",
                "Mengira keputusan..."
            );

            try {

                const response = await API.finishQuiz(sessionId);

                const results = response.results;

                setup.hidden = true;
                playScreen.hidden = true;
                resultScreen.hidden = false;

                finalScore.textContent = results.score;

                finalTotal.textContent = results.maximum_score;

                finalPercent.textContent =
                    results.accuracy + "%";

                finalMessage.textContent =

                    getScoreMessage(
                        results.accuracy,
                        language
                    ) +

                    "\n\n" +

                    translate(
                        `Correct answers: ${results.correct_answers} / ${results.total_questions}\nXP earned: ${results.xp_earned}`,
                        `Jawapan betul: ${results.correct_answers} / ${results.total_questions}\nXP diperoleh: ${results.xp_earned}`
                    );

                finalMessage.style.whiteSpace = "pre-line";

                renderReview();

                resultScreen.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });

            } catch (error) {

                alert(error.message);

                nextButton.disabled = false;

                nextButton.textContent = translate(
                    "Retry finishing",
                    "Cuba selesaikan semula"
                );

                isFinishing = false;
            }
        }


        // =====================================
        // NEXT QUESTION
        // =====================================

        async function nextQuestion() {

            if (!answers[currentIndex] || isSubmitting || isFinishing) {
                return;
            }

            if (currentIndex >= questions.length - 1) {

                await finishQuiz();

                return;
            }

            currentIndex++;

            renderQuestion();

            playScreen.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        }


        // =====================================
        // START QUIZ
        // =====================================

        async function startQuiz() {

            if (!API) {

                alert(
                    "Quiz API is missing. Check that js/game-api.js is loaded before js/quiz.js."
                );

                return;
            }

            language = languageSelect.value === "ms" ? "ms" : "en";

            startButton.disabled = true;

            startButton.textContent = translate(
                "Starting quiz...",
                "Memulakan kuiz..."
            );

            try {

                const response = await API.startQuiz(
                    language,
                    7
                );

                sessionId = response.session_id;

                questions = response.questions;

                pointsPerQuestion = response.points_per_question;

                if (!Array.isArray(questions) || questions.length === 0) {
                    throw new Error("The backend returned no quiz questions.");
                }

                currentIndex = 0;

                currentScore = 0;

                answers = [];

                isSubmitting = false;

                isFinishing = false;

                nextButton.disabled = false;

                setup.hidden = true;

                resultScreen.hidden = true;

                playScreen.hidden = false;

                renderQuestion();

                playScreen.scrollIntoView({
                    behavior: "smooth",
                    block: "start"
                });

            } catch (error) {

                alert(error.message);

            } finally {

                startButton.disabled = false;

                startButton.textContent = translate(
                    "Start quiz",
                    "Mula kuiz"
                );
            }
        }


        // =====================================
        // RETRY QUIZ
        // =====================================

        function retryQuiz() {

            sessionId = null;

            questions = [];

            answers = [];

            currentIndex = 0;

            currentScore = 0;

            isSubmitting = false;

            isFinishing = false;

            resultScreen.hidden = true;

            playScreen.hidden = true;

            setup.hidden = false;

            setup.scrollIntoView({
                behavior: "smooth",
                block: "start"
            });
        }


        // =====================================
        // EVENT LISTENERS
        // =====================================

        startButton.addEventListener("click", startQuiz);

        nextButton.addEventListener("click", nextQuestion);

        retryButton.addEventListener("click", retryQuiz);

    }


    if (document.readyState === "loading") {

        document.addEventListener("DOMContentLoaded", init);

    } else {

        init();

    }

})();
