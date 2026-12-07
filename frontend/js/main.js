window.SP = {
  TACTICS: [
    { key: "urgency", label: "Urgency", short: "Urgency", hint: "Pushes you to act before you think" },
    { key: "fear", label: "Fear", short: "Fear", hint: "Threatens loss, arrest or a blocked account" },
    { key: "authority_impersonation", label: "Authority impersonation", short: "Authority", hint: "Pretends to be a bank, police or courier" },
    { key: "secrecy", label: "Secrecy", short: "Secrecy", hint: "Asks you not to tell anyone" },
    { key: "financial_pressure", label: "Financial pressure", short: "Payment", hint: "Pushes you to pay or transfer money" },
    { key: "credential_request", label: "Credential requests", short: "Credentials", hint: "Asks for an OTP, password or ID details" },
    { key: "unrealistic_reward", label: "Unrealistic rewards", short: "Rewards", hint: "Promises easy money or prizes" }
  ],
  LEVELS: {
    LOW_CONCERN: { label: "Low concern", cls: "low" },
    NEEDS_VERIFICATION: { label: "Needs verification", cls: "mid" },
    HIGH_CONCERN: { label: "High concern", cls: "high" }
  },
  norm(t) {
    t = String(t || "").toLowerCase().trim().replace(/[\s-]+/g, "_");
    if (t.startsWith("authority")) return "authority_impersonation";
    if (t.startsWith("financial")) return "financial_pressure";
    if (t.startsWith("credential")) return "credential_request";
    if (t.startsWith("reward") || t.startsWith("unrealistic")) return "unrealistic_reward";
    return t;
  },
  esc(s) {
    return String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  },
  // Finds every occurrence of each evidence phrase (case-insensitive, flexible whitespace).
  // found = { tactic_key: [evidence, ...] }  ->  { html, missing: [evidence not found in text] }
  highlight(text, found) {
    const rs = [], missing = [];
    for (const [k, evs] of Object.entries(found)) for (const e of evs) {
      const t = String(e || "").trim();
      if (!t) continue;
      const re = new RegExp(t.replace(/[.*+?^${}()|[\]\\]/g, "\\$&").replace(/\s+/g, "\\s+"), "gi");
      let m, hit = false;
      while ((m = re.exec(text))) { rs.push({ s: m.index, e: m.index + m[0].length, k }); hit = true; if (!m[0].length) re.lastIndex++; }
      if (!hit) missing.push(t);
    }
    const cuts = [...new Set([0, text.length, ...rs.flatMap(r => [r.s, r.e])])].sort((a, b) => a - b);
    let html = "";
    for (let i = 0; i < cuts.length - 1; i++) {
      const a = cuts[i], b = cuts[i + 1], seg = SP.esc(text.slice(a, b));
      const ks = [...new Set(rs.filter(r => r.s <= a && r.e >= b).map(r => r.k))];
      html += ks.length ? '<mark data-t="' + ks.join(" ") + '">' + seg + "</mark>" : seg;
    }
    return { html, missing };
  },
  // Temporary storage: this tab only (sessionStorage), expires after 15 minutes, can be cleared any time.
  store: {
    KEY: "sp_session", TTL: 15 * 60 * 1000,
    save(message, result, masked) {
      try { sessionStorage.setItem(this.KEY, JSON.stringify({ t: Date.now(), message, result, masked: !!masked })); return true; } catch (e) { return false; }
    },
    load() {
      try {
        const s = JSON.parse(sessionStorage.getItem(this.KEY));
        if (!s || Date.now() - s.t > this.TTL) { this.clear(); return null; }
        return s;
      } catch (e) { return null; }
    },
    clear() { try { [this.KEY, "sp_message", "sp_result"].forEach(k => sessionStorage.removeItem(k)); } catch (e) {} }
  },
  // For Division 3: run fn({result, message, level, tactics, masked}) as soon as results are on screen.
  onResult(fn) {
    if (SP.ready) fn(SP.ready); else window.addEventListener("scampause:result", e => fn(e.detail));
  },
  // Uses the API's concern_level; falls back to score bands (0-2.9 / 3-5.9 / 6-10)
  levelOf(r) {
    if (SP.LEVELS[r.concern_level]) return SP.LEVELS[r.concern_level];
    const s = Number(r.score) || 0;
    return s < 3 ? SP.LEVELS.LOW_CONCERN : s < 6 ? SP.LEVELS.NEEDS_VERIFICATION : SP.LEVELS.HIGH_CONCERN;
  }
};


document.addEventListener("DOMContentLoaded", () => {
  const btn = document.querySelector(".menu-btn");
  const nav = document.querySelector("nav.main");

  if (btn && nav) {
    btn.addEventListener("click", () => {
      btn.setAttribute("aria-expanded", nav.classList.toggle("open"));
    });
  }

  const here = location.pathname.split("/").pop() || "index.html";

  document.querySelectorAll("nav.main a").forEach(a => {
    if (a.getAttribute("href") === here) {
      a.setAttribute("aria-current", "page");
    }
  });

  // Preserve real backend settings across page navigation
  const current = new URLSearchParams(location.search);

  if (current.get("mock") === "0") {
    function preserveBackendParams(link) {
      const raw = link.getAttribute("href");

      if (!raw || raw.startsWith("#")) return;

      const target = new URL(raw, location.href);

      if (target.origin !== location.origin ||
          !target.pathname.endsWith(".html")) return;

      target.searchParams.set("mock", "0");

      const api = current.get("api");
      if (api) {
        target.searchParams.set("api", api);
      }

      link.href = target.pathname + target.search + target.hash;
    }

    document.querySelectorAll("a[href]").forEach(preserveBackendParams);

    // Also handle links generated dynamically by JavaScript
    document.addEventListener("click", event => {
      const link = event.target.closest("a[href]");
      if (link) preserveBackendParams(link);
    });
  }
});
