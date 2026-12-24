// LogiTrace — research participation consent (KM-06).
// Shown once after login, before any quiz or test. Text comes verbatim from /api/auth/consent
// and is organized into an exclusive single-open accordion so every clause stays readable without clutter.
// Depends on app.js globals: API_BASE, currentStudentCode, escapeHtml, showScreen, loadClassroomSessions.

let consentLoaded = false;

async function showConsent() {
  showScreen("screen-consent");
  document.getElementById("consent-declined").classList.add("hidden");
  document.getElementById("consent-error").classList.add("hidden");
  if (consentLoaded) return;
  try {
    const resp = await fetch(`${API_BASE}/api/auth/consent`);
    const doc = await resp.json();
    document.getElementById("consent-title").textContent = doc.title;
    document.getElementById("consent-sections").innerHTML = doc.sections.map((s, idx) => `
      <div class="lt-hint-row acc-item" data-open="${idx === 0 ? "true" : "false"}">
        <button type="button" class="acc-trigger relative w-full px-3.5 py-2.5 flex items-center justify-between gap-2 text-left text-xs font-extrabold uppercase tracking-wider text-eel cursor-pointer overflow-hidden" aria-expanded="${idx === 0 ? "true" : "false"}">
          <span class="wm-num-light" style="font-size:52px;bottom:-14px;right:34px;opacity:0.09" aria-hidden="true">${idx + 1}</span>
          <span class="relative z-10">${escapeHtml(s.heading)}</span>
          <span class="relative z-10 acc-chev text-wolf">&#9662;</span>
        </button>
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="lt-dropdown-surface lt-dropdown-neutral text-xs sm:text-sm font-bold text-wolf leading-relaxed">
              ${escapeHtml(s.body)}
            </div>
          </div>
        </div>
      </div>`).join("");
    document.getElementById("consent-checkbox-label").textContent = doc.checkbox;
    document.getElementById("consent-contact").textContent = doc.contact;
    consentLoaded = true;
  } catch (e) {
    const err = document.getElementById("consent-error");
    err.textContent = "Keterangan penelitian belum bisa dimuat. Muat ulang halaman.";
    err.classList.remove("hidden");
  }
}

async function acceptConsent() {
  const btn = document.getElementById("btn-consent-agree");
  btn.disabled = true;
  try {
    const resp = await fetch(`${API_BASE}/api/auth/student/consent`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ agree: true })
    });
    if (!resp.ok) throw new Error();
    loadClassroomSessions();
  } catch (e) {
    const err = document.getElementById("consent-error");
    err.textContent = "Persetujuan belum tersimpan. Coba tekan lagi.";
    err.classList.remove("hidden");
    btn.disabled = !document.getElementById("consent-check").checked;
  }
}

document.getElementById("consent-check").addEventListener("change", e => {
  document.getElementById("btn-consent-agree").disabled = !e.target.checked;
});
document.getElementById("btn-consent-agree").addEventListener("click", acceptConsent);
document.getElementById("btn-consent-decline").addEventListener("click", () => {
  document.getElementById("consent-check").checked = false;
  document.getElementById("btn-consent-agree").disabled = true;
  document.getElementById("consent-declined").classList.remove("hidden");
});
