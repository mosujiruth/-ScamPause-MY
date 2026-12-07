/* ScamPause Bot Arena - Fixed three-round safety game */

(function () {
  "use strict";

  // ==========================================
  // 1. SCAM TACTIC DETECTION
  // ==========================================

  const TACTIC_RULES = [
    {
      key: "urgency",
      label: "Urgency",
      description: "Pressure to act quickly or meet a deadline.",
      safeAction: "Pause. Verify the deadline and request through a separate official channel.",
      pattern: /\b(urgent|immediately|right now|within\s+\d+\s+(?:minutes?|hours?)|in\s+\d+\s+minutes?|today|tonight|asap|segera|sekarang|hari ini|malam ini)\b/i
    },
    {
      key: "fear",
      label: "Fear",
      description: "Threats of account loss, penalties or other negative consequences.",
      safeAction: "Do not follow the message's link or phone number. Contact the organisation independently.",
      pattern: /\b(blocked|suspended|arrest|legal action|fine|penalty|locked|discontinued|returned|cancelled|parcel is held|parcel held|disekat|digantung|ditahan|tindakan undang-undang|denda)\b/i
    },
    {
      key: "authority_impersonation",
      label: "Authority impersonation",
      description: "A sender claims to represent a bank, government body or delivery organisation.",
      safeAction: "Find the organisation's official contact details yourself and verify the claim.",
      pattern: /\b(bank|police|immigration|customs|government|officer|pegawai|polis|imigresen|kastam|kerajaan|pos\s*laju|courier|delivery service)\b/i
    },
    {
      key: "secrecy",
      label: "Secrecy",
      description: "A request discourages you from asking others or checking independently.",
      safeAction: "Speak to someone you trust. A legitimate request should allow reasonable checks.",
      pattern: /\b(don't tell|do not tell|keep this secret|confidential|secret|jangan beritahu|rahsia|jangan kongsi)\b/i
    },
    {
      key: "financial_pressure",
      label: "Financial pressure",
      description: "A request pushes you to pay, transfer money or provide a fee.",
      safeAction: "Do not pay until you have independently verified the person, organisation and reason for payment.",
      pattern: /\b(pay|payment|transfer|fee|deposit|registration fee|processing fee|rm\s?\d+|bayar|pindahan|yuran|deposit)\b/i
    },
    {
      key: "credential_request",
      label: "Credential request",
      description: "A message asks for an OTP, TAC, password, PIN or login information.",
      safeAction: "Never disclose OTPs, TACs, passwords or PINs. Contact the service provider through its official channel.",
      pattern: /\b(otp|tac|password|passcode|pin|login details|verification code|card details|kata laluan|kod pengesahan)\b/i
    },
    {
      key: "unrealistic_reward",
      label: "Unrealistic reward",
      description: "An unexpected prize, reward or unusually attractive benefit is used to attract a response.",
      safeAction: "Verify the promotion independently. Do not pay unexpected fees to claim a reward.",
      pattern: /\b(won|winner|prize|free gift|reward|selected|giveaway|menang|hadiah|ganjaran|terpilih|easy money|guaranteed income|high returns?)\b|earn\s+rm\s?\d+\s+per\s+day/i
    }
  ];

  // ==========================================
  // 2. FICTIONAL BOT CHARACTERS
  // ==========================================

  const BOTS = {
    aina: {
      name: "Aina",
      role: "University student",
      awareness: "Intermediate awareness",
      avatar: "A",
      avatarClass: "avatar-aina",

      flagged: "I noticed a possible {tactic} warning sign. I won't follow the request yet. I'll pause and verify it through an official channel first.",

      clear: "I can't confirm whether this is genuine from the message alone. I'll check the details independently before acting.",

      reactions: {
        excellent: "You're right. I can see the warning signs now: {tactics}. I'll follow your advice and verify the request independently.",
        good: "Good catch. I understand that something is suspicious. I'll take that safety step and check the request through an official channel.",
        partial: "I see part of the concern, but I'm still unsure. I'll slow down and check the details before replying.",
        unsure: "I'm still not sure what to do. I won't act on the message until I have checked it independently."
      }
    },

    amir: {
      name: "Amir",
      role: "Online shopper",
      awareness: "Beginner awareness",
      avatar: "A",
      avatarClass: "avatar-amir",

      flagged: "That sounds like a possible {tactic} warning sign. I won't pay or share details yet. I'll check with the courier or seller using contact details I find myself.",

      clear: "I'm not fully sure about this message. I'll check the sender and the request independently before doing anything.",

      reactions: {
        excellent: "Oh, I didn't notice all those warning signs: {tactics}. I'll stop and verify everything before I do anything.",
        good: "That makes sense. I'll take that safety step and check with the organisation directly.",
        partial: "I think I understand part of it now, but I need to be more careful. I'll pause before responding.",
        unsure: "I'm still confused, so I won't click, pay or share anything until I can check it safely."
      }
    },

    mei: {
      name: "Mei",
      role: "Part-time job seeker",
      awareness: "Advanced awareness",
      avatar: "M",
      avatarClass: "avatar-mei",

      flagged: "I noticed a possible {tactic} signal. I won't follow an unverified request, transfer money or disclose credentials. I'll use a trusted channel to verify it.",

      clear: "There isn't enough evidence here to confirm the claim. I'll verify the organisation and details using a trusted source.",

      reactions: {
        excellent: "Agreed. The warning signs include {tactics}. I'll avoid the requested action and verify the claim through an independent official channel.",
        good: "Good observation. I'll take that precaution and independently verify the sender and request.",
        partial: "That is a useful start, but I should identify the specific manipulation tactic and choose a matching protective action.",
        unsure: "There isn't enough information to trust this request. I'll avoid acting until I can verify it independently."
      }
    }
  };

  // ==========================================
  // 3. SCENARIOS
  // ==========================================

  const SCENARIOS = {

    job: {
      title: "Part-time job offer",
      icon: "💼",
      description: "A fictional recruiter has contacted the character about a job.",

      opening: "I received a message about a part-time opportunity. Let's review it together. Can you identify the warning signs and tell me what I should do?",

      turns: [
        {
          message: "A recruiter says: 'Earn RM300 per day by liking videos. Pay a RM50 registration fee today to secure your place. Keep this opportunity secret until your place is confirmed.' What warning signs do you notice, and what should I do?"
        },
        {
          message: "The recruiter now says I must transfer the deposit immediately before an interview. They refuse to provide a company name or written job description. What would you advise?"
        },
        {
          message: "The recruiter now asks for my bank login password and OTP to set up my salary payments. Should I provide these details?"
        }
      ]
    },

    parcel: {
      title: "Parcel notification",
      icon: "📦",
      description: "A fictional delivery notice asks the character to take action.",

      opening: "I received a delivery notification saying there is a problem with my parcel. Can you help me check whether it is safe?",

      turns: [
        {
          message: "Pos Laju notice: Your parcel is held. Pay a RM3.50 redelivery fee immediately or it will be returned. What warning signs do you notice?"
        },
        {
          message: "The message asks me to open a shortened link and enter my card details and OTP to release the parcel. What should I do?"
        },
        {
          message: "The sender says not to contact the courier branch and insists I must pay using the method in the message. How should I respond?"
        }
      ]
    },

    prize: {
      title: "Prize notification",
      icon: "🎁",
      description: "A fictional message claims the character has been selected for a prize.",

      opening: "Someone sent me a message claiming I have been selected for a prize. Can you help me identify whether anything looks suspicious?",

      turns: [
        {
          message: "Congratulations! You have been selected to receive a RM5,000 prize. Pay an RM80 processing fee within 10 minutes to claim it. What warning signs do you see?"
        },
        {
          message: "The sender says the reward is guaranteed, but I must send my OTP and password to confirm my identity. What should I do?"
        },
        {
          message: "They warn that my prize will be cancelled today if I ask anyone for advice. They tell me to keep this confidential. How should I respond?"
        }
      ]
    }
  };

  // ==========================================
  // 4. PLAYER ANSWER DETECTION
  // ==========================================

  const ANSWER_TACTICS = {
    urgency: /\b(urgency|urgent|rushed|rush(?:ing)?|countdown|deadline|pressure|immediately|segera|tergesa|terburu-buru)\b/i,

    fear: /\b(fear|scare(?:d)?|threat|threatening|blocked|suspended|arrest|penalty|fine|intimidat(?:e|ion)|takut|ugut|ancaman)\b/i,

    authority_impersonation: /\b(authority|impersonation|impersonat(?:e|ing|ion)|pretend(?:ing)? to be|fake bank|fake courier|pos laju|police|government|pegawai palsu|menyamar)\b/i,

    secrecy: /\b(secrecy|secret|confidential|don't tell|do not tell|keep it private|jangan beritahu|rahsia)\b/i,

    financial_pressure: /\b(financial pressure|payment pressure|registration fee|processing fee|upfront fee|deposit|fee|money request|asking for money|request(?:ing)? payment|financial scam|bayaran|yuran|wang)\b/i,

    credential_request: /\b(credential|otp|tac|password|passcode|pin|login details|verification code|kata laluan|kod pengesahan|maklumat log masuk)\b/i,

    unrealistic_reward: /\b(unrealistic reward|prize|reward|giveaway|easy money|guaranteed income|too good to be true|hadiah|ganjaran|menang)\b/i
  };

  const SAFE_ACTIONS = {
    verify: /\b(verify|check|confirm|independently|official app|official website|official site|official channel|official contact|contact directly|contact the organisation|contact the company|call the official|official number|semak|sahkan|laman rasmi|aplikasi rasmi|hubungi|saluran rasmi)\b/i,

    pause: /\b(pause|wait|don't rush|do not rush|take time|slow down|ignore the countdown|jangan tergesa|berhenti|tunggu|berhati-hati)\b/i,

    noPay: /\b(don't pay|do not pay|never pay|no payment|refuse to pay|avoid paying|not pay|don't transfer|do not transfer|never transfer|don't send money|do not send money|jangan bayar|tidak bayar|elak bayar|jangan transfer|jangan hantar wang)\b/i,

    protectCredentials: /\b(never share|don't share|do not share|never give|don't provide|do not provide|never provide|don't disclose|do not disclose|never disclose|don't reveal|do not reveal|keep (?:my|your|the) (?:otp|tac|password|pin|login details) private|keep (?:it|them) private|jangan kongsi|jangan berikan|jangan dedahkan)\b/i,

    avoidLink: /\b(don't click|do not click|never click|avoid the link|don't open the link|do not open the link|jangan klik|jangan buka pautan)\b/i,

    trusted: /\b(trusted|someone i trust|ask a friend|ask my family|ask someone|independent person|talk to someone|minta nasihat|orang yang dipercayai|tanya keluarga|tanya rakan)\b/i
  };

  function evaluateResponse(answer, tactics) {

    const text = String(answer || "");
    const detectedTactics = Array.isArray(tactics) ? tactics : [];

    const identified = detectedTactics.some(tactic => {
      const rule = ANSWER_TACTICS[tactic.key];
      return !!rule && rule.test(text);
    }) || /\b(scam|suspicious|red flag|warning sign|fake|not genuine|penipuan|mencurigakan|tanda amaran|cubaan penipuan)\b/i.test(text);

    const actions = Object.entries(SAFE_ACTIONS)
      .filter(([, pattern]) => pattern.test(text))
      .map(([key]) => key);

    const hasSafeAction = actions.length > 0;

    const relevantAction = detectedTactics.some(tactic => {

      switch (tactic.key) {

        case "urgency":
        case "fear":
          return ["pause", "verify", "avoidLink"].some(action => actions.includes(action));

        case "authority_impersonation":
          return ["verify", "avoidLink"].some(action => actions.includes(action));

        case "secrecy":
          return ["trusted", "verify"].some(action => actions.includes(action));

        case "financial_pressure":
        case "unrealistic_reward":
          return ["noPay", "verify"].some(action => actions.includes(action));

        case "credential_request":
          return ["protectCredentials", "avoidLink"].some(action => actions.includes(action));

        default:
          return false;
      }
    });

    const points =
      (identified ? 1 : 0) +
      (hasSafeAction ? 1 : 0) +
      (relevantAction ? 1 : 0);

    return {
      points,
      identified,
      hasSafeAction,
      relevantAction,
      actions
    };
  }

  // ==========================================
  // 5. CHARACTER RESPONSE ENGINE
  // ==========================================

  /*
   * Backward-compatible reply function.
   *
   * Supported calls:
   * createBotReply("mei", tactics)
   * createBotReply("mei", tactics, evaluation)
   * createBotReply(tactics, evaluation)
   */

  function createBotReply(
    botKeyOrTactics,
    tacticsOrEvaluation,
    evaluationArgument
  ) {

    let botKey = "aina";
    let tactics = [];
    let evaluation = null;

    if (typeof botKeyOrTactics === "string") {

      botKey = botKeyOrTactics;

      tactics = Array.isArray(tacticsOrEvaluation)
        ? tacticsOrEvaluation
        : [];

      evaluation = evaluationArgument || null;

    } else {

      tactics = Array.isArray(botKeyOrTactics)
        ? botKeyOrTactics
        : [];

      evaluation = tacticsOrEvaluation || null;
    }

    const bot = BOTS[botKey] || BOTS.aina;

    if (!tactics.length) {
      return bot.clear;
    }

    if (
      evaluation &&
      Number.isFinite(Number(evaluation.points))
    ) {

      const points = Math.max(
        0,
        Math.min(3, Number(evaluation.points))
      );

      const reactionKey =
        points === 3 ? "excellent" :
        points === 2 ? "good" :
        points === 1 ? "partial" : "unsure";

      const names = tactics.map(tactic =>
        String(
          tactic.label ||
          tactic.key ||
          "warning sign"
        ).toLowerCase()
      );

      return bot.reactions[reactionKey].replace(
        "{tactics}",
        names.join(", ")
      );
    }

    const firstLabel = String(
      tactics[0].label ||
      tactics[0].key ||
      "warning sign"
    ).toLowerCase();

    return bot.flagged.replace("{tactic}", firstLabel);
  }

  // ==========================================
  // 6. INPUT PRIVACY PROTECTION
  // ==========================================

  const SENSITIVE_INPUT_RULES = [

    {
      key: "email",
      pattern: /\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b/i,
      message: "Please remove email addresses. Use fictional, non-contact details only."
    },

    {
      key: "url",
      pattern: /(?:https?:\/\/|www\.)\S+|\b[a-z0-9][a-z0-9.-]*\.(?:com|net|org|my|co|io)\b/i,
      message: "Please do not enter real links or website addresses. Keep the scenario fictional."
    },

    {
      key: "number",
      pattern: /(?:\d[ -]?){10,19}/,
      message: "Please remove long number sequences. Never enter real phone, identity, card or account numbers."
    },

    {
      key: "credential",
      pattern: /\b(?:otp|tac|pin|verification code)\s*(?:is|:|=)\s*\d{4,8}\b|\b(?:password|passcode)\s*(?:is|:|=)\s*[^\s,;]{6,}/i,
      message: "Please remove actual OTPs, TACs, PINs, passwords or passcodes. Use fictional placeholders only."
    }
  ];

  function findSensitiveInput(message) {

    const text = String(message || "");

    return SENSITIVE_INPUT_RULES.find(
      rule => rule.pattern.test(text)
    ) || null;
  }

  // ==========================================
  // 7. DETECT TACTICS AND EXTRACT EVIDENCE
  // ==========================================

  function detectTactics(message) {

    const text = String(message || "");

    return TACTIC_RULES
      .map(rule => {

        const match = text.match(rule.pattern);

        if (!match) return null;

        return {
          key: rule.key,
          label: rule.label,
          description: rule.description,
          safeAction: rule.safeAction,
          evidence: [match[0]]
        };
      })
      .filter(Boolean);
  }

  // ==========================================
  // 8. PUBLIC DEMO ADAPTER
  // ==========================================

  window.BotArenaDemo = {
    detectTactics,
    createBotReply,
    findSensitiveInput,
    evaluateResponse,
    bots: BOTS,
    scenarios: SCENARIOS,
    tacticRules: TACTIC_RULES
  };

  // ==========================================
  // 9. GAME INITIALISATION
  // ==========================================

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

    const requiredIds = [
      "game-screen",
      "results-screen",
      "start-game",
      "end-game",
      "message-form",
      "player-message",
      "char-count",
      "input-error",
      "chat-log",
      "progress-fill",
      "round-label",
      "play-again",
      "active-bot-avatar",
      "game-title",
      "active-bot-meta",
      "active-scenario-icon",
      "active-scenario-title",
      "active-scenario-description",
      "messages-count",
      "tactics-count",
      "xp-earned",
      "results-summary",
      "detected-tactics",
      "tactic-explanations",
      "bot-decision"
    ];

    if (
      requiredIds.some(
        id => !document.getElementById(id)
      )
    ) {
      console.error(
        "Bot Arena could not initialise because required page elements are missing."
      );
      return;
    }

    const MAX_TURNS = 3;

    let state = null;

    // ------------------------------------------
    // SELECTED OPTIONS
    // ------------------------------------------

    function selectedValue(name) {

      const checked = document.querySelector(
        'input[name="' + name + '"]:checked'
      );

      return checked ? checked.value : "";
    }

    function refreshSelectedCards() {

      document.querySelectorAll(".bot-option").forEach(card => {

        const input = card.querySelector("input");

        card.classList.toggle(
          "selected",
          !!input && input.checked
        );
      });

      document.querySelectorAll(".scenario-option").forEach(card => {

        const input = card.querySelector("input");

        card.classList.toggle(
          "selected",
          !!input && input.checked
        );
      });
    }

    document.querySelectorAll(
      'input[name="bot"], input[name="scenario"]'
    ).forEach(input => {

      input.addEventListener(
        "change",
        refreshSelectedCards
      );
    });

    // ------------------------------------------
    // CHAT MESSAGE DISPLAY
    // ------------------------------------------

    function addMessage(kind, sender, message) {

      const row = document.createElement("div");

      row.className =
        "chat-message " +
        (kind === "player"
          ? "player-message"
          : "bot-message");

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
      bubble.textContent = String(message || "");

      wrap.append(name, bubble);
      row.append(avatar, wrap);

      chatLog.appendChild(row);

      chatLog.scrollTop = chatLog.scrollHeight;
    }

    // ------------------------------------------
    // PROGRESS BAR
    // ------------------------------------------

    function updateProgress() {

      const current = state
        ? state.turns.length
        : 0;

      roundLabel.textContent =
        "Turn " +
        Math.min(current + 1, MAX_TURNS) +
        " of " +
        MAX_TURNS;

      progressFill.style.width =
        Math.round((current / MAX_TURNS) * 100) + "%";
    }

    // ------------------------------------------
    // RECORD DETECTED TACTICS
    // ------------------------------------------

    function recordTactics(tactics) {

      tactics.forEach(tactic => {

        const existing = state.allTactics.get(tactic.key);

        if (!existing) {

          state.allTactics.set(tactic.key, {
            ...tactic,
            evidence: [...tactic.evidence]
          });

        } else {

          tactic.evidence.forEach(phrase => {

            if (!existing.evidence.includes(phrase)) {
              existing.evidence.push(phrase);
            }

          });
        }
      });
    }

    // ------------------------------------------
    // SHOW NEXT SCENARIO TURN
    // ------------------------------------------

    function showScenarioTurn(index, previousReply = "") {

      const scenario = SCENARIOS[state.scenarioKey];
      const bot = BOTS[state.botKey];

      const turn = scenario && Array.isArray(scenario.turns)
        ? scenario.turns[index]
        : null;

      if (!turn) return;

      const tactics = detectTactics(turn.message);

      // Only analyse fictional scam messages.
      recordTactics(tactics);

      // Keep the previous reply and next prompt
      // inside ONE bot bubble.

      const combinedMessage = previousReply
        ? previousReply +
          "\n\nA new message arrives:\n" +
          turn.message
        : scenario.opening +
          "\n\n" +
          turn.message;

      addMessage(
        "bot",
        bot.name,
        combinedMessage
      );
    }

    // ==========================================
    // 10. START GAME
    // ==========================================

    function startGame() {

      const requestedBotKey =
        selectedValue("bot") || "aina";

      const requestedScenarioKey =
        selectedValue("scenario") || "job";

      const botKey =
        Object.prototype.hasOwnProperty.call(
          BOTS,
          requestedBotKey
        )
          ? requestedBotKey
          : "aina";

      const scenarioKey =
        Object.prototype.hasOwnProperty.call(
          SCENARIOS,
          requestedScenarioKey
        )
          ? requestedScenarioKey
          : "job";

      const bot = BOTS[botKey];
      const scenario = SCENARIOS[scenarioKey];

      state = {
        botKey,
        scenarioKey,
        turns: [],
        allTactics: new Map(),
        finished: false
      };

      document.getElementById(
        "active-bot-avatar"
      ).textContent = bot.avatar;

      document.getElementById(
        "active-bot-avatar"
      ).className =
        "bot-avatar " + bot.avatarClass;

      document.getElementById(
        "game-title"
      ).textContent = bot.name;

      document.getElementById(
        "active-bot-meta"
      ).textContent =
        bot.role + " · " + bot.awareness;

      document.getElementById(
        "active-scenario-icon"
      ).textContent = scenario.icon;

      document.getElementById(
        "active-scenario-title"
      ).textContent = scenario.title;

      document.getElementById(
        "active-scenario-description"
      ).textContent = scenario.description;

      chatLog.replaceChildren();

      // Opening and first scenario appear in ONE bubble.
      showScenarioTurn(0);

      textarea.value = "";
      charCount.textContent = "0 / 400";

      inputError.hidden = true;

      updateProgress();

      setup.hidden = true;
      results.hidden = true;
      game.hidden = false;

      textarea.focus();
    }

    // ==========================================
    // 11. RESULTS AND TACTIC EXPLANATIONS
    // ==========================================

    function renderTacticDebrief(labels) {

      const container = document.getElementById(
        "tactic-explanations"
      );

      container.replaceChildren();

      if (!labels.length) {

        const p = document.createElement("p");

        p.className = "no-signals";

        p.textContent =
          "The demo detector did not flag any of its listed keywords. This does not prove that a message is safe. Review the general safety reminders and verify independently.";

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

        const evidence = document.createElement("p");

        evidence.className = "tactic-evidence";

        evidence.textContent =
          "Example evidence in the fictional message: " +
          item.evidence.map(
            e => '"' + e + '"'
          ).join(", ");

        const action = document.createElement("p");

        action.className = "tactic-safe-action";

        action.textContent =
          "Safer response: " + item.safeAction;

        card.append(
          title,
          description,
          evidence,
          action
        );

        container.appendChild(card);
      });
    }

    // ------------------------------------------
    // FINISH GAME
    // ------------------------------------------

    function finishGame(completedAllTurns) {

      if (!state || state.finished) return;

      state.finished = true;

      const labels = Array.from(
        state.allTactics.values()
      );

      const answerPoints = state.turns.reduce(
        (total, turn) => total + turn.points,
        0
      );

      // Maximum 3 points per turn.
      // Completion bonus: 1 point.
      // Maximum XP: 10.

      const xp = Math.min(
        10,
        answerPoints + (completedAllTurns ? 1 : 0)
      );

      document.getElementById(
        "messages-count"
      ).textContent =
        String(state.turns.length);

      document.getElementById(
        "tactics-count"
      ).textContent =
        String(labels.length);

      document.getElementById(
        "xp-earned"
      ).textContent =
        String(xp);

      document.getElementById(
        "results-summary"
      ).textContent =
        state.turns.length === 0
          ? "You ended the simulation before submitting an answer. You earned 0/10 XP. You can try again whenever you're ready."
          : "You completed " +
            state.turns.length +
            " of " +
            MAX_TURNS +
            " turns with " +
            BOTS[state.botKey].name +
            " and earned " +
            xp +
            "/10 learning XP. Review the warning signs and safer actions below.";

      // ----------------------------------------
      // DETECTED TACTICS
      // ----------------------------------------

      const container = document.getElementById(
        "detected-tactics"
      );

      container.replaceChildren();

      if (!labels.length) {

        const p = document.createElement("p");

        p.className = "no-signals";

        p.textContent =
          "No obvious signals were flagged by the demo detector. This does not mean the fictional message is safe.";

        container.appendChild(p);

      } else {

        labels.forEach(item => {

          const tag = document.createElement("span");

          tag.className = "tactic-tag";
          tag.textContent = item.label;

          container.appendChild(tag);
        });
      }

      // Show tactic explanations and safe actions.
      renderTacticDebrief(labels);

      document.getElementById(
        "bot-decision"
      ).textContent =
        "Your responses earned " +
        xp +
        "/10 learning XP. The game checks for tactic recognition, protective actions and whether the action matches the warning signs. " +
        "This is a local keyword-based learning exercise, not a live AI model or a prediction of real-world behaviour.";

      game.hidden = true;
      results.hidden = false;

      results.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    }

    // ==========================================
    // 12. BUTTON EVENTS
    // ==========================================

    startButton.addEventListener(
      "click",
      startGame
    );

    endButton.addEventListener("click", () => {
      finishGame(false);
    });

    playAgain.addEventListener("click", () => {

      state = null;

      results.hidden = true;
      game.hidden = true;
      setup.hidden = false;

      setup.scrollIntoView({
        behavior: "smooth",
        block: "start"
      });
    });

    // ==========================================
    // 13. INPUT CHARACTER COUNTER
    // ==========================================

    textarea.addEventListener("input", () => {

      if (textarea.value.length > 400) {
        textarea.value = textarea.value.slice(0, 400);
      }

      charCount.textContent =
        textarea.value.length + " / 400";

      if (!inputError.hidden) {
        inputError.hidden = true;
      }
    });

    // ==========================================
    // 14. MAIN CONVERSATION ENGINE
    // ==========================================

    form.addEventListener("submit", event => {

      event.preventDefault();

      if (!state || state.finished) return;

      const message = textarea.value.trim();

      // ----------------------------------------
      // VALIDATION
      // ----------------------------------------

      if (!message) {

        inputError.textContent =
          "Write your advice before sending.";

        inputError.hidden = false;
        textarea.focus();

        return;
      }

      if (message.length < 5) {

        inputError.textContent =
          "Please enter at least 5 characters.";

        inputError.hidden = false;
        textarea.focus();

        return;
      }

      if (message.length > 400) {

        inputError.textContent =
          "Please keep your response within 400 characters.";

        inputError.hidden = false;
        textarea.focus();

        return;
      }

      // ----------------------------------------
      // PRIVACY PROTECTION
      // ----------------------------------------

      const sensitive = findSensitiveInput(message);

      if (sensitive) {

        inputError.textContent =
          sensitive.message;

        inputError.hidden = false;
        textarea.focus();

        return;
      }

      // ----------------------------------------
      // GET CURRENT SCENARIO
      // ----------------------------------------

      const scenario = SCENARIOS[state.scenarioKey];

      const currentIndex = state.turns.length;

      const currentPrompt =
        scenario.turns[currentIndex];

      if (!currentPrompt) return;

      // ----------------------------------------
      // DETECT FICTIONAL MESSAGE TACTICS
      // ----------------------------------------

      const tactics = detectTactics(
        currentPrompt.message
      );

      // ----------------------------------------
      // EVALUATE PLAYER RESPONSE
      // ----------------------------------------

      const evaluation = evaluateResponse(
        message,
        tactics
      );

      state.turns.push({
        points: evaluation.points,
        identified: evaluation.identified,
        hasSafeAction: evaluation.hasSafeAction,
        relevantAction: evaluation.relevantAction,
        tacticKeys: tactics.map(t => t.key)
      });

      // ----------------------------------------
      // DISPLAY PLAYER MESSAGE
      // ----------------------------------------

      addMessage(
        "player",
        "You",
        message
      );

      // ----------------------------------------
      // GENERATE CHARACTER RESPONSE
      // ----------------------------------------

      const reply = createBotReply(
        state.botKey,
        tactics,
        evaluation
      );

      // ----------------------------------------
      // RESET INPUT
      // ----------------------------------------

      textarea.value = "";

      charCount.textContent = "0 / 400";

      inputError.hidden = true;

      updateProgress();

      // ----------------------------------------
      // NEXT TURN OR FINISH
      // ----------------------------------------

      if (state.turns.length >= MAX_TURNS) {

        // Final character response.
        addMessage(
          "bot",
          BOTS[state.botKey].name,
          reply
        );

        finishGame(true);

      } else {

        // Combine previous response and next scenario.
        // This prevents duplicate consecutive bot messages.

        showScenarioTurn(
          state.turns.length,
          reply
        );

        roundLabel.textContent =
          "Turn " +
          (state.turns.length + 1) +
          " of " +
          MAX_TURNS;

        textarea.focus();
      }
    });
  }

  // ==========================================
  // 15. DOCUMENT READY
  // ==========================================

  if (document.readyState === "loading") {

    document.addEventListener(
      "DOMContentLoaded",
      init
    );

  } else {

    init();
  }
})();