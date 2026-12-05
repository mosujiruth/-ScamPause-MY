// Run: node tests/test_pause_before_pay.js (no install needed)
const vm = require("vm");
const fs = require("fs");
const path = require("path");
const ctx = { window: {}, document: { addEventListener() {} } };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "js", "pause-before-pay.js"), "utf8"), ctx);
const feature = ctx.window.PauseBeforePay;
let failures = 0;
function check(name, condition) {
  console.log((condition ? "PASS " : "FAIL ") + name);
  if (!condition) failures++;
}
const general = feature.buildChecklist("general", []);
check("general checklist has shared safety checks", general.items.some(x => x.id === "verify") && general.items.some(x => x.id === "private-info"));
check("bank checklist includes safe-account warning", feature.buildChecklist("bank", []).items.some(x => x.id === "bank-safe-account"));
check("job checklist includes upfront fee warning", feature.buildChecklist("job", []).items.some(x => x.id === "job-fee"));
check("parcel checklist includes official tracking check", feature.buildChecklist("parcel", []).items.some(x => x.id === "parcel-tracking"));
check("shopping checklist recommends staying on platform", feature.buildChecklist("shopping", []).items.some(x => x.id === "shop-platform"));
check("prize checklist warns about release fees", feature.buildChecklist("prize", []).items.some(x => x.id === "prize-fee"));
check("authority checklist recommends independent contact", feature.buildChecklist("authority", []).items.some(x => x.id === "authority-contact"));
const tailored = feature.buildChecklist("general", ["urgency", "credential_request", "secrecy"]);
check("scan tactics add relevant personalised reminders", ["signal-urgency", "signal-credentials", "signal-secrecy"].every(id => tailored.items.some(x => x.id === id)));
check("duplicate tactic keys do not duplicate checklist items", feature.buildChecklist("general", ["urgency", "urgency"]).items.filter(x => x.id === "signal-urgency").length === 1);
check("unknown situation safely falls back to general", feature.buildChecklist("unknown", []).title === general.title);
console.log(failures ? `\n${failures} test(s) failed` : "\nAll Pause Before You Pay tests passed");
process.exit(failures ? 1 : 0);
