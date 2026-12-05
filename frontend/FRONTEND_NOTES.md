# ScamPause MY – Frontend notes (Division 1)

## Run it
Open `index.html` in a browser (or use VS Code Live Server). It starts in **demo mode** with a built-in mock analyser.

## Connect to Flask (Member 2)
1. In `js/api.js`, set `USE_MOCK: false` and `BASE_URL` to the Flask address (deployed URL later).
2. Flask needs CORS: `pip install flask-cors`, then `CORS(app)` in `app.py`.
3. Quick test without editing code: `scanner.html?mock=0` (add `&api=http://localhost:5000` if needed; `api` only accepts localhost).

Request: `POST /api/analyze` with `{ "message": "...", "language": "en" | "ms" }`.
Response fields used (unchanged): `status`, `concern_level`, `score`, `message_prediction`, `indicators`, `pressure_map`, `recommended_actions`.
The frontend rejects responses that miss a field and shows a clear error. It never renames fields.

Backend requirements for the UI to work well:
- `evidence` must be an exact substring of the submitted message (case doesn't matter, extra whitespace is tolerated). Unmatched evidence is listed under the message.
- `concern_level` is one of `LOW_CONCERN`, `NEEDS_VERIFICATION`, `HIGH_CONCERN` (falls back to score bands if not).
- Tactic names in `pressure_map[].tactic` / `indicators[].type`: urgency, fear, authority_impersonation, secrecy, financial_pressure, credential_request, unrealistic_reward (case-insensitive; `authority`, `financial`, `credential`, `reward` also accepted).
- Errors: return non-200 with `{ "status": "error", "message": "..." }` and the message is shown to the user.

## Privacy handling
- Results live in `sessionStorage` only (this tab), expire after 15 minutes, and can be cleared with "Clear this result".
- IC-like (12-digit) and card-like (13-19 digit) numbers are replaced with •••• before sending.
- No localStorage, cookies, analytics or console logging of messages. `no-referrer` is set on pages.
- Open question for Member 2: does the server log or store messages? The UI text only promises what the browser does.

## For Division 3
- `#safety-checklist` and `#trusted-circle` are empty mount points on `results.html`.
- In your script: `SP.onResult(({ result, message, level, tactics, masked }) => { ... })`
  (also fires as the `scampause:result` event). `tactics` is the list of detected tactic keys.
- Don't put the raw `message` into a Trusted Circle report by default.

## Tests
`node tests/test_frontend.js` runs English and Bahasa Melayu cases, highlighting and error handling.
Note: the mock only uses simple keyword rules to test the UI. Real accuracy comes from Member 2's models.


## ScamPause Challenge – Stage 1
- `challenge.html` is the new Challenge landing page.
- The existing Home, Scanner and Results navigation now links to Challenge.
- The homepage includes a "Try a challenge" call-to-action.
- The landing page introduces Quick Quiz and ScamPause Bot Arena.
- This stage is only the landing page and mode overview. Quiz gameplay, bot chat, scoring and game APIs are not implemented yet.
- Keep Bot Arena conversations fictional and in-game. Never request real passwords, OTPs, identity numbers or banking details.
- Do not send game messages to real people. Any training-data contribution must be optional, sanitised and reviewed before it is used.


## ScamPause Bot Arena – Stage 2
- `bot-arena.html` contains the bot/scenario selection, fictional chat simulation and post-game debrief.
- `css/bot-arena.css` contains page-specific styles and responsive layout.
- `js/bot-arena.js` currently uses deterministic mock replies and simple keyword signals only.
- The prototype does not call a backend, save conversations, or upload training data.
- The demo detector is not an ML prediction and must not be presented as model accuracy.
- All bots resist requests for payments, links or private information. The game is for defensive awareness and debriefing, not for improving real-world scam messages.
- Before connecting Division 2's API, agree the request/response schema and server-side safety controls. Any training-data contribution must be explicit opt-in, sanitised, and reviewed before use.
- Run `node tests/test_game.js` for the no-dependency Bot Arena logic tests.


## Feature 4 – Pause Before You Pay (Division 1 frontend)
- `pause-before-pay.html` is the standalone interactive safety-checklist page.
- `css/pause-before-pay.css` contains the page and results-entry styling.
- `js/pause-before-pay.js` builds situation-specific checklists for general requests, bank/account requests, jobs, parcels, shopping, prizes/investments and authority claims.
- If a recent scan result exists in this tab's existing 15-minute session storage, the page displays its concern level and detected tactics and adds relevant reminders. It does not display or upload the original message.
- The existing `#safety-checklist` results mount now links the user to Feature 4 and passes context through the existing session result.
- Checklist selections are page-only and are not uploaded or persisted. Copy checklist is a user-initiated local action.
- The checklist text is starter frontend content for the prototype. Division 3 should review and supply final educational wording/personalised resources before release.
- Run `node tests/test_pause_before_pay.js` for the no-dependency checklist logic tests.


## Feature 5 – Trusted Circle (Division 1 frontend)
- `trusted-circle.html` is the second-opinion report page.
- The page reads the latest scan summary from the existing 15-minute session-only scan storage.
- It displays concern level, score, detected tactic labels and scan recommendations.
- The original scanned message is deliberately excluded from the generated report by default.
- Users can add an optional short question, generate and edit a report, then copy or use the device share sheet after explicitly confirming they reviewed it.
- Nothing is sent automatically. The frontend does not collect contacts, upload the report or persist the report.
- The results page includes a Trusted Circle entry point; the Pause Before You Pay page and site navigation also link to the feature.
- Run `node tests/test_trusted_circle.js` for the no-dependency Trusted Circle logic tests.
- Division 3 should review final educational wording. Division 2 integration is not required for this frontend prototype.


## Feature 6 – ScamPause Challenge (Stage 5)
### Quick Quiz
- `quiz.html`, `css/quiz.css`, and `js/quiz.js` provide a 10-question interactive quiz.
- Questions and explanations are available in English and Bahasa Melayu.
- Each answer receives immediate feedback and an explanation.
- The result screen shows the score and a review of all answers.
- Quiz answers and scores are not persisted or uploaded.

### Bot Arena improvements
- `bot-arena.js` remains a local demo using fixed fictional bot replies and simple keyword matching; it is not a live AI model.
- The debrief now explains possible tactic signals and gives a defensive safer-response reminder.
- Learning XP is awarded for completing all three turns, not for producing more persuasive or successful scam messages.
- The demo blocks website URLs, email addresses and long number sequences.
- Conversations remain in browser memory only and are not uploaded, persisted or used for training.
- Run `node tests/test_quiz.js` and `node tests/test_game.js` for the new/updated tests.
- Division 3 should review the quiz wording and educational explanations before final submission.
- Division 2 integration should be added only after an agreed API contract is available.
