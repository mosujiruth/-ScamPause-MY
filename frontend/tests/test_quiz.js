// Run: node tests/test_quiz.js (no install needed)
const vm = require("vm");
const fs = require("fs");
const path = require("path");
const ctx = { window: {}, document: { readyState: "loading", addEventListener() {} }, Math };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "js", "quiz.js"), "utf8"), ctx);
const quiz = ctx.window.ScamPauseQuiz;
let failures = 0;
function check(name, condition) {
  console.log((condition ? "PASS " : "FAIL ") + name);
  if (!condition) failures++;
}
check("question bank contains ten or more questions", quiz.questions.length >= 10);
check("questions include English and Bahasa Melayu", quiz.questions.every(q => q.question.en && q.question.ms && q.explanation.en && q.explanation.ms));
check("each question has four answer options", quiz.questions.every(q => q.options.length === 4));
check("each correct answer index is valid", quiz.questions.every(q => q.correct >= 0 && q.correct < q.options.length));
check("selects the requested number of questions", quiz.selectQuestions(quiz.questions, 10, () => 0.5).length === 10);
check("does not select more than available", quiz.selectQuestions(quiz.questions, 99, () => 0.5).length === quiz.questions.length);
check("recognises correct answer", quiz.evaluateAnswer(quiz.questions[0], quiz.questions[0].correct));
check("rejects wrong answer", !quiz.evaluateAnswer(quiz.questions[0], (quiz.questions[0].correct + 1) % 4));
check("score feedback supports English", quiz.getScoreMessage(9, 10, "en").includes("Excellent"));
check("score feedback supports Bahasa Melayu", quiz.getScoreMessage(9, 10, "ms").includes("Cemerlang"));
console.log(failures ? `\n${failures} test(s) failed` : "\nAll Quick Quiz tests passed");
process.exit(failures ? 1 : 0);
