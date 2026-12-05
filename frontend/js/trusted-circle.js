(function () {
  "use strict";

  const fallbackLabels = {
    urgency: "Urgency",
    fear: "Fear",
    authority_impersonation: "Authority impersonation",
    secrecy: "Secrecy",
    financial_pressure: "Financial pressure",
    credential_request: "Credential request",
    unrealistic_reward: "Unrealistic reward"
  };

  function normaliseTactic(value) {
    const raw = String(value || "").toLowerCase().trim().replace(/[\s-]+/g, "_");
    if (window.SP && typeof window.SP.norm === "function") return window.SP.norm(raw);
    if (raw.startsWith("authority")) return "authority_impersonation";
    if (raw.startsWith("financial")) return "financial_pressure";
    if (raw.startsWith("credential")) return "credential_request";
    if (raw.startsWith("reward") || raw.startsWith("unrealistic")) return "unrealistic_reward";
    return raw;
  }

  function tacticLabel(key) {
    const normalised = normaliseTactic(key);
    const known = window.SP && Array.isArray(window.SP.TACTICS)
      ? window.SP.TACTICS.find(item => item.key === normalised)
      : null;
    return known ? known.label : (fallbackLabels[normalised] || normalised.replace(/_/g, " "));
  }

  function extractScanSummary(saved) {
    if (!saved || !saved.result || typeof saved.result !== "object") return null;
    const result = saved.result;
    const level = window.SP && typeof window.SP.levelOf === "function"
      ? window.SP.levelOf(result)
      : { label: "Needs verification", cls: "mid" };
    const scoreValue = Number(result.score);
    const score = Number.isFinite(scoreValue) ? Math.max(0, Math.min(10, scoreValue)) : 0;
    const rawTactics = [
      ...(Array.isArray(result.pressure_map) ? result.pressure_map.map(item => item && item.tactic) : []),
      ...(Array.isArray(result.indicators) ? result.indicators.map(item => item && item.type) : [])
    ];
    const seen = new Set();
    const tactics = rawTactics.map(normaliseTactic).filter(key => {
      if (!key || seen.has(key)) return false;
      seen.add(key);
      return true;
    }).map(key => ({ key, label: tacticLabel(key) }));
    const recommendations = Array.isArray(result.recommended_actions)
      ? result.recommended_actions
          .filter(item => typeof item === "string" && item.trim())
          .slice(0, 4)
          .map(item => item.trim().slice(0, 220))
      : [];
    return {
      level: level && level.label ? level.label : "Needs verification",
      levelClass: level && level.cls ? level.cls : "mid",
      score,
      tactics,
      recommendations
    };
  }

  function buildReport(summary, question) {
    if (!summary) return "";
    const tacticsText = summary.tactics.length
      ? summary.tactics.map(item => item.label).join(", ")
      : "No listed pressure tactics were detected";
    const recommendations = summary.recommendations.length
      ? summary.recommendations.map(item => "- " + item).join("\n")
      : "- Verify the sender and request independently before taking action.";
    const cleanQuestion = String(question || "").trim().slice(0, 400);
    return [
      "SCAMPAUSE MY – SECOND OPINION REQUEST",
      "",
      "Hi, could you help me review a message or request before I respond?",
      "",
      "LATEST SCAN SUMMARY",
      "Concern level: " + summary.level,
      "Concern score: " + summary.score.toFixed(1) + "/10",
      "Potential tactics flagged: " + tacticsText,
      "",
      "SUGGESTED CHECKS",
      recommendations,
      "",
      "WHAT I WOULD LIKE HELP CHECKING",
      cleanQuestion || "Please help me verify who sent the request, whether it is genuine, and whether it is safe to respond or pay.",
      "",
      "Please help me verify it through an independent channel before I act.",
      "",
      "Privacy note: The original message is not included in this summary. The scan is an automated guide, not proof that a message is or is not a scam."
    ].join("\n");
  }

  async function copyText(text) {
    if (navigator.clipboard && typeof navigator.clipboard.writeText === "function") {
      await navigator.clipboard.writeText(text);
      return true;
    }
    const helper = document.createElement("textarea");
    helper.value = text;
    helper.setAttribute("readonly", "");
    helper.style.position = "fixed";
    helper.style.opacity = "0";
    document.body.appendChild(helper);
    helper.select();
    const copied = document.execCommand("copy");
    helper.remove();
    if (!copied) throw new Error("Copy is not available in this browser.");
    return true;
  }

  function init() {
    const app = document.getElementById("trusted-app");
    const empty = document.getElementById("trusted-empty");
    if (!app || !empty) return;

    const saved = window.SP && window.SP.store && typeof window.SP.store.load === "function"
      ? window.SP.store.load()
      : null;
    const summary = extractScanSummary(saved);

    if (!summary) {
      empty.hidden = false;
      app.hidden = true;
      return;
    }

    empty.hidden = true;
    app.hidden = false;

    const score = document.getElementById("tc-score");
    const level = document.getElementById("tc-level");
    const tacticCount = document.getElementById("tc-tactic-count");
    const tacticList = document.getElementById("tc-tactics");
    const recommendationList = document.getElementById("tc-recommendations");
    const question = document.getElementById("tc-question");
    const questionCount = document.getElementById("tc-question-count");
    const generate = document.getElementById("tc-generate");
    const reportPanel = document.getElementById("tc-report-panel");
    const report = document.getElementById("tc-report");
    const consent = document.getElementById("tc-consent");
    const copy = document.getElementById("tc-copy");
    const share = document.getElementById("tc-share");
    const clear = document.getElementById("tc-clear");
    const status = document.getElementById("tc-status");

    score.textContent = summary.score.toFixed(1);
    level.textContent = summary.level;
    level.classList.add(summary.levelClass);
    tacticCount.textContent = summary.tactics.length + " tactic(s) listed";

    tacticList.replaceChildren();
    if (summary.tactics.length) {
      summary.tactics.forEach(item => {
        const chip = document.createElement("span");
        chip.className = "chip";
        chip.textContent = item.label;
        tacticList.appendChild(chip);
      });
    } else {
      const noTactics = document.createElement("span");
      noTactics.className = "trusted-muted";
      noTactics.textContent = "No pressure tactics were listed in the latest scan.";
      tacticList.appendChild(noTactics);
    }

    recommendationList.replaceChildren();
    const recommendations = summary.recommendations.length
      ? summary.recommendations
      : ["Verify the sender and request independently before taking action."];
    recommendations.forEach(item => {
      const li = document.createElement("li");
      li.textContent = item;
      recommendationList.appendChild(li);
    });

    question.addEventListener("input", () => {
      questionCount.textContent = question.value.length + " / 400";
    });

    function updateShareControls() {
      const ready = !!report.value.trim() && consent.checked;
      copy.disabled = !ready;
      share.disabled = !ready;
    }

    generate.addEventListener("click", () => {
      report.value = buildReport(summary, question.value);
      reportPanel.hidden = false;
      consent.checked = false;
      updateShareControls();
      status.textContent = "Report prepared. Review and edit it before sharing.";
      report.focus();
    });

    report.addEventListener("input", updateShareControls);
    consent.addEventListener("change", updateShareControls);

    copy.addEventListener("click", async () => {
      if (!consent.checked || !report.value.trim()) return;
      try {
        await copyText(report.value);
        status.textContent = "Report copied. You can now paste it into a conversation with someone you trust.";
      } catch (error) {
        status.textContent = error && error.message ? error.message : "Could not copy the report.";
      }
    });

    share.addEventListener("click", async () => {
      if (!consent.checked || !report.value.trim()) return;
      if (navigator.share) {
        try {
          await navigator.share({
            title: "ScamPause MY – Second Opinion Request",
            text: report.value
          });
          status.textContent = "Share sheet opened. Check the destination before sending.";
        } catch (error) {
          status.textContent = error && error.name === "AbortError"
            ? "Sharing cancelled. Nothing was sent."
            : "Sharing is unavailable. You can copy the report instead.";
        }
      } else {
        try {
          await copyText(report.value);
          status.textContent = "Your browser does not support direct sharing. The report was copied instead.";
        } catch (error) {
          status.textContent = error && error.message ? error.message : "Sharing is unavailable in this browser.";
        }
      }
    });

    clear.addEventListener("click", () => {
      question.value = "";
      questionCount.textContent = "0 / 400";
      report.value = "";
      consent.checked = false;
      reportPanel.hidden = true;
      updateShareControls();
      status.textContent = "";
      generate.focus();
    });
  }

  window.TrustedCircle = {
    normaliseTactic,
    extractScanSummary,
    buildReport
  };

  document.addEventListener("DOMContentLoaded", init);
})();
