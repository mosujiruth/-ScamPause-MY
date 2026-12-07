// Set USE_MOCK to false once Member 2's Flask API is running.


const API_CONFIG = {
    USE_MOCK: window.SCAMPAUSE_USE_MOCK ?? true,
    BASE_URL: window.SCAMPAUSE_API_BASE_URL || "https://scampause-api.onrender.com",
    TIMEOUT_MS: 15000,
    MOCK_DELAY_MS: 1800
};


// Dev switch: scanner.html?mock=0 uses the real API. ?api=URL is accepted for localhost only,
// so a crafted link can never make the site send someone’s message to another server.
(function () {
  try {
    const q = new URLSearchParams(location.search);
    if (q.has("mock")) API_CONFIG.USE_MOCK = q.get("mock") !== "0";
    if (q.get("api")) { const u = new URL(q.get("api")); if (["localhost", "127.0.0.1"].includes(u.hostname)) API_CONFIG.BASE_URL = u.origin; }
  } catch (e) {}
})();

const MOCK = {
  rules: {
    urgency: /\b(urgent|immediately|right now|within \d+ (?:hours?|minutes?)|today|segera|sekarang)\b/gi,
    fear: /(blocked|suspended|frozen|arrest(?:ed)?|legal action|police|disekat|dibekukan|ditangkap|saman)/gi,
    authority_impersonation: /(bank negara|pdrm|lhdn|maybank|cimb|public bank|j&t|pos laju|polis|mahkamah)/gi,
    secrecy: /(do not tell anyone|don'?t tell anyone|keep (?:this )?secret|jangan beritahu(?: sesiapa)?|rahsiakan)/gi,
    financial_pressure: /(transfer|deposit|registration fee|processing fee|pay (?:a )?rm ?\d+|bayar(?: rm ?[\d.]+)?)/gi,
    credential_request: /(\botp\b|\btac\b|password|\bpin\b|kata laluan|ic number|card number|nombor kad)/gi,
    unrealistic_reward: /(earn rm ?\d+(?: per day| a day| sehari)?|rm ?\d+ per day|you(?: have)? won|prize|congratulations|guaranteed|menang|hadiah|gaji lumayan)/gi
  },
  weight: { urgency: 1.5, fear: 2, authority_impersonation: 1.5, secrecy: 2, financial_pressure: 2, credential_request: 3, unrealistic_reward: 2 },
  why: {
    urgency: "The message pressures you to act quickly.",
    fear: "The message threatens a bad outcome to scare you.",
    authority_impersonation: "The message uses the name of a bank, courier or authority.",
    secrecy: "The message asks you to keep it from other people.",
    financial_pressure: "The message pushes you to pay or transfer money.",
    credential_request: "The message requests sensitive authentication information.",
    unrealistic_reward: "The message promises easy money or a prize."
  },
  advice: {
    urgency: "Slow down. Real organisations don’t demand action within minutes.",
    fear: "Don’t react to threats. Call the organisation using the number on its official website.",
    authority_impersonation: "Verify the sender through an official channel you find yourself.",
    secrecy: "Tell a friend, family member or lecturer. Scammers rely on secrecy.",
    financial_pressure: "Don’t pay or transfer anything until you have verified the recipient.",
    credential_request: "Never share your OTP, password or PIN with anyone.",
    unrealistic_reward: "If it sounds too good to be true, it probably is."
  },
  async analyze(message) {
    await new Promise(r => setTimeout(r, API_CONFIG.MOCK_DELAY_MS));
    const tactics = [], map = [];
    let score = 0;
    for (const [key, re] of Object.entries(this.rules)) {
      const hits = [...new Set(message.match(re) || [])].slice(0, 2);
      if (!hits.length) continue;
      score += this.weight[key];
      tactics.push({ key, evidence: hits[0] });
      hits.forEach(h => map.push({ tactic: key, evidence: h }));
    }
    score = Math.min(10, Math.round(score * 10) / 10);
    return {
      status: "success",
      concern_level: score < 3 ? "LOW_CONCERN" : score < 6 ? "NEEDS_VERIFICATION" : "HIGH_CONCERN",
      score,
      message_prediction: score >= 3 ? "spam_or_suspicious_like" : "legitimate_like",
      indicators: tactics.map(t => ({ type: t.key.toUpperCase(), evidence: t.evidence, explanation: this.why[t.key] })),
      pressure_map: map,
      recommended_actions: tactics.length
        ? [...tactics.map(t => this.advice[t.key]), "Verify the sender independently."]
        : ["No pressure tactics found. Still verify the sender before sending money or personal details."]
    };
  }
};

const REQUIRED = ["status", "concern_level", "score", "message_prediction", "indicators", "pressure_map", "recommended_actions"];

function httpMessage(code) {
  return code === 400 ? "The server couldn’t read that message. Check it and try again."
    : code === 413 ? "That message is too long. Shorten it and try again."
    : code === 429 ? "Too many requests. Wait a moment and try again."
    : code >= 500 ? "The analysis server hit a problem. Try again in a moment."
    : "The analysis failed (error " + code + ").";
}
// Checks the agreed response structure. Never renames or rewrites fields.
function validateResponse(d) {
  if (!d || typeof d !== "object") throw new Error("The server sent a response we couldn’t read.");
  if (d.status !== "success") throw new Error(d.message || d.error || "The analysis failed. Please try again.");
  const missing = REQUIRED.filter(k => !(k in d));
  if (missing.length) throw new Error("The server response is missing: " + missing.join(", ") + ".");
  if (!Array.isArray(d.indicators) || !Array.isArray(d.pressure_map) || !Array.isArray(d.recommended_actions) || isNaN(Number(d.score)))
    throw new Error("The server response has the wrong format.");
  return d;
}

const ScamAPI = {
  async analyze(message, language) {
    language = language === "ms" ? "ms" : "en";
    if (API_CONFIG.USE_MOCK) return validateResponse(await MOCK.analyze(message));
    const ctl = new AbortController(), timer = setTimeout(() => ctl.abort(), API_CONFIG.TIMEOUT_MS);
    try {
      const res = await fetch(API_CONFIG.BASE_URL + "/api/analyze", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message, language }), signal: ctl.signal
      });
      const data = await res.json().catch(() => null);
      if (!res.ok) throw new Error((data && data.message) || httpMessage(res.status));
      return validateResponse(data);
    } catch (e) {
      if (e.name === "AbortError") throw new Error("The analysis took too long. Please try again.");
      if (e.name === "TypeError") throw new Error("Can’t reach the analysis server. Check that it is running and try again.");
      throw e;
    } finally { clearTimeout(timer); }
  },
  async health() {
    if (API_CONFIG.USE_MOCK) return true;
    try { return (await fetch(API_CONFIG.BASE_URL + "/api/health")).ok; } catch (e) { return false; }
  }
};
