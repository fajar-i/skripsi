// LogiTrace — pre-test / post-test screen (two-tier troubleshooting test).
// One item per screen: part 1 (option A-D) and part 2 (reason 1-3). No hints, no right/wrong
// feedback and no score are shown; the server keeps the timer, scores and stores the answers.
// Depends on app.js globals: API_BASE, currentStudentCode, escapeHtml, showScreen, loadClassroomSessions.

const TEST_CODE_KEY = "logitrace_test_code";
let testState = null;
let testChoice = null;
let testReason = null;
let testShownAt = 0;
let testTimer = null;
let testDeadline = 0;
let testBusy = false;

function currentTestItemId() {
  const screen = document.getElementById("screen-test");
  if (!testState || !testState.item || !screen || screen.classList.contains("hidden")) return null;
  return testState.item.item_id;
}

function testError(msg) {
  const el = document.getElementById("test-join-error");
  el.textContent = msg;
  el.classList.toggle("hidden", !msg);
}

function readDetail(data, fallback) {
  if (!data || data.detail === undefined) return fallback;
  return typeof data.detail === "string" ? data.detail : fallback;
}

async function joinTest(e) {
  e.preventDefault();
  if (!currentStudentCode) return;
  const code = document.getElementById("test-code").value.trim().toUpperCase();
  if (!code) { testError("Isi kode tes dari guru."); return; }
  testError("");
  const btn = document.getElementById("btn-test-join");
  btn.disabled = true;
  try {
    const resp = await fetch(`${API_BASE}/api/tests/join`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_code: currentStudentCode, code })
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) { testError(readDetail(data, "Tidak bisa masuk ke tes.")); return; }
    try { localStorage.setItem(TEST_CODE_KEY, code); } catch (err) { /* private mode */ }
    applyTestState(data);
  } catch (err) {
    testError("Tidak bisa terhubung ke server LogiTrace.");
  } finally {
    btn.disabled = false;
  }
}

function applyTestState(state) {
  testState = state;
  if (state.finished || !state.item) { showTestDone(state.status); return; }
  startTestTimer(state.remaining_seconds);
  renderTestItem(state);
}

function renderTestItem(state) {
  showScreen("screen-test");
  window.scrollTo(0, 0);
  const item = state.item;
  testChoice = null;
  testReason = null;
  testShownAt = Date.now();
  document.getElementById("btn-test-next").disabled = true;
  document.getElementById("test-title").textContent =
    `${state.kind === "pre" ? "Tes Awal" : "Tes Akhir"} • Bentuk ${state.form}`;
  document.getElementById("test-seq").textContent = `${item.number}/${state.total_items}`;
  document.getElementById("test-progress").style.width =
    `${Math.round((state.answered / state.total_items) * 100)}%`;
  document.getElementById("test-prompt").textContent = item.prompt;
  fillChoices("test-options", item.options, k => { testChoice = k; });
  fillChoices("test-reasons", item.reasoning_options, k => { testReason = k; });
  const last = item.number === state.total_items;
  document.getElementById("btn-test-next").textContent = last ? "Simpan & Selesai" : "Simpan & Lanjut";
}

function fillChoices(containerId, options, onPick) {
  const box = document.getElementById(containerId);
  box.innerHTML = "";
  Object.keys(options).forEach(k => {
    const btn = document.createElement("button");
    btn.type = "button";
    btn.className = "mc-opt";
    btn.setAttribute("aria-pressed", "false");
    btn.innerHTML = `<span class="opt-key">${escapeHtml(k)}</span>
      <span class="text-sm sm:text-base font-bold text-eel leading-snug">${escapeHtml(options[k])}</span>`;
    btn.onclick = () => {
      box.querySelectorAll(".mc-opt").forEach(el => {
        el.classList.remove("is-selected");
        el.setAttribute("aria-pressed", "false");
      });
      btn.classList.add("is-selected");
      btn.setAttribute("aria-pressed", "true");
      onPick(k);
      document.getElementById("btn-test-next").disabled = !(testChoice && testReason);
    };
    box.appendChild(btn);
  });
}

async function submitTestAnswer() {
  if (!testState || !testState.item || testBusy || !(testChoice && testReason)) return;
  testBusy = true;
  document.getElementById("btn-test-next").disabled = true;
  try {
    const resp = await fetch(`${API_BASE}/api/tests/attempts/${testState.attempt_id}/answer`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        student_code: currentStudentCode, item_id: testState.item.item_id,
        choice: testChoice, reason: testReason, response_time_ms: Date.now() - testShownAt
      })
    });
    const data = await resp.json().catch(() => ({}));
    if (resp.status === 409) { await refreshTestState(); return; }
    if (!resp.ok) throw new Error(readDetail(data, "Jawaban belum tersimpan."));
    applyTestState(data);
  } catch (err) {
    document.getElementById("btn-test-next").disabled = false;
    if (typeof showQuizError === "function") showQuizError(`${err.message} Coba tekan lagi.`);
  } finally {
    testBusy = false;
  }
}

async function refreshTestState() {
  if (!testState) return;
  try {
    const resp = await fetch(`${API_BASE}/api/tests/attempts/${testState.attempt_id}/state`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_code: currentStudentCode })
    });
    if (resp.ok) applyTestState(await resp.json());
  } catch (err) { /* keep the screen; the next tap retries */ }
}

function startTestTimer(seconds) {
  testDeadline = Date.now() + seconds * 1000;
  clearInterval(testTimer);
  const tick = () => {
    const left = Math.max(0, Math.round((testDeadline - Date.now()) / 1000));
    const el = document.getElementById("test-timer");
    el.textContent = `${String(Math.floor(left / 60)).padStart(2, "0")}:${String(left % 60).padStart(2, "0")}`;
    el.classList.toggle("text-cardinal-shade", left <= 300);
    if (left === 0) { clearInterval(testTimer); refreshTestState(); }
  };
  tick();
  testTimer = setInterval(tick, 1000);
}

function showTestDone(status) {
  clearInterval(testTimer);
  const doneBtn = document.querySelector("#screen-test-done button");
  doneBtn.textContent = "Kembali";
  doneBtn.onclick = leaveTest;
  // After a test: the short questionnaire (Lampiran 6), and after the post-test also SUS.
  if (testState && typeof offerAfterTest === "function") offerAfterTest(testState.kind);
  const msg = {
    TIMED_OUT: "Waktu tes sudah habis. Jawaban yang sempat kamu simpan sudah tercatat.",
    CLOSED: "Guru sudah menutup tes. Jawaban yang sempat kamu simpan sudah tercatat."
  }[status] || "Semua jawabanmu sudah tersimpan. Terima kasih sudah mengerjakan dengan sungguh-sungguh.";
  document.getElementById("test-done-text").textContent = msg;
  try { localStorage.removeItem(TEST_CODE_KEY); } catch (err) { /* ignore */ }
  showScreen("screen-test-done");
}

function leaveTest() {
  testState = null;
  document.getElementById("test-code").value = "";
  loadClassroomSessions();
}

document.getElementById("test-join-form").addEventListener("submit", joinTest);
document.getElementById("btn-test-next").addEventListener("click", submitTestAnswer);
document.getElementById("test-code").addEventListener("input", e => {
  e.target.value = e.target.value.toUpperCase();
});
try {
  // After a reload, the code of an unfinished test is filled in; joining again resumes it.
  const saved = localStorage.getItem(TEST_CODE_KEY);
  if (saved) document.getElementById("test-code").value = saved;
} catch (err) { /* ignore */ }
