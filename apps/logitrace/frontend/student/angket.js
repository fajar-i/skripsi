// LogiTrace — short questionnaire (modul ajar Lampiran 6).
// After the pre-test: 3 items. After the post-test: item 3 again, then the SUS questionnaire.
// Depends on: API_BASE, currentStudentCode, escapeHtml, showScreen, loadClassroomSessions (app.js);
// fetchSusStatus, showSus, offerSusAfterPosttest (sus.js).

let angketKind = null;
let angketItems = [];
let angketAnswers = {};

async function fetchAngketStatus() {
  if (!currentStudentCode) return null;
  try {
    const r = await fetch(`${API_BASE}/api/angket/status/${encodeURIComponent(currentStudentCode)}`);
    return r.ok ? await r.json() : null;
  } catch (e) { return null; }
}

function pendingAngketKind(st) {
  if (!st) return null;
  // The post-test item comes first when both are open (the pre-test one is no longer meaningful then).
  if (st.post.available && !st.post.submitted) return "post";
  if (st.pre.available && !st.pre.submitted && !st.post.available) return "pre";
  return null;
}

async function checkAngketCard() {
  const card = document.getElementById("angket-card");
  card.classList.add("hidden");
  const kind = pendingAngketKind(await fetchAngketStatus());
  if (kind) {
    card.onclick = () => showAngket(kind);
    card.classList.remove("hidden");
  }
}

async function offerAfterTest(kind) {
  const st = await fetchAngketStatus();
  const btn = document.querySelector("#screen-test-done button");
  const text = document.getElementById("test-done-text");
  if (st && st[kind] && st[kind].available && !st[kind].submitted) {
    text.textContent += " Satu langkah lagi: isi angket singkat (± 1 menit).";
    btn.textContent = "Isi angket";
    btn.onclick = () => showAngket(kind);
  } else if (kind === "post" && typeof offerSusAfterPosttest === "function") {
    offerSusAfterPosttest();
  }
}

async function showAngket(kind) {
  angketKind = kind;
  angketAnswers = {};
  let data;
  try {
    data = await (await fetch(`${API_BASE}/api/angket/questions/${kind}`)).json();
  } catch (e) {
    if (typeof showQuizError === "function") showQuizError("Angket belum bisa dimuat. Coba lagi.");
    return;
  }
  angketItems = data.items;
  const box = document.getElementById("angket-items");
  box.innerHTML = angketItems.map((it, n) => {
    const opts = it.options
      ? Object.entries(it.options).map(([k, v]) => `
          <button type="button" class="angket-opt mc-opt" data-q="${it.id}" data-v="${k}" aria-pressed="false">
            <span class="opt-key">${escapeHtml(k)}</span>
            <span class="text-sm font-bold text-eel leading-snug">${escapeHtml(v)}</span>
          </button>`).join("")
      : `<div class="grid grid-cols-5 gap-1.5">${Object.entries(it.scale).map(([k, v]) => `
          <button type="button" class="angket-opt h-11 rounded-xl border-2 border-swan bg-snow font-num font-bold text-eel"
                  data-q="${it.id}" data-v="${k}" title="${escapeHtml(v)}" aria-pressed="false">${k}</button>`).join("")}</div>
         <div class="flex justify-between text-[10px] font-bold text-wolf mt-1"><span>${escapeHtml(it.scale[1])}</span><span>${escapeHtml(it.scale[5])}</span></div>`;
    const other = it.id === "q2"
      ? `<input id="angket-q2-other" type="text" maxlength="200" placeholder="Tulis alasanmu" class="hidden mt-2 w-full bg-snow border-2 border-swan rounded-2xl px-3.5 py-3 text-sm font-bold text-eel focus:border-macaw focus:outline-none">`
      : "";
    return `<div class="bg-polar rounded-2xl border-2 border-swan p-3.5">
      <p class="text-sm font-extrabold text-eel leading-snug mb-2.5"><span class="font-num text-wolf mr-1">${n + 1}.</span>${escapeHtml(it.text)}</p>
      ${it.note ? `<p class="text-xs font-bold text-wolf -mt-1.5 mb-2">${escapeHtml(it.note)}</p>` : ""}
      <div class="space-y-2">${opts}</div>${other}</div>`;
  }).join("");
  box.querySelectorAll(".angket-opt").forEach(b => b.addEventListener("click", () => pickAngket(b)));
  document.getElementById("angket-error").classList.add("hidden");
  updateAngketButton();
  showScreen("screen-angket");
  window.scrollTo(0, 0);
}

function pickAngket(btn) {
  const q = btn.dataset.q;
  angketAnswers[q] = btn.dataset.v;
  document.querySelectorAll(`.angket-opt[data-q="${q}"]`).forEach(b => {
    const on = b === btn;
    b.setAttribute("aria-pressed", on ? "true" : "false");
    if (b.classList.contains("mc-opt")) {
      b.classList.toggle("is-selected", on);
    } else {
      b.classList.toggle("bg-macaw", on);
      b.classList.toggle("text-white", on);
      b.classList.toggle("border-macaw", on);
      b.classList.toggle("bg-snow", !on);
    }
  });
  if (q === "q2") document.getElementById("angket-q2-other").classList.toggle("hidden", angketAnswers.q2 !== "f");
  updateAngketButton();
}

function updateAngketButton() {
  const required = angketKind === "pre" ? ["q1", "q3"] : ["q3"];
  document.getElementById("btn-angket-submit").disabled = !required.every(q => angketAnswers[q]);
}

async function submitAngket() {
  const btn = document.getElementById("btn-angket-submit");
  btn.disabled = true;
  const other = document.getElementById("angket-q2-other");
  const body = { student_code: currentStudentCode, kind: angketKind, q3: Number(angketAnswers.q3) };
  if (angketKind === "pre") {
    body.q1 = angketAnswers.q1;
    if (angketAnswers.q2) body.q2 = angketAnswers.q2;
    if (angketAnswers.q2 === "f" && other && other.value.trim()) body.q2_other = other.value.trim();
  }
  try {
    const r = await fetch(`${API_BASE}/api/angket/submit`, {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body)
    });
    const data = await r.json().catch(() => ({}));
    const already = r.status === 409 && /sudah/.test(data.detail || "");
    if (!r.ok && !already) throw new Error(typeof data.detail === "string" ? data.detail : "Angket belum tersimpan.");
    if (angketKind === "post" && typeof fetchSusStatus === "function") {
      const sus = await fetchSusStatus();
      if (sus && sus.available && !sus.submitted) { showSus(); return; }
    }
    showScreen("screen-sus-done");
  } catch (e) {
    const err = document.getElementById("angket-error");
    err.textContent = `${e.message} Coba tekan lagi.`;
    err.classList.remove("hidden");
    updateAngketButton();
  }
}

document.getElementById("btn-angket-submit").addEventListener("click", submitAngket);
