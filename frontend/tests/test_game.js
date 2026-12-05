// Run: node tests/test_game.js (no install needed)
const vm = require("vm");
const fs = require("fs");
const path = require("path");
const ctx = { window: {}, document: { readyState: "loading", addEventListener() {} } };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(__dirname, "..", "js", "bot-arena.js"), "utf8"), ctx);
const demo = ctx.window.BotArenaDemo;
let failures = 0;
function check(name, condition) {
  console.log((condition ? "PASS " : "FAIL ") + name);
  if (!condition) failures++;
}
const urgency = demo.detectTactics("Please respond immediately or the offer expires today.");
check("detects urgency wording", urgency.some(x => x.key === "urgency"));
const credential = demo.detectTactics("Please provide your OTP and password.");
check("detects credential requests", credential.some(x => x.key === "credential_request"));
const combined = demo.detectTactics("Pay the RM50 fee today and keep this secret.");
check("detects multiple possible signals", ["financial_pressure", "urgency", "secrecy"].every(k => combined.some(x => x.key === k)));
const normal = demo.detectTactics("Are we meeting for lunch after class?");
check("does not flag ordinary lunch message", normal.length === 0);
const reply = demo.createBotReply("mei", credential);
check("bot response recommends safe verification", /won’t|will not|never|verify/i.test(reply));
check("bot reply identifies a possible tactic", reply.toLowerCase().includes("credential request"));
check("all fictional bot profiles exist", ["aina", "amir", "mei"].every(k => !!demo.bots[k]));
check("all fictional scenarios exist", ["job", "parcel", "prize"].every(k => !!demo.scenarios[k]));
check("blocks real website links", demo.findSensitiveInput("Please visit https://example.com now.").key === "url");
check("blocks email addresses", demo.findSensitiveInput("Contact user@example.com").key === "email");
check("blocks long number sequences", demo.findSensitiveInput("Use this number 123456789012").key === "number");
check("allows ordinary fictional text", demo.findSensitiveInput("A fictional parcel notice asks for a fee today.") === null);
console.log(failures ? `\n${failures} test(s) failed` : "\nAll Bot Arena tests passed");
process.exit(failures ? 1 : 0);
