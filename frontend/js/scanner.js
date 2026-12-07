(function () {
  const $ = id => document.getElementById(id);
  const ta = $("msg"), err = $("err"), ov = $("overlay"), stat = $("stat"), go = $("go");
  const SAMPLES = {
    otp: ["en", "URGENT: Your Maybank account will be blocked today. Send your OTP immediately to verify. Do not tell anyone."],
    job: ["en", "Congratulations! You are selected for a part-time job. Earn RM300 per day just liking videos. Pay a RM50 registration fee to start. Keep this secret from your friends."],
    parcel: ["ms", "Pos Laju: Bungkusan anda ditahan. Sila bayar RM3.50 segera di pautan ini atau parcel akan dipulangkan. Jangan beritahu sesiapa."]
  };
  // Hide IC-like (12 digits) and card-like (13-19 digits) numbers before anything leaves the browser.
  const SENSITIVE = [/\b\d{6}-?\d{2}-?\d{4}\b/g, /\b(?:\d[ -]?){13,19}\b/g];
  function mask(t) { let hit = false; SENSITIVE.forEach(re => { t = t.replace(re, () => { hit = true; return "••••"; }); }); return { text: t, hit }; }

  document.querySelectorAll("[data-demo]").forEach(el => el.hidden = !API_CONFIG.USE_MOCK);
  if (!API_CONFIG.USE_MOCK) {
    const p = $("status"); p.hidden = false; p.textContent = "Checking analysis server…";
    ScamAPI.health().then(ok => { p.className = "pill " + (ok ? "ok" : "bad"); p.textContent = ok ? "Analysis server connected" : "Analysis server not reachable. Start the Flask backend, then refresh."; });
  }
  const update = () => $("count").textContent = ta.value.length + " / 5000";
  const showErr = m => { err.textContent = m; err.hidden = false; };
  ta.addEventListener("input", update);
  $("clear").addEventListener("click", () => { ta.value = ""; err.hidden = true; update(); ta.focus(); });
  document.querySelectorAll("[data-s]").forEach(b => b.addEventListener("click", () => {
    const [l, t] = SAMPLES[b.dataset.s]; ta.value = t; $("lang").value = l; err.hidden = true; update();
  }));
  const steps = ["Reading your message…", "Checking for scam patterns…", "Looking for pressure tactics…", "Preparing your results…"];
  let timer;
  function loading(on) {
    ov.classList.toggle("show", on); go.disabled = on; clearInterval(timer);
    if (on) { let i = 0; stat.textContent = steps[0]; timer = setInterval(() => stat.textContent = steps[++i % steps.length], 900); }
  }
  $("form").addEventListener("submit", async e => {
    e.preventDefault(); err.hidden = true;
    let m = ta.value.trim();
    if (m.length < 10) return showErr("Paste a longer message so we can analyse it (at least 10 characters).");
    const k = mask(m); if (k.hit) { m = k.text; ta.value = m; update(); }
    loading(true);
    try {
      const r = await ScamAPI.analyze(m, $("lang").value);
      if (!SP.store.save(m, r, k.hit)) throw new Error("Your browser is blocking temporary storage, so results can’t be shown. Allow site data for this page and try again.");
      location.href = "results.html" + location.search;
    } catch (x) { loading(false); showErr(x.message); }
  });
})();
