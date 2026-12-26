// LogiTrace — 9-KC metacognitive self-assessment (KM-08, thesis follow-up).
// Shown after the pre-test and after the post-test (outside the test timer), before the short
// questionnaire (Lampiran 6) and SUS. Disabled cleanly when LOGITRACE_METAKOGNISI=off.
// Depends on: API_BASE, currentStudentCode, escapeHtml, showScreen, loadClassroomSessions (app.js);
// fetchAngketStatus, showAngket, offerAfterTest (angket.js); fetchSusStatus, showSus (sus.js).

let selfKind = null;
let selfItems = [];
let selfAnswers = {};
let selfStartedAt = 0;

async function fetchSelfStatus() {
  if (!currentStudentCode) return null;
  try {
    const r = await fetch(`${API_BASE}/api/metakognisi/self/status/${encodeURIComponent(currentStudentCode)}`);
    return r.ok ? await r.json() : null;
  } catch (e) { return null; }
}

function pendingSelfKind(st) {
  if (!st || !st.enabled) return null;
  if (st.post && st.post.available && !st.post.submitted) return "post";
  if (st.pre && st.pre.available && !st.pre.submitted && !(st.post && st.post.available)) return "pre";
  return null;
}

async function checkSelfCard() {
  const card = document.getElementById("self-card");
  if (!card) return;
  card.classList.add("hidden");
  const kind = pendingSelfKind(await fetchSelfStatus());
  if (kind) {
    card.onclick = () => showSelfAssessment(kind);
    card.classList.remove("hidden");
  }
}

async function offerSelfAfterTest(kind) {
  const st = await fetchSelfStatus();
  const btn = document.querySelector("#screen-test-done button");
  const text = document.getElementById("test-done-text");
  if (st && st.enabled && st[kind] && st[kind].available && !st[kind].submitted) {
    text.textContent += " Langkah berikutnya: isi penilaian diri pemahaman materi VoIP (± 2 menit).";
    btn.textContent = "Isi penilaian diri";
    btn.onclick = () => showSelfAssessment(kind);
    return;
  }
  if (typeof offerAfterTest === "function") offerAfterTest(kind);
}

async function showSelfAssessment(kind) {
  selfKind = kind;
  selfAnswers = {};
  selfStartedAt = Date.now();
  let cfg;
  try {
    cfg = await (await fetch(`${API_BASE}/api/metakognisi/config`)).json();
  } catch (e) {
    if (typeof showQuizError === "function") showQuizError("Penilaian diri belum bisa dimuat. Coba lagi.");
    return;
  }
  if (!cfg.enabled) {
    loadClassroomSessions();
    return;
  }
  const sa = cfg.self_assessment;
  selfItems = sa.items;
  document.getElementById("self-stem").textContent = sa.stem;
  document.getElementById("self-note").textContent = sa.note;
  const scaleEntries = Object.entries(sa.scale);
  const box = document.getElementById("self-items");
  box.innerHTML = selfItems.map((it, n) => `
    <div class="bg-polar rounded-2xl border-2 border-swan p-3.5">
      <p class="text-sm font-extrabold text-eel leading-snug mb-2.5">
        <span class="font-num text-wolf mr-1">${n + 1}.</span>${escapeHtml(it.text)}
      </p>
      <div class="grid grid-cols-2 sm:grid-cols-4 gap-1.5">${scaleEntries.map(([k, label]) => `
        <button type="button" class="self-opt rounded-xl border-2 border-swan bg-snow px-1.5 py-2 text-center"
                data-q="${it.id}" data-v="${k}" title="${escapeHtml(label)}" aria-pressed="false">
          <span class="block font-num text-sm font-extrabold text-eel">${k}</span>
          <span class="block text-[10px] font-bold text-wolf leading-tight mt-0.5">${escapeHtml(label)}</span>
        </button>`).join("")}</div>
    </div>`).join("");
  box.querySelectorAll(".self-opt").forEach(b => b.addEventListener("click", () => pickSelf(b)));
  document.getElementById("self-error").classList.add("hidden");
  updateSelfButton();
  showScreen("screen-self-assessment");
  window.scrollTo(0, 0);
}

function pickSelf(btn) {
  const q = btn.dataset.q;
  selfAnswers[q] = Number(btn.dataset.v);
  document.querySelectorAll(`.self-opt[data-q="${q}"]`).forEach(b => {
    const on = b === btn;
    b.setAttribute("aria-pressed", on ? "true" : "false");
    b.classList.toggle("bg-macaw", on);
    b.classList.toggle("border-macaw", on);
    b.classList.toggle("bg-snow", !on);
    b.classList.toggle("border-swan", !on);
    b.querySelectorAll("span").forEach(sp => {
      sp.classList.toggle("text-white", on);
      sp.classList.toggle("text-eel", !on && sp.classList.contains("font-num"));
      sp.classList.toggle("text-wolf", !on && !sp.classList.contains("font-num"));
    });
  });
  updateSelfButton();
}

function updateSelfButton() {
  const done = Object.keys(selfAnswers).length;
  const total = selfItems.length || 9;
  const prog = document.getElementById("self-progress");
  if (prog) prog.textContent = `${done}/${total}`;
  document.getElementById("btn-self-submit").disabled = done < total;
}

async function submitSelfAssessment() {
  const btn = document.getElementById("btn-self-submit");
  btn.disabled = true;
  const body = {
    student_code: currentStudentCode,
    kind: selfKind,
    duration_ms: Date.now() - selfStartedAt,
    ...selfAnswers,
  };
  try {
    const r = await fetch(`${API_BASE}/api/metakognisi/self/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    const data = await r.json().catch(() => ({}));
    const already = r.status === 409 && /sudah/.test(data.detail || "");
    if (!r.ok && !already) {
      throw new Error(typeof data.detail === "string" ? data.detail : "Penilaian diri belum tersimpan.");
    }
    if (typeof fetchAngketStatus === "function" && typeof showAngket === "function") {
      const ang = await fetchAngketStatus();
      if (ang && ang[selfKind] && ang[selfKind].available && !ang[selfKind].submitted) {
        showAngket(selfKind);
        return;
      }
    }
    if (selfKind === "post" && typeof fetchSusStatus === "function" && typeof showSus === "function") {
      const sus = await fetchSusStatus();
      if (sus && sus.available && !sus.submitted) {
        showSus();
        return;
      }
    }
    showScreen("screen-sus-done");
  } catch (e) {
    const err = document.getElementById("self-error");
    err.textContent = `${e.message} Coba tekan lagi.`;
    err.classList.remove("hidden");
    updateSelfButton();
  }
}

document.getElementById("btn-self-submit").addEventListener("click", submitSelfAssessment);
