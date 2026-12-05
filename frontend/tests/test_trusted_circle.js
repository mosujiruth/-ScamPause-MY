// Run: node tests/test_trusted_circle.js (no install needed)
const vm = require("vm");
const fs = require("fs");
const path = require("path");

const tacticList = [
  { key: "urgency", label: "Urgency" },
  { key: "fear", label: "Fear" },
  { key: "authority_impersonation", label: "Authority impersonation" },
  { key: "secrecy", label: "Secrecy" },
  { key: "financial_pressure", label: "Financial pressure" },
  { key: "credential_request", label: "Credential requests" },
  { key: "unrealistic_reward", label: "Unrealistic rewards" }
];
const sp = {
  TACTICS: tacticList,
  norm(value) {
    const raw = String(value || "").toLowerCase().trim().replace(/[\s-]+/g, "_");
    if (raw.startsWith("authority")) return "authority_impersonation";
    if (raw.startsWith("financial")) return "financial_pressure";
    if (raw.startsWith("credential")) return "credential_request";
    if (raw.startsWith("reward") || raw.startsWith("unrealistic")) return "unrealistic_reward";
    return raw;
  },
  levelOf(result) {
    return result.concern_level === "HIGH_CONCERN"
      ? { label: "High concern", cls: "high" }
      : result.concern_level === "LOW_CONCERN"
        ? { label: "Low concern", cls: "low" }
        : { label: "Needs verification", cls: "mid" };
  }
};
const ctx = {
  window: { SP: sp },
  document: { addEventListener() {} },
  navigator: {}
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "js", "trusted-circle.js"), "utf8"), ctx);

const feature = ctx.window.TrustedCircle;
let failures = 0;
function check(name, condition) {
  console.log((condition ? "PASS " : "FAIL ") + name);
  if (!condition) failures++;
}

const saved = {
  message: "PRIVATE ORIGINAL MESSAGE WITH OTP 123456",
  result: {
    concern_level: "HIGH_CONCERN",
    score: 8.4,
    pressure_map: [
      { tactic: "urgency" },
      { tactic: "authority" },
      { tactic: "urgency" }
    ],
    indicators: [{ type: "credential_request" }],
    recommended_actions: ["Do not share your OTP.", "Verify through the official channel."]
  }
};
const summary = feature.extractScanSummary(saved);
check("extracts concern level and score from a scan", summary.level === "High concern" && summary.score === 8.4);
check("normalises and deduplicates tactic labels", summary.tactics.length === 3 && summary.tactics.some(t => t.label === "Authority impersonation"));
check("keeps recommendations for the second-opinion summary", summary.recommendations.length === 2);
const report = feature.buildReport(summary, "Can you help me verify this request?");
check("report includes a clear second-opinion request", report.includes("SECOND OPINION REQUEST"));
check("report includes the user's question", report.includes("Can you help me verify this request?"));
check("report excludes the original scanned message", !report.includes("PRIVATE ORIGINAL MESSAGE") && !report.includes("123456"));
check("report explains that automated scan is not proof", report.includes("not proof"));
check("empty scan result cannot create a report", feature.extractScanSummary(null) === null);
check("unknown tactics are converted into readable labels", feature.normaliseTactic("new-tactic") === "new_tactic");
console.log(failures ? `\n${failures} test(s) failed` : "\nAll Trusted Circle tests passed");
process.exit(failures ? 1 : 0);
