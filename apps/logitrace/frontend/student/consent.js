// LogiTrace — research participation consent (KM-06).
// Shown once after login, before any quiz or test. The text comes from the server (/api/auth/consent)
// so the version stored with the consent matches what the student read.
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
    document.getElementById("consent-sections").innerHTML = doc.sections.map(s => `
      <div>
        <h3 class="text-xs font-extrabold uppercase tracking-wider text-eel mb-0.5">${escapeHtml(s.heading)}</h3>
        <p>${escapeHtml(s.body)}</p>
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
