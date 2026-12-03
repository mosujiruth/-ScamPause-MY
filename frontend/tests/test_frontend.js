// Run: node tests/test_frontend.js   (no install needed)
const vm = require("vm"), fs = require("fs"), path = require("path");
const ctx = { console, setTimeout, clearTimeout, URL, URLSearchParams, AbortController, location: { search: "" }, document: { addEventListener() {} } };
ctx.window = ctx; vm.createContext(ctx);
["main.js", "api.js"].forEach(f => vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "js", f), "utf8"), ctx));
const run = code => vm.runInContext(code, ctx);
run("API_CONFIG.MOCK_DELAY_MS = 0");
let fails = 0;
const check = (name, ok) => { console.log((ok ? "PASS " : "FAIL ") + name); if (!ok) fails++; };
const keys = r => r.indicators.map(i => i.type.toLowerCase());
const FIELDS = ["status", "concern_level", "score", "message_prediction", "indicators", "pressure_map", "recommended_actions"];

(async () => {
  const cases = [
    ["EN bank OTP scam", "en", "URGENT: Your Maybank account will be blocked today. Send your OTP immediately to verify. Do not tell anyone.", "HIGH_CONCERN", ["credential_request", "urgency", "fear", "secrecy", "authority_impersonation"]],
    ["EN fake job scam", "en", "Congratulations! You are selected for a part-time job. Earn RM300 per day just liking videos. Pay a RM50 registration fee to start. Keep this secret from your friends.", "HIGH_CONCERN", ["unrealistic_reward", "financial_pressure", "secrecy"]],
    ["BM parcel scam", "ms", "Pos Laju: Bungkusan anda ditahan. Sila bayar RM3.50 segera di pautan ini atau parcel akan dipulangkan. Jangan beritahu sesiapa.", "HIGH_CONCERN", ["authority_impersonation", "financial_pressure", "urgency", "secrecy"]],
    ["BM bank TAC scam", "ms", "Akaun Maybank anda akan disekat. Sila beri kod TAC segera.", "HIGH_CONCERN", ["authority_impersonation", "fear", "credential_request", "urgency"]],
    ["EN normal message", "en", "Hi, are we still meeting at 1pm for lunch?", "LOW_CONCERN", []],
    ["BM normal message", "ms", "Jumpa di kafe pukul 1 ya, nanti saya belanja.", "LOW_CONCERN", []]
  ];
  for (const [name, lang, msg, level, tactics] of cases) {
    ctx._m = msg; ctx._l = lang;
    const r = await run("ScamAPI.analyze(_m, _l)");
    check(name + ": agreed fields present", FIELDS.every(f => f in r));
    check(name + ": level " + level, r.concern_level === level);
    check(name + ": tactics " + (tactics.join(", ") || "none"), tactics.every(t => keys(r).includes(t)) && keys(r).length === tactics.length);
    check(name + ": evidence is a substring of the message", r.pressure_map.every(p => msg.toLowerCase().includes(p.evidence.toLowerCase())));
  }
  const SP = ctx.SP, H = SP.highlight;
  let h = H("send your otp IMMEDIATELY", { credential_request: ["OTP"], urgency: ["immediately"] });
  check("highlight: case-insensitive, 2 marks", (h.html.match(/<mark/g) || []).length === 2 && !h.missing.length);
  h = H("send  your\notp now", { credential_request: ["send your otp"] });
  check("highlight: flexible whitespace", h.html.includes("<mark") && !h.missing.length);
  h = H("<b>OTP</b>", { credential_request: ["OTP"] });
  check("highlight: HTML is escaped", h.html.includes("&lt;b&gt;") && !h.html.includes("<b>"));
  h = H("hello there", { fear: ["arrest"] });
  check("highlight: missing evidence reported", h.missing[0] === "arrest" && !h.html.includes("<mark"));
  h = H("blocked, blocked", { fear: ["blocked"] });
  check("highlight: every occurrence", (h.html.match(/<mark/g) || []).length === 2);
  check("level fallback from score", SP.levelOf({ score: 4 }).cls === "mid" && SP.levelOf({ score: 9 }).cls === "high" && SP.levelOf({ score: 1 }).cls === "low");

  // Error handling against a fake backend
  run("API_CONFIG.USE_MOCK = false");
  const tryErr = async (res) => { ctx.fetch = res; try { await run("ScamAPI.analyze('test message here', 'en')"); return "no error"; } catch (e) { return e.message; } };
  check("error: HTTP 500", /problem/.test(await tryErr(async () => ({ ok: false, status: 500, json: async () => { throw 1; } }))));
  check("error: server message used", (await tryErr(async () => ({ ok: false, status: 400, json: async () => ({ message: "Message is empty" }) }))) === "Message is empty");
  check("error: network down", /Can’t reach/.test(await tryErr(async () => { throw new TypeError("fetch failed"); })));
  check("error: missing fields", /missing: score/.test(await tryErr(async () => ({ ok: true, status: 200, json: async () => ({ status: "success", concern_level: "LOW_CONCERN", message_prediction: "x", indicators: [], pressure_map: [], recommended_actions: [] }) }))));
  let sent;
  ctx.fetch = async (u, o) => { sent = JSON.parse(o.body); return { ok: true, status: 200, json: async () => ({ status: "success", concern_level: "LOW_CONCERN", score: 1, message_prediction: "legitimate_like", indicators: [], pressure_map: [], recommended_actions: [] }) }; };
  await run("ScamAPI.analyze('test message here', 'ms')");
  check("request body is exactly {message, language}", Object.keys(sent).join() === "message,language" && sent.language === "ms");
  console.log(fails ? "\n" + fails + " FAILED" : "\nAll tests passed"); process.exit(fails ? 1 : 0);
})();
