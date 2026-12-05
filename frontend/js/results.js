(function () {
  const { TACTICS, norm, esc, levelOf, highlight, store } = window.SP;
  const $ = id => document.getElementById(id);
  const s = store.load();
  if (!s || !s.result) { $("empty").hidden = false; return; }
  const r = s.result, message = s.message || "";
  $("results").hidden = false;
  document.querySelectorAll("[data-demo]").forEach(el => el.hidden = !API_CONFIG.USE_MOCK);
  $("again").addEventListener("click", () => store.clear());
  $("clear").addEventListener("click", () => { store.clear(); location.reload(); });

  const level = levelOf(r), map = r.pressure_map || [], inds = r.indicators || [];
  $("results").classList.add(level.cls);
  $("score").textContent = Number(r.score || 0);
  $("level").textContent = level.label;
  $("pred").textContent = r.message_prediction === "spam_or_suspicious_like"
    ? "This message looks similar to known scam or spam messages."
    : "This message looks similar to normal messages, but check anything that involves money or personal details.";

  // Detected tactics -> evidence phrases
  const found = {};
  const add = (k, e) => { k = norm(k); found[k] = found[k] || []; if (e && !found[k].includes(e)) found[k].push(e); };
  map.forEach(m => add(m.tactic, m.evidence));
  inds.forEach(i => add(i.type, i.evidence));
  const known = TACTICS.filter(t => found[t.key]).length;
  const extra = Object.keys(found).filter(k => !TACTICS.some(t => t.key === k));
  $("meter").innerHTML = TACTICS.map((t, i) => '<i class="' + (i < known ? "on" : "") + '"></i>').join("");
  $("meterText").textContent = known + " of 7 pressure tactics detected";

  // Message with highlighted evidence
  const box = $("msgBox");
  if (message) {
    const h = highlight(message, found);
    box.innerHTML = h.html;
    if (h.missing.length) { const n = $("notFound"); n.hidden = false; n.textContent = "Some evidence couldn’t be located in your text: " + h.missing.map(x => "“" + x + "”").join(", ") + "."; }
    if (s.masked) $("maskedNote").hidden = false;
  } else $("msgPanel").hidden = true;

  $("actions").innerHTML = (r.recommended_actions || []).map(a => "<li>" + esc(a) + "</li>").join("");
  $("indicators").innerHTML = inds.length
    ? inds.map(i => { const t = TACTICS.find(x => x.key === norm(i.type)); return "<li><strong>" + esc(t ? t.label : i.type) + "</strong>: “" + esc(i.evidence) + "”. " + esc(i.explanation || "") + "</li>"; }).join("")
    : "<li>No pressure tactics were detected. That doesn’t prove the message is safe, so still verify the sender if money or personal details are involved.</li>";

  // Scam Pressure Map: ring of 7 segments, detected ones thick and coloured by concern level
  const cx = 240, cy = 200, R = 100, seg = 360 / 7, gap = 7;
  const pt = (a, rad) => { const t = a * Math.PI / 180; return [cx + rad * Math.sin(t), cy - rad * Math.cos(t)]; };
  let svg = "";
  TACTICS.forEach((t, i) => {
    const a0 = i * seg + gap / 2, a1 = (i + 1) * seg - gap / 2, on = !!found[t.key];
    const [x0, y0] = pt(a0, R), [x1, y1] = pt(a1, R), [lx, ly] = pt((a0 + a1) / 2, R + 44);
    const anchor = lx > cx + 20 ? "start" : lx < cx - 20 ? "end" : "middle";
    svg += '<g class="seg' + (on ? " on" : "") + '" data-k="' + t.key + '"' + (on ? ' tabindex="0" role="button"' : ' role="img"') +
      ' aria-label="' + t.label + ": " + (on ? "detected, " + found[t.key].length + " phrase(s)" : "not seen") + '">' +
      '<path d="M' + x0.toFixed(1) + " " + y0.toFixed(1) + "A" + R + " " + R + " 0 0 1 " + x1.toFixed(1) + " " + y1.toFixed(1) + '"/>' +
      '<text class="ring-l" x="' + lx.toFixed(1) + '" y="' + ly.toFixed(1) + '" text-anchor="' + anchor + '" dominant-baseline="middle">' + t.short + "</text></g>";
  });
  svg += '<text class="ring-n" x="240" y="205" text-anchor="middle">' + known + '</text><text class="ring-s" x="240" y="232" text-anchor="middle">of 7 tactics</text>';
  $("ring").innerHTML = svg;

  const tile = (key, label, hint, ev) => '<div class="tile ' + (ev ? "on" : "off") + '" data-k="' + key + '"' + (ev ? ' tabindex="0"' : "") + "><h3>" + esc(label) + '</h3><p class="st">' +
    (ev ? "Detected" : "Not seen") + " · " + esc(hint) + "</p>" + (ev ? ev.map(e => '<span class="chip">' + esc(e) + "</span>").join("") : "") + "</div>";
  $("tactics").innerHTML = TACTICS.map(t => tile(t.key, t.label, t.hint, found[t.key])).join("") +
    extra.map(k => tile(k, k.replace(/_/g, " "), "Other tactic reported by the server", found[k])).join("");

  // Selecting a tactic spotlights its phrases in the message
  let pin = null;
  function sel(k) {
    document.querySelectorAll("[data-k]").forEach(el => el.classList.toggle("sel", el.dataset.k === k));
    box.classList.toggle("focus", !!k);
    box.querySelectorAll("mark").forEach(m => m.classList.toggle("on", !!k && m.dataset.t.split(" ").includes(k)));
  }
  document.querySelectorAll(".seg.on,.tile.on").forEach(el => {
    const k = el.dataset.k;
    el.addEventListener("mouseenter", () => sel(k)); el.addEventListener("mouseleave", () => sel(pin));
    el.addEventListener("focus", () => sel(k)); el.addEventListener("blur", () => sel(pin));
    el.addEventListener("click", () => { pin = pin === k ? null : k; sel(pin); });
    el.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); el.click(); } });
  });

  // Feature 4: guide users from their analysis to the situation-specific safety checklist.
  const safetyMount = $("safety-checklist");
  if (safetyMount) {
    const detectedNames = TACTICS.filter(t => found[t.key]).map(t => t.label);
    const contextText = level.cls === "high"
      ? "This result is high concern. Do not pay, click links or share private details until you have independently verified the request."
      : level.cls === "mid"
        ? "This result needs verification. Pause and check the request through a separate official channel before acting."
        : "No strong warning was reported, but a low-concern result does not prove that a request is safe.";
    safetyMount.className = "panel safety-entry";
    safetyMount.innerHTML = '<div><p class="eyebrow">FEATURE 04 · PAUSE BEFORE YOU PAY</p><h2>Take a safety check before acting</h2><p>' + esc(contextText) + '</p>' +
      (detectedNames.length ? '<div class="scan-tactic-list">' + detectedNames.map(name => '<span class="chip">' + esc(name) + '</span>').join("") + '</div>' : '') +
      '<a class="btn" href="pause-before-pay.html">Open my safety checklist</a></div>';
  }


  // Feature 5: prepare a privacy-conscious second-opinion report from the scan summary.
  // The original message is not included in the report by default.
  const trustedMount = $("trusted-circle");
  if (trustedMount) {
    trustedMount.className = "panel safety-entry trusted-entry";
    trustedMount.innerHTML =
      '<div><p class="eyebrow">FEATURE 05 · TRUSTED CIRCLE</p>' +
      '<h2>Would a second opinion help?</h2>' +
      '<p>Prepare a short scan summary and ask someone you trust to help verify the request. Your original message is not included automatically.</p>' +
      '<a class="btn" href="trusted-circle.html">Prepare a Trusted Circle report</a></div>';
  }

  // Hook for Division 3 (checklist, Trusted Circle): use SP.onResult(fn) or listen for "scampause:result"
  const detail = { result: r, message, level, tactics: Object.keys(found), masked: !!s.masked };
  window.SP.ready = detail; window.SP.result = r; window.SP.message = message;
  window.addEventListener("load", () => window.dispatchEvent(new CustomEvent("scampause:result", { detail })));
})();
