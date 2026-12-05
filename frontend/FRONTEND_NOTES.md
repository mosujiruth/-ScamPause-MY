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
