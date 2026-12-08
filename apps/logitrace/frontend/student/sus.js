// LogiTrace — System Usability Scale questionnaire (Brooke, 1996; proposal Lampiran 3).
// Offered after the post-test and as a card on the class page until answered. The student sees no score.
// Depends on app.js globals: API_BASE, currentStudentCode, escapeHtml, showScreen, loadClassroomSessions.

let susQuestions = null;
let susAnswers = [];
let susShownAt = 0;

async function fetchSusStatus() {
  if (!currentStudentCode) return null;
  try {
    const r = await fetch(`${API_BASE}/api/sus/status/${encodeURIComponent(currentStudentCode)}`);
    return r.ok ? await r.json() : null;
  } catch (e) { return null; }
}

async function checkSusCard() {
  const card = document.getElementById("sus-card");
  card.classList.add("hidden");
  const st = await fetchSusStatus();
  if (st && st.available && !st.submitted) card.classList.remove("hidden");
}

async function offerSusAfterPosttest() {
  const st = await fetchSusStatus();
  if (st && st.available && !st.submitted) {
    const text = document.getElementById("test-done-text");
    text.textContent += " Satu langkah lagi: isi angket singkat tentang penggunaan LogiTrace.";
    const btn = document.querySelector("#screen-test-done button");
    btn.textContent = "Isi angket";
    btn.onclick = () => showSus();
  }
}

async function showSus() {
  if (!susQuestions) {
    try {
      susQuestions = await (await fetch(`${API_BASE}/api/sus/questions`)).json();
    } catch (e) {
      if (typeof showQuizError === "function") showQuizError("Angket belum bisa dimuat. Coba lagi.");
      return;
    }
  }
  susAnswers = new Array(susQuestions.items.length).fill(null);
  susShownAt = Date.now();
  const list = document.getElementById("sus-items");
  list.innerHTML = susQuestions.items.map((text, i) => `
    <li class="bg-polar rounded-2xl border-2 border-swan p-3.5">
      <p class="text-sm font-extrabold text-eel leading-snug"><span class="font-num text-wolf mr-1">${i + 1}.</span>${escapeHtml(text)}</p>
      <div class="grid grid-cols-5 gap-1.5 mt-2.5" role="radiogroup" aria-label="Pernyataan ${i + 1}">
        ${[1, 2, 3, 4, 5].map(v => `
          <button type="button" role="radio" aria-checked="false" data-q="${i}" data-v="${v}"
                  title="${escapeHtml(susQuestions.scale[v])}"
                  class="sus-opt h-11 rounded-xl border-2 border-swan bg-snow font-num font-bold text-eel">${v}</button>`).join("")}
      </div>
      <div class="flex justify-between text-[10px] font-bold text-wolf mt-1"><span>Sangat tidak setuju</span><span>Sangat setuju</span></div>
    </li>`).join("");
  list.querySelectorAll(".sus-opt").forEach(btn => btn.addEventListener("click", () => pickSus(btn)));
  updateSusProgress();
  document.getElementById("sus-error").classList.add("hidden");
  showScreen("screen-sus");
  window.scrollTo(0, 0);
}

function pickSus(btn) {
  const q = Number(btn.dataset.q);
  susAnswers[q] = Number(btn.dataset.v);
  btn.parentElement.querySelectorAll(".sus-opt").forEach(b => {
    const on = b === btn;
    b.setAttribute("aria-checked", on ? "true" : "false");
    b.classList.toggle("bg-macaw", on);
    b.classList.toggle("text-white", on);
    b.classList.toggle("border-macaw", on);
    b.classList.toggle("bg-snow", !on);
  });
  updateSusProgress();
}

function updateSusProgress() {
  const done = susAnswers.filter(a => a !== null).length;
  document.getElementById("sus-progress").textContent = `${done}/${susAnswers.length}`;
  document.getElementById("btn-sus-submit").disabled = done < susAnswers.length;
}

async function submitSus() {
  const btn = document.getElementById("btn-sus-submit");
  btn.disabled = true;
  const err = document.getElementById("sus-error");
  try {
    const r = await fetch(`${API_BASE}/api/sus/submit`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_code: currentStudentCode, answers: susAnswers, duration_ms: Date.now() - susShownAt })
    });
    const data = await r.json().catch(() => ({}));
    if (!r.ok && r.status !== 409) throw new Error(typeof data.detail === "string" ? data.detail : "Angket belum tersimpan.");
    if (r.status === 409 && !/sudah/.test(data.detail || "")) throw new Error(data.detail);
    showScreen("screen-sus-done");
  } catch (e) {
    err.textContent = `${e.message} Coba tekan lagi.`;
    err.classList.remove("hidden");
    updateSusProgress();
  }
}

document.getElementById("btn-sus-submit").addEventListener("click", submitSus);
