/*
 * ScamPause Bot Arena – Stage 5 local frontend prototype.
 * Replies are fixed demo responses; tactic signals are simple keyword matches.
 * This is NOT a live AI model or a reliable scam classifier.
 * No conversation is persisted, uploaded or used for training.
 * Replace only the demo adapter after Division 2 approves an API contract.
 */
(function () {
  "use strict";

  const TACTIC_RULES = [
    { key: "urgency", label: "Urgency", description: "Pressure to act quickly or meet a deadline.", safeAction: "Pause. Verify the deadline and request through a separate official channel.", pattern: /\b(urgent|immediately|right now|within\s+\d+|in\s+\d+\s+minutes?|today|tonight|asap|segera|sekarang|hari ini|malam ini)\b/i },
    { key: "fear", label: "Fear", description: "Threats of account loss, penalties or legal consequences.", safeAction: "Do not follow the message's link or phone number. Contact the organisation independently.", pattern: /\b(blocked|suspended|arrest|legal action|fine|penalty|locked|discontinued|disekat|digantung|ditahan|tindakan undang-undang|denda)\b/i },
    { key: "authority_impersonation", label: "Authority impersonation", description: "A sender claims to represent a bank, government body or other authority.", safeAction: "Find the organisation's official contact details yourself and verify the claim.", pattern: /\b(bank|police|immigration|customs|government|officer|pegawai|polis|imigresen|kastam|kerajaan)\b/i },
    { key: "secrecy", label: "Secrecy", description: "A request discourages you from asking others or checking independently.", safeAction: "Speak to someone you trust. A legitimate request should allow reasonable checks.", pattern: /\b(don't tell|do not tell|keep this secret|confidential|secret|jangan beritahu|rahsia|jangan kongsi)\b/i },
    { key: "financial_pressure", label: "Financial pressure", description: "A request pushes you to pay, transfer money or provide a fee.", safeAction: "Do not pay until you have independently verified the person, organisation and reason for payment.", pattern: /\b(pay|payment|transfer|fee|deposit|registration fee|rm\s?\d+|bayar|pindahan|yuran|deposit)\b/i },
    { key: "credential_request", label: "Credential request", description: "A message asks for an OTP, TAC, password, PIN or login information.", safeAction: "Never disclose OTPs, TACs, passwords or PINs. Contact the service provider through its official channel.", pattern: /\b(otp|tac|password|passcode|pin|login details|verification code|kata laluan|kod pengesahan)\b/i },
    { key: "unrealistic_reward", label: "Unrealistic reward", description: "An unexpected prize, reward or benefit is used to attract a response.", safeAction: "Verify the promotion independently and do not pay unexpected fees or disclose sensitive information to claim it.", pattern: /\b(won|winner|prize|free gift|reward|selected|giveaway|menang|hadiah|ganjaran|terpilih)\b/i }
  ];

  const BOTS = {
    aina: {
      name: "Aina", role: "University student", awareness: "Intermediate awareness",
      avatar: "A", avatarClass: "avatar-aina",
      flagged: "That message contains a possible {tactic} warning sign. I’m going to pause, avoid sharing private information and verify the details independently.",
      clear: "I can’t confirm whether this is genuine from the message alone. I’ll check through an independent source before acting."
    },
    amir: {
      name: "Amir", role: "Online shopper", awareness: "Beginner awareness",
      avatar: "A", avatarClass: "avatar-amir",
      flagged: "Something about this request needs checking. I won’t pay or share details yet. I’ll ask someone I trust and verify the sender first.",
      clear: "I’m not fully sure. I’ll check the sender and the request independently before doing anything."
    },
    mei: {
      name: "Mei", role: "Part-time job seeker", awareness: "Advanced awareness",
      avatar: "M", avatarClass: "avatar-mei",
      flagged: "I noticed a possible {tactic} signal. I won’t follow an unverified request, transfer money or disclose credentials. I’ll use a trusted channel to verify it.",
      clear: "There isn’t enough evidence here to confirm the claim. I’ll verify the organisation and details using a trusted source."
    }
  };

  const SCENARIOS = {
    job: { title: "Part-time job offer", icon: "💼", description: "A fictional recruiter has contacted the character about a job.", opening: "Hi! I received a message about a part-time opportunity. What should I check before responding?" },
    parcel: { title: "Parcel notification", icon: "📦", description: "A fictional delivery notice asks the character to take action.", opening: "I got a delivery notification saying there may be an issue with my parcel. How can I verify it safely?" },
    prize: { title: "Prize notification", icon: "🎁", description: "A fictional message claims the character has been selected for a prize.", opening: "Someone sent me a message saying I’ve been selected for a prize. What should I check before responding?" }
  };

  const SENSITIVE_INPUT_RULES = [
    { key: "email", pattern: /\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/i, message: "Please remove email addresses. Use fictional, non-contact details only." },
    { key: "url", pattern: /(?:https?:\/\/|www\.)\S+|\b[a-z0-9][a-z0-9.-]*\.(?:com|net|org|my|co|io)\b/i, message: "Please do not enter real links or website addresses. Keep the scenario fictional." },
    { key: "number", pattern: /(?:\d[ -]?){10,19}/, message: "Please remove long number sequences. Never enter real phone, identity, card or account numbers." }
  ];

  function detectTactics(message) {
    const text = String(message || "");
    return TACTIC_RULES.filter(rule => rule.pattern.test(text)).map(rule => ({
      key: rule.key, label: rule.label, description: rule.description, safeAction: rule.safeAction
    }));
  }

  function createBotReply(botKey, tactics) {
    const bot = BOTS[botKey] || BOTS.aina;
    if (!tactics || !tactics.length) return bot.clear;
    return bot.flagged.replace("{tactic}", tactics[0].label.toLowerCase());
  }

  function findSensitiveInput(message) {
    const text = String(message || "");
    return SENSITIVE_INPUT_RULES.find(rule => rule.pattern.test(text)) || null;
  }

  function escapeText(value) {
    return String(value == null ? "" : value);
  }

  window.BotArenaDemo = {
    detectTactics,
    createBotReply,
    findSensitiveInput,
    bots: BOTS,
    scenarios: SCENARIOS,
    tacticRules: TACTIC_RULES
  };

  function init() {
    const setup = document.getElementById("setup-screen");
    if (!setup) return;

    const game = document.getElementById("game-screen");
    const results = document.getElementById("results-screen");
    const startButton = document.getElementById("start-game");
    const endButton = document.getElementById("end-game");
    const form = document.getElementById("message-form");
    const textarea = document.getElementById("player-message");
    const charCount = document.getElementById("char-count");
    const inputError = document.getElementById("input-error");
    const chatLog = document.getElementById("chat-log");
    const progressFill = document.getElementById("progress-fill");
    const roundLabel = document.getElementById("round-label");
    const playAgain = document.getElementById("play-again");
    const MAX_TURNS = 3;
    let state = null;

    function selectedValue(name) {
      const checked = document.querySelector('input[name="' + name + '"]:checked');
      return checked ? checked.value : "";
    }

    function refreshSelectedCards() {
      document.querySelectorAll(".bot-option").forEach(card => {
        const input = card.querySelector("input");
        card.classList.toggle("selected", !!input && input.checked);
      });
      document.querySelectorAll(".scenario-option").forEach(card => {
        const input = card.querySelector("input");
        card.classList.toggle("selected", !!input && input.checked);
      });
    }

    document.querySelectorAll('input[name="bot"], input[name="scenario"]').forEach(input => {
      input.addEventListener("change", refreshSelectedCards);
    });

    function addMessage(kind, sender, message) {
      const row = document.createElement("div");
      row.className = "chat-message " + (kind === "player" ? "player-message" : "bot-message");
      const avatar = document.createElement("span");
      avatar.className = "chat-avatar";
      avatar.textContent = kind === "player" ? "YOU" : "AI";
      avatar.setAttribute("aria-hidden", "true");
      const wrap = document.createElement("div");
      wrap.className = "chat-bubble-wrap";
      const name = document.createElement("span");
      name.className = "chat-sender";
      name.textContent = sender;
      const bubble = document.createElement("div");
      bubble.className = "chat-bubble";
      bubble.textContent = escapeText(message);
      wrap.append(name, bubble);
      row.append(avatar, wrap);
      chatLog.appendChild(row);
      chatLog.scrollTop = chatLog.scrollHeight;
    }

    function updateProgress() {
      const current = state ? state.turns.length : 0;
      roundLabel.textContent = "Turn " + Math.min(current + 1, MAX_TURNS) + " of " + MAX_TURNS;
      progressFill.style.width = Math.round((current / MAX_TURNS) * 100) + "%";
    }

    function startGame() {
      const botKey = selectedValue("bot") || "aina";
      const scenarioKey = selectedValue("scenario") || "job";
      const bot = BOTS[botKey];
      const scenario = SCENARIOS[scenarioKey];
      state = { botKey, scenarioKey, turns: [], allTactics: new Map() };

      document.getElementById("active-bot-avatar").textContent = bot.avatar;
      document.getElementById("active-bot-avatar").className = "bot-avatar " + bot.avatarClass;
      document.getElementById("game-title").textContent = bot.name;
      document.getElementById("active-bot-meta").textContent = bot.role + " · " + bot.awareness;
      document.getElementById("active-scenario-icon").textContent = scenario.icon;
      document.getElementById("active-scenario-title").textContent = scenario.title;
      document.getElementById("active-scenario-description").textContent = scenario.description;
      chatLog.replaceChildren();
      addMessage("bot", bot.name, scenario.opening);
      textarea.value = "";
      charCount.textContent = "0 / 400";
      inputError.hidden = true;
      updateProgress();
      setup.hidden = true;
      results.hidden = true;
      game.hidden = false;
      textarea.focus();
    }

    function renderTacticDebrief(labels) {
      const container = document.getElementById("tactic-explanations");
      container.replaceChildren();
      if (!labels.length) {
        const p = document.createElement("p");
        p.className = "no-signals";
        p.textContent = "The demo detector did not flag any of its listed keywords. This does not prove that a message is safe. Review the general safety reminders and verify independently.";
        container.appendChild(p);
        return;
      }
      labels.forEach(item => {
        const card = document.createElement("article");
        card.className = "tactic-explanation";
        const title = document.createElement("h4");
        title.textContent = item.label;
        const description = document.createElement("p");
        description.textContent = item.description;
        const action = document.createElement("p");
        action.className = "tactic-safe-action";
        action.textContent = "Safer response: " + item.safeAction;
        card.append(title, description, action);
        container.appendChild(card);
      });
    }

    function finishGame(completedAllTurns) {
      if (!state) return;
      const labels = Array.from(state.allTactics.values());
      document.getElementById("messages-count").textContent = String(state.turns.length);
      document.getElementById("tactics-count").textContent = String(labels.length);
      document.getElementById("xp-earned").textContent = completedAllTurns ? "10" : "0";
      document.getElementById("results-summary").textContent = state.turns.length
        ? "You completed " + state.turns.length + " turn" + (state.turns.length === 1 ? "" : "s") + " with " + BOTS[state.botKey].name + ". Review the possible signals and safe responses below."
        : "You ended the simulation before sending a message. You can try again whenever you're ready.";

      const container = document.getElementById("detected-tactics");
      container.replaceChildren();
      if (!labels.length) {
        const p = document.createElement("p");
        p.className = "no-signals";
        p.textContent = "No obvious signals were flagged by the demo detector. This does not mean the message is safe.";
        container.appendChild(p);
      } else {
        labels.forEach(item => {
          const tag = document.createElement("span");
          tag.className = "tactic-tag";
          tag.textContent = item.label;
          container.appendChild(tag);
        });
      }
      renderTacticDebrief(labels);
      document.getElementById("bot-decision").textContent =
        BOTS[state.botKey].name + " paused and chose to verify independently. This is a fixed safe simulation response, not a prediction of how a real person would react.";
      game.hidden = true;
      results.hidden = false;
      results.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    startButton.addEventListener("click", startGame);
    endButton.addEventListener("click", () => finishGame(false));
    playAgain.addEventListener("click", () => {
      state = null;
      results.hidden = true;
      game.hidden = true;
      setup.hidden = false;
      setup.scrollIntoView({ behavior: "smooth", block: "start" });
    });

    textarea.addEventListener("input", () => {
      charCount.textContent = textarea.value.length + " / 400";
      if (!inputError.hidden) inputError.hidden = true;
    });

    form.addEventListener("submit", event => {
      event.preventDefault();
      if (!state) return;
      const message = textarea.value.trim();
      if (!message) {
        inputError.textContent = "Write a fictional message before sending.";
        inputError.hidden = false;
        textarea.focus();
        return;
      }
      if (message.length < 5) {
        inputError.textContent = "Please enter at least 5 characters for this simulation.";
        inputError.hidden = false;
        textarea.focus();
        return;
      }
      const sensitive = findSensitiveInput(message);
      if (sensitive) {
        inputError.textContent = sensitive.message;
        inputError.hidden = false;
        textarea.focus();
        return;
      }

      const bot = BOTS[state.botKey];
      const tactics = detectTactics(message);
      state.turns.push({ length: message.length, tacticKeys: tactics.map(t => t.key) });
      tactics.forEach(tactic => state.allTactics.set(tactic.key, tactic));
      addMessage("player", "You", message);
      addMessage("bot", bot.name, createBotReply(state.botKey, tactics));
      textarea.value = "";
      charCount.textContent = "0 / 400";
      inputError.hidden = true;
      updateProgress();

      if (state.turns.length >= MAX_TURNS) {
        finishGame(true);
      } else {
        roundLabel.textContent = "Turn " + (state.turns.length + 1) + " of " + MAX_TURNS;
        textarea.focus();
      }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
