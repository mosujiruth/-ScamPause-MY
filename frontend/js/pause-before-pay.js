(function () {
  "use strict";

  const commonItems = [
    { id: "pause", title: "Pause and ignore countdowns or threats", detail: "Do not act just because a message says you have only minutes or threatens an immediate consequence." },
    { id: "verify", title: "Verify through a channel you find independently", detail: "Open the official app or type the organisation's known website yourself. Do not rely on links or phone numbers supplied in the message." },
    { id: "private-info", title: "Keep passwords, PINs and OTP/TAC codes private", detail: "Do not share login details, recovery codes, card details or remote access to your device." },
    { id: "payment-check", title: "Do not send money based only on a message", detail: "Pause before paying deposits, release fees, taxes, processing charges or transferring money to a new account." },
    { id: "second-opinion", title: "Ask someone independent to review the request", detail: "If you feel pressured or unsure, speak to someone you trust before taking action." }
  ];

  const templates = {
    general: {
      title: "General safety check",
      description: "Start with these checks whenever a message, offer or request feels unusual.",
      items: []
    },
    bank: {
      title: "Bank and account safety check",
      description: "Use these extra checks for messages about blocked accounts, suspicious transactions or verification.",
      items: [
        { id: "bank-official", title: "Contact the bank using its official app or the number on your bank card", detail: "Do not call a number or open a link just because it appeared in the message." },
        { id: "bank-safe-account", title: "Do not transfer money to a so-called safe or temporary account", detail: "Treat instructions to move funds to protect them as a serious warning sign." }
      ]
    },
    job: {
      title: "Job and earning opportunity check",
      description: "Check the employer and the terms before paying a fee or sharing documents.",
      items: [
        { id: "job-company", title: "Check the company using independently found contact details", detail: "Look for a consistent company name, official website and verifiable contact information." },
        { id: "job-fee", title: "Question any upfront registration, training or equipment fee", detail: "Do not pay to unlock a job or earnings until the employer and arrangement have been independently verified." },
        { id: "job-terms", title: "Read the job duties, payment terms and written agreement", detail: "Be cautious if the work, pay or conditions are vague or keep changing." }
      ]
    },
    parcel: {
      title: "Parcel and delivery message check",
      description: "Confirm that the parcel and any delivery charge are real before following a message link.",
      items: [
        { id: "parcel-tracking", title: "Check the tracking number in the courier's official app or website", detail: "Type the courier's official web address yourself rather than opening a message link." },
        { id: "parcel-expected", title: "Confirm that you are actually expecting this parcel", detail: "Check your order history or ask the sender through a known contact method." },
        { id: "parcel-fee", title: "Verify any extra delivery or customs charge independently", detail: "Do not pay a small unexpected fee through an unverified link." }
      ]
    },
    shopping: {
      title: "Online purchase and marketplace check",
      description: "Check the seller and keep the transaction within a safer, traceable process.",
      items: [
        { id: "shop-seller", title: "Review the seller's history, ratings and product details", detail: "Look for consistent information and be cautious of copied photos or unusually low prices." },
        { id: "shop-platform", title: "Keep communication and payment on the marketplace platform", detail: "Avoid off-platform transfers or payment links sent separately by the seller." },
        { id: "shop-protection", title: "Check the platform's payment and buyer-protection terms", detail: "Understand what protection applies before confirming the purchase." }
      ]
    },
    prize: {
      title: "Prize, reward and investment check",
      description: "Be cautious of guaranteed rewards, unusually high returns or fees to release money.",
      items: [
        { id: "prize-official", title: "Check the promotion or investment with the organisation directly", detail: "Find its official website or contact details independently; do not use the message's link." },
        { id: "prize-fee", title: "Do not pay a fee to release a prize or guaranteed reward", detail: "Treat requests for advance tax, processing or delivery payments as a warning sign until independently verified." },
        { id: "prize-return", title: "Be sceptical of guaranteed or unusually high returns", detail: "Do not invest because someone creates urgency or promises that you cannot lose." }
      ]
    },
    authority: {
      title: "Authority or official-warning check",
      description: "A message that claims to be from a bank, police unit or government agency should be checked independently.",
      items: [
        { id: "authority-contact", title: "End the conversation and find the agency's official contact details yourself", detail: "Do not rely on a number, link or account provided by the person who contacted you." },
        { id: "authority-secret", title: "Do not keep the matter secret or move money under pressure", detail: "Requests for secrecy or transfers to a so-called safe account are serious warning signs." },
        { id: "authority-proof", title: "Ask for details you can verify independently", detail: "Do not treat caller ID, badges, logos or documents sent in a chat as proof of identity." }
      ]
    }
  };

  const tacticGuidance = {
    urgency: { id: "signal-urgency", title: "Do not follow the countdown", detail: "The scan detected urgency language. Take time to verify before responding." },
    fear: { id: "signal-fear", title: "Check threats through an independent official channel", detail: "The scan detected fear or threat language. Do not make a payment or share details to avoid a threat without verifying it." },
    authority_impersonation: { id: "signal-authority", title: "Verify the claimed organisation independently", detail: "The scan detected possible authority impersonation. Find the organisation's contact details yourself." },
    secrecy: { id: "signal-secrecy", title: "Do not agree to keep the request secret", detail: "The scan detected secrecy language. Ask an independent person or official channel to review the request." },
    financial_pressure: { id: "signal-financial", title: "Do not pay or transfer under pressure", detail: "The scan detected financial pressure. Verify the reason, recipient and payment route independently." },
    credential_request: { id: "signal-credentials", title: "Never share OTP, TAC, password or PIN codes", detail: "The scan detected a possible credential request. Keep authentication codes private." },
    unrealistic_reward: { id: "signal-reward", title: "Verify rewards before paying or sharing information", detail: "The scan detected an unrealistic reward claim. Do not pay a fee to unlock a prize or promised return." }
  };

  function uniqueItems(items) {
    const seen = new Set();
    return items.filter(item => {
      if (!item || !item.id || seen.has(item.id)) return false;
      seen.add(item.id);
      return true;
    });
  }

  function buildChecklist(situation, tactics) {
    const selected = templates[situation] || templates.general;
    const tacticItems = (Array.isArray(tactics) ? tactics : [])
      .map(key => String(key || "").toLowerCase().replace(/[\s-]+/g, "_"))
      .map(key => tacticGuidance[key])
      .filter(Boolean);
    return {
      title: selected.title,
      description: selected.description,
      items: uniqueItems([...commonItems, ...selected.items, ...tacticItems])
    };
  }

  function readScanContext() {
    if (!window.SP || !window.SP.store || typeof window.SP.store.load !== "function") return null;
    const saved = window.SP.store.load();
    if (!saved || !saved.result) return null;
    const result = saved.result;
    const level = window.SP.levelOf ? window.SP.levelOf(result) : { label: "Needs verification", cls: "mid" };
    const rawTactics = [
      ...(Array.isArray(result.pressure_map) ? result.pressure_map.map(item => item.tactic) : []),
      ...(Array.isArray(result.indicators) ? result.indicators.map(item => item.type) : [])
    ];
    const tactics = [...new Set(rawTactics.map(key => window.SP.norm ? window.SP.norm(key) : String(key).toLowerCase()))];
    return { level, score: Number(result.score || 0), tactics };
  }

  function init() {
    const select = document.getElementById("situation");
    const list = document.getElementById("checklist-items");
    if (!select || !list) return;

    const title = document.getElementById("checklist-title");
    const description = document.getElementById("checklist-description");
    const count = document.getElementById("checklist-count");
    const progress = document.getElementById("checklist-progress");
    const progressFill = document.getElementById("checklist-progress-fill");
    const completion = document.getElementById("completion-message");
    const copyButton = document.getElementById("copy-checklist");
    const resetButton = document.getElementById("reset-checklist");
    const context = readScanContext();
    let currentItems = [];

    function updateProgress() {
      const checked = list.querySelectorAll('input[type="checkbox"]:checked').length;
      const total = currentItems.length;
      const percent = total ? Math.round((checked / total) * 100) : 0;
      count.textContent = `${checked} / ${total} checked`;
      progress.setAttribute("aria-valuenow", String(percent));
      progressFill.style.width = `${percent}%`;
      completion.hidden = !(total > 0 && checked === total);
    }

    function render() {
      const checklist = buildChecklist(select.value, context ? context.tactics : []);
      currentItems = checklist.items;
      title.textContent = checklist.title;
      description.textContent = checklist.description;
      list.replaceChildren();
      currentItems.forEach((item, index) => {
        const li = document.createElement("li");
        li.className = "checklist-item";
        const input = document.createElement("input");
        input.type = "checkbox";
        input.id = `safety-check-${index}`;
        input.addEventListener("change", updateProgress);
        const label = document.createElement("label");
        label.htmlFor = input.id;
        const strong = document.createElement("strong");
        strong.textContent = item.title;
        const small = document.createElement("small");
        small.textContent = item.detail;
        label.append(strong, small);
        li.append(input, label);
        list.append(li);
      });
      updateProgress();
    }

    select.addEventListener("change", render);
    resetButton.addEventListener("click", () => {
      list.querySelectorAll('input[type="checkbox"]').forEach(input => { input.checked = false; });
      updateProgress();
    });
    copyButton.addEventListener("click", async () => {
      const lines = [title.textContent, "", ...currentItems.map((item, index) => {
        const checked = list.querySelector(`#safety-check-${index}`)?.checked;
        return `${checked ? "[x]" : "[ ]"} ${item.title} — ${item.detail}`;
      }), "", "Reminder: completing this checklist does not prove a request is legitimate. Verify independently."];
      const text = lines.join("\n");
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
        } else {
          const helper = document.createElement("textarea");
          helper.value = text;
          helper.setAttribute("readonly", "");
          helper.style.position = "absolute";
          helper.style.left = "-9999px";
          document.body.append(helper);
          helper.select();
          document.execCommand("copy");
          helper.remove();
        }
        copyButton.textContent = "Copied!";
      } catch (error) {
        copyButton.textContent = "Copy unavailable";
      }
      window.setTimeout(() => { copyButton.textContent = "Copy checklist"; }, 1800);
    });

    if (context) {
      const card = document.getElementById("scan-context");
      const contextTitle = document.getElementById("scan-context-title");
      const contextCopy = document.getElementById("scan-context-copy");
      const tactics = document.getElementById("scan-tactics");
      card.hidden = false;
      const levelSpan = document.createElement("span");
      levelSpan.className = `scan-level ${context.level.cls}`;
      levelSpan.textContent = context.level.label;
      contextTitle.before(levelSpan);
      contextCopy.textContent = `Your latest scan reported a score of ${context.score}/10. This checklist includes extra reminders for the detected signals. It does not verify the message or sender.`;
      if (context.tactics.length) {
        context.tactics.forEach(key => {
          const chip = document.createElement("span");
          chip.className = "chip";
          chip.textContent = key.replace(/_/g, " ");
          tactics.append(chip);
        });
      } else {
        tactics.textContent = "No pressure tactics were listed in the latest scan.";
      }
    }

    render();
  }

  window.PauseBeforePay = { templates, tacticGuidance, buildChecklist };
  document.addEventListener("DOMContentLoaded", init);
})();
