const API_BASE = window.location.origin;

const PRAISE_TITLES = [
  "Mantap!",
  "Tepat sekali!",
  "Keren, lanjut terus!",
  "Luar biasa!"
];

const RETRY_TITLES = [
  "Hampir! Yuk cek jawabannya",
  "Belum tepat — simpan konsepnya",
  "Oke, perhatikan polanya ya"
];

const CHECK_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M5 13l4 4L19 7" stroke="#fff" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const CROSS_SVG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none"><path d="M6 6l12 12M18 6L6 18" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/></svg>';
const SOUND_ON_SVG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M11 5L6 9H2v6h4l5 4V5Z" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M15.54 8.46a5 5 0 0 1 0 7.07M19.07 4.93a10 10 0 0 1 0 14.14" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';
const SOUND_OFF_SVG = '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M11 5L6 9H2v6h4l5 4V5Z" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M23 9l-6 6M17 9l6 6" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>';

function createFeedbackAudio(src) {
  if (typeof Audio === "undefined") return null;
  const audio = new Audio(src);
  audio.preload = "auto";
  audio.volume = 0.85;
  return audio;
}

const FEEDBACK_AUDIO = {
  correct: createFeedbackAudio(`${API_BASE}/assets/audio/correct_answer.mp3`),
  wrong: createFeedbackAudio(`${API_BASE}/assets/audio/wrong_answer.mp3`),
};

function readSoundMutedPref() {
  try {
    return localStorage.getItem("logitrace_sound_muted") === "1";
  } catch (e) {
    return false;
  }
}

function writeSoundMutedPref(muted) {
  try {
    localStorage.setItem("logitrace_sound_muted", muted ? "1" : "0");
  } catch (e) {}
}

let isSoundMuted = readSoundMutedPref();
let isAudioPrimed = false;

function primeFeedbackAudio() {
  if (isAudioPrimed) return;
  isAudioPrimed = true;
  Object.values(FEEDBACK_AUDIO).forEach(audio => {
    if (!audio) return;
    try {
      if (audio.readyState === 0) audio.load();
    } catch (e) {}
  });
}

window.addEventListener("pointerdown", primeFeedbackAudio, { once: true, passive: true });
window.addEventListener("keydown", primeFeedbackAudio, { once: true, passive: true });

function stopAllFeedbackAudio() {
  Object.values(FEEDBACK_AUDIO).forEach(audio => {
    if (!audio) return;
    try {
      audio.pause();
      audio.currentTime = 0;
    } catch (e) {}
  });
}

function playFeedbackSound(isCorrect) {
  if (isSoundMuted) return;
  const audio = isCorrect ? FEEDBACK_AUDIO.correct : FEEDBACK_AUDIO.wrong;
  if (!audio) return;
  stopAllFeedbackAudio();
  try {
    audio.currentTime = 0;
    const playPromise = audio.play();
    if (playPromise && typeof playPromise.catch === "function") {
      playPromise.catch(() => {});
    }
  } catch (e) {}
}

function updateSoundToggleButton() {
  const btn = document.getElementById("btn-toggle-sound");
  if (!btn) return;
  btn.innerHTML = isSoundMuted ? SOUND_OFF_SVG : SOUND_ON_SVG;
  btn.setAttribute("aria-pressed", isSoundMuted ? "true" : "false");
  btn.setAttribute("aria-label", "Bisukan efek suara");
  btn.title = isSoundMuted ? "Efek suara dibisukan — klik untuk aktifkan" : "Efek suara aktif — klik untuk bisukan";
  btn.className = isSoundMuted
    ? "w-11 h-11 rounded-xl border-2 border-swan bg-snow hover:bg-swan/50 text-wolf flex items-center justify-center flex-shrink-0 transition"
    : "w-11 h-11 rounded-xl border-2 border-swan bg-polar hover:bg-snow text-macaw-shade flex items-center justify-center flex-shrink-0 transition";
}

function toggleSound() {
  isSoundMuted = !isSoundMuted;
  writeSoundMutedPref(isSoundMuted);
  if (isSoundMuted) stopAllFeedbackAudio();
  updateSoundToggleButton();
}

// Who is logged in comes from the server (HttpOnly cookie), not from localStorage.
let currentStudentCode = "";

// Any 401 from the API means this device is no longer logged in (expired, replaced, or logged out by the teacher).
const _rawFetch = window.fetch.bind(window);
window.fetch = async (input, init) => {
  const res = await _rawFetch(input, init);
  const url = typeof input === "string" ? input : input.url;
  if (res.status === 401 && url.includes("/api/") && !url.includes("/api/auth/student/")) {
    const data = await res.clone().json().catch(() => ({}));
    forceLoggedOut(data.detail);
  }
  if (res.status === 403 && url.includes("/api/")) {
    const data = await res.clone().json().catch(() => ({}));
    if (data.detail === "CONSENT_REQUIRED" && typeof showConsent === "function") showConsent();
  }
  return res;
};
let activeSessionId = localStorage.getItem("logitrace_active_session_id") || "session_01";
let currentItem = null;
let selectedChoice = null;
let isAnswerLocked = false;
let hintUsed = false;
let hintLevel = 0;
let questionStartTime = null;
let totalHintsUsed = 0;
let lastReportedMastery = null;
let lastSubmitResult = null;
let consecutiveKcErrors = {};
let sessionStatusCache = {};
let activeConfirmCallback = null;

function escapeHtml(text) {
  if (!text) return "";
  return String(text)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function renderInlineCode(text) {
  return escapeHtml(text).replace(
    /`([^`\n]+)`/g,
    '<code class="px-1 py-0.5 rounded bg-snow font-mono text-[0.9em]">$1</code>'
  );
}

function getHintStorageKey(studentCode, sessionId) {
  return `logitrace_hints_${studentCode}_${sessionId}`;
}

function getMasteryStorageKey(studentCode, sessionId) {
  return `logitrace_mastery_${studentCode}_${sessionId}`;
}

function loadPersistedSessionStats() {
  if (!currentStudentCode || !activeSessionId) return;
  const savedHints = localStorage.getItem(getHintStorageKey(currentStudentCode, activeSessionId));
  totalHintsUsed = savedHints !== null ? (parseInt(savedHints, 10) || 0) : 0;

  const savedMastery = localStorage.getItem(getMasteryStorageKey(currentStudentCode, activeSessionId));
  if (savedMastery !== null && !Number.isNaN(parseFloat(savedMastery))) {
    lastReportedMastery = parseFloat(savedMastery);
  }
}

function savePersistedSessionStats() {
  if (!currentStudentCode || !activeSessionId) return;
  localStorage.setItem(getHintStorageKey(currentStudentCode, activeSessionId), String(totalHintsUsed));
  if (lastReportedMastery !== null) {
    localStorage.setItem(getMasteryStorageKey(currentStudentCode, activeSessionId), String(lastReportedMastery));
  }
}

async function initStudentDropdown() {
  const select = document.getElementById("student-select");
  select.innerHTML = '<option value="">-- Pilih kode --</option>';
  const fromCard = new URLSearchParams(window.location.search).get("kode") || localStorage.getItem("logitrace_student_code") || "";
  // Codes come from the server (seeded class size); 39 is only the offline fallback.
  let codes = [];
  try {
    const r = await _rawFetch(`${API_BASE}/api/auth/roster`);
    if (r.ok) codes = await r.json();
  } catch (e) { /* offline */ }
  if (!codes.length) codes = Array.from({ length: 39 }, (_, i) => `std_${String(i + 1).padStart(2, "0")}`);
  for (const code of codes) {
    const opt = document.createElement("option");
    opt.value = code;
    opt.textContent = `${code} (XI TKJ 1)`;
    if (code === fromCard) opt.selected = true;
    select.appendChild(opt);
  }
}

function showScreen(screenId) {
  ["screen-login", "screen-classroom", "screen-quiz", "screen-summary", "screen-test", "screen-test-done", "screen-consent", "screen-sus", "screen-sus-done", "screen-angket", "screen-self-assessment"].forEach(id => {
    document.getElementById(id).classList.add("hidden");
  });
  document.getElementById("quiz-dock").classList.add("hidden");
  document.getElementById("test-dock").classList.add("hidden");
  document.getElementById("sus-dock").classList.add("hidden");
  document.getElementById("angket-dock").classList.add("hidden");
  document.getElementById("self-dock").classList.add("hidden");
  document.getElementById("feedback-banner").classList.add("hidden");
  document.getElementById("quiz-error-banner").classList.add("hidden");

  const showChrome = ["screen-login", "screen-classroom", "screen-consent"].includes(screenId);
  document.getElementById("app-topbar").classList.toggle("hidden", !showChrome);

  document.getElementById(screenId).classList.remove("hidden");

  if (screenId === "screen-quiz") {
    document.getElementById("quiz-dock").classList.remove("hidden");
  }
  if (screenId === "screen-test") {
    document.getElementById("test-dock").classList.remove("hidden");
  }
  if (screenId === "screen-angket") {
    document.getElementById("angket-dock").classList.remove("hidden");
  }
  if (screenId === "screen-self-assessment") {
    document.getElementById("self-dock").classList.remove("hidden");
  }
  if (screenId === "screen-sus") {
    document.getElementById("sus-dock").classList.remove("hidden");
  }
}

function updateStudentBadge() {
  const container = document.getElementById("student-badge-container");
  if (!currentStudentCode) {
    container.innerHTML = "";
    return;
  }
  container.innerHTML = `
    <span class="px-3 py-1 rounded-xl bg-snow border-2 border-swan text-xs font-num font-bold text-eel">
      ${escapeHtml(currentStudentCode)}
    </span>
    <button type="button" onclick="logoutStudent()" class="text-xs font-extrabold text-wolf hover:text-eel px-3 py-1.5 rounded-xl border-2 border-swan bg-polar hover:bg-snow transition" title="Keluar dari perangkat ini">
      Keluar
    </button>
  `;
}

function showLoginError(msg) {
  const errBox = document.getElementById("login-error");
  errBox.textContent = msg;
  errBox.classList.remove("hidden");
}

async function loginStudent(e) {
  if (e) e.preventDefault();
  const code = document.getElementById("student-select").value;
  const pin = document.getElementById("login-pin").value.trim();
  const classCode = document.getElementById("login-class-code").value.trim().toUpperCase();
  if (!code || !/^\d{4}$/.test(pin) || classCode.length < 4) {
    showLoginError("Lengkapi kode siswa, PIN 4 angka, dan kode kelas.");
    return;
  }
  const btn = document.getElementById("btn-login");
  btn.disabled = true;
  try {
    const resp = await fetch(`${API_BASE}/api/auth/student/login`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ student_code: code, pin, class_code: classCode })
    });
    const data = await resp.json().catch(() => ({}));
    if (!resp.ok) {
      showLoginError(typeof data.detail === "string" ? data.detail : "Gagal masuk. Periksa isianmu.");
      return;
    }
    document.getElementById("login-error").classList.add("hidden");
    document.getElementById("login-pin").value = "";
    enterAsStudent(data.student_code, data);
  } catch (err) {
    showLoginError("Tidak bisa terhubung ke server LogiTrace.");
  } finally {
    btn.disabled = false;
  }
}

function enterAsStudent(code, info) {
  currentStudentCode = code;
  localStorage.setItem("logitrace_student_code", code); // only to prefill the login form next time
  updateStudentBadge();
  if (info && info.consent_required && !(info.consent_at && info.consent_current !== false) && typeof showConsent === "function") {
    showConsent();
    return;
  }
  loadClassroomSessions();
}

const LOGOUT_MESSAGES = {
  DEVICE_REPLACED: "Akunmu baru saja dibuka di perangkat lain, jadi perangkat ini dikeluarkan. Lapor guru bila itu bukan kamu.",
  STUDENT_AUTH_REQUIRED: "Silakan masuk lagi dengan kartumu."
};

function forceLoggedOut(reason) {
  if (!currentStudentCode && !document.getElementById("screen-login").classList.contains("hidden")) return;
  stopAllFeedbackAudio();
  currentStudentCode = "";
  updateStudentBadge();
  showScreen("screen-login");
  showLoginError(LOGOUT_MESSAGES[reason] || LOGOUT_MESSAGES.STUDENT_AUTH_REQUIRED);
}

async function logoutStudent() {
  stopAllFeedbackAudio();
  try { await fetch(`${API_BASE}/api/auth/student/logout`, { method: "POST" }); } catch (e) { /* offline */ }
  currentStudentCode = "";
  updateStudentBadge();
  document.getElementById("login-error").classList.add("hidden");
  showScreen("screen-login");
}

function returnToClassroom() {
  stopAllFeedbackAudio();
  loadClassroomSessions();
}

function openConfirmModal({ title, body, okLabel, onConfirm }) {
  document.getElementById("confirm-title").textContent = title;
  document.getElementById("confirm-body").textContent = body;
  document.getElementById("confirm-ok-btn").textContent = okLabel || "Ya, Lanjutkan";
  activeConfirmCallback = onConfirm;
  document.getElementById("modal-confirm").classList.remove("hidden");
}

function closeConfirmModal() {
  document.getElementById("modal-confirm").classList.add("hidden");
  activeConfirmCallback = null;
}

document.getElementById("confirm-cancel-btn").onclick = closeConfirmModal;
document.getElementById("confirm-ok-btn").onclick = async () => {
  const cb = activeConfirmCallback;
  closeConfirmModal();
  if (typeof cb === "function") await cb();
};
document.getElementById("modal-confirm").onclick = (e) => {
  if (e.target.id === "modal-confirm") closeConfirmModal();
};
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape" && !document.getElementById("modal-confirm").classList.contains("hidden")) {
    closeConfirmModal();
  }
});

let hintCache = {};

let activeStudentTab = "latihan";

function switchStudentTab(tab) {
  const valid = ["latihan", "tes", "angket"];
  if (!valid.includes(tab)) return;
  const prevIdx = valid.indexOf(activeStudentTab);
  const nextIdx = valid.indexOf(tab);
  const direction = nextIdx > prevIdx ? "right" : (nextIdx < prevIdx ? "left" : "enter");
  activeStudentTab = tab;
  valid.forEach(k => {
    const btn = document.getElementById(`stab-${k}`);
    const panel = document.getElementById(`spanel-${k}`);
    if (btn) btn.setAttribute("aria-selected", k === tab ? "true" : "false");
    if (panel) {
      panel.classList.toggle("hidden", k !== tab);
      if (k === tab && typeof ltReplayPanel === "function") ltReplayPanel(panel, direction);
    }
  });
  const tablist = document.getElementById("student-tablist");
  if (tablist && typeof ltUpdateTabIndicator === "function") {
    window.requestAnimationFrame(() => ltUpdateTabIndicator(tablist));
  }
  if (tab === "angket") updateAngketTabBadge();
}

function updateAngketTabBadge() {
  const anyPending = ["sus-card", "self-card", "angket-card"].some(id => {
    const el = document.getElementById(id);
    return el && !el.classList.contains("hidden");
  });
  const tabBtn = document.getElementById("stab-angket");
  if (tabBtn) tabBtn.classList.toggle("hidden", !anyPending);
  const badge = document.getElementById("stab-badge-angket");
  if (badge) badge.classList.toggle("hidden", !anyPending);
  const empty = document.getElementById("angket-empty-state");
  if (empty) empty.classList.toggle("hidden", anyPending);
  if (!anyPending && activeStudentTab === "angket") {
    switchStudentTab("latihan");
    return;
  }
  const tablist = document.getElementById("student-tablist");
  if (tablist && typeof ltUpdateTabIndicator === "function") {
    window.requestAnimationFrame(() => ltUpdateTabIndicator(tablist));
  }
}

async function loadClassroomSessions() {
  showScreen("screen-classroom");
  const tabBtn = document.getElementById("stab-angket");
  if (tabBtn) tabBtn.classList.add("hidden");
  switchStudentTab("latihan");
  const checks = [];
  if (typeof checkSusCard === "function") checks.push(checkSusCard());
  if (typeof checkAngketCard === "function") checks.push(checkAngketCard());
  if (typeof checkSelfCard === "function") checks.push(checkSelfCard());
  Promise.allSettled(checks).then(updateAngketTabBadge);

  const container = document.getElementById("classroom-sessions-list");
  container.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Memuat sesi...</div>`;

  try {
    const resp = await fetch(`${API_BASE}/api/sessions?class_rombel=XI%20TKJ%201`);
    if (!resp.ok) throw new Error("Gagal mengambil sesi");
    const sessions = (await resp.json()).sort((a, b) =>
      (b.is_active - a.is_active) || String(b.created_at).localeCompare(String(a.created_at)));

    container.innerHTML = "";
    if (sessionClosedNotice) {
      const note = document.createElement("div");
      note.className = "lt-card lt-card-amber p-3.5 text-xs font-extrabold text-eel";
      note.textContent = sessionClosedNotice;
      container.appendChild(note);
      sessionClosedNotice = "";
    }
    if (!sessions.length) {
      container.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Belum ada sesi aktif.</div>`;
      return;
    }

    const vecs = ["network", "headset", "signal"];
    for (let i = 0; i < sessions.length; i++) {
      const sess = sessions[i];
      let statusData = { status: "NOT_STARTED", current_sequence: 0, max_items: sess.max_items, final_mastery: null };
      try {
        const stResp = await fetch(`${API_BASE}/api/sessions/${sess.id}/student/${currentStudentCode}/status`);
        if (stResp.ok) statusData = await stResp.json();
      } catch (e) {}

      sessionStatusCache[sess.id] = statusData;
      const maxItems = statusData.max_items || sess.max_items || 20;
      const hasReset = sess.is_active && (statusData.status === "COMPLETED" || statusData.status === "IN_PROGRESS");

      let tone = "green";
      let metaText = `${maxItems} soal`;
      let progressHtml = "";
      let primaryBtn = `<button type="button" data-action="start" class="w-full duo-btn duo-btn-green text-xs py-3 px-4 tap-target">Mulai (${maxItems})</button>`;

      if (!sess.is_active) {
        tone = "slate";
        metaText = statusData.status === "COMPLETED" ? "Selesai" : "Ditutup";
        primaryBtn = statusData.status === "COMPLETED"
          ? `<button type="button" data-action="start" class="w-full duo-btn duo-btn-ghost text-xs py-3 px-4 tap-target">Lihat Hasil</button>`
          : `<p class="text-xs font-bold text-wolf text-center py-1">Ditutup guru.</p>`;
      } else if (statusData.status === "COMPLETED") {
        tone = "green";
        metaText = statusData.final_mastery !== null && statusData.final_mastery !== undefined
          ? `Selesai · ${Math.round(Number(statusData.final_mastery) * 100)}%`
          : "Selesai";
        primaryBtn = `<button type="button" data-action="start" class="w-full duo-btn duo-btn-blue text-xs py-3 px-4 tap-target">Lihat Hasil</button>`;
      } else if (statusData.status === "IN_PROGRESS") {
        tone = "blue";
        const pct = Math.min(100, Math.round(((statusData.current_sequence || 0) / maxItems) * 100));
        metaText = `Soal ${statusData.current_sequence}/${maxItems}`;
        progressHtml = `<div class="lt-progress-track"><div class="lt-progress-fill bg-macaw spring-bar" style="width:${pct}%"></div></div>`;
        primaryBtn = `<button type="button" data-action="start" class="w-full duo-btn duo-btn-green text-xs py-3 px-4 tap-target">Lanjutkan</button>`;
      }

      const card = document.createElement("article");
      card.className = `lt-card lt-card-${tone} acc-item`;
      card.dataset.open = "false";
      card.innerHTML = `
        <div class="lt-banner lt-banner-${tone} py-4 px-5">
          <span class="wm-num wm-num-sm lt-tabular" aria-hidden="true">${sess.session_number}</span>
          ${typeof ltVec === "function" ? ltVec(vecs[i % vecs.length], "vec-banner vec-sz-md text-white") : ""}
          <div class="relative z-10 flex items-center justify-between gap-2">
            <h4 class="font-display font-extrabold text-lg sm:text-xl text-white leading-snug">${escapeHtml(sess.title)}</h4>
            ${hasReset ? `<button type="button" class="acc-trigger hdr-acc-btn" aria-expanded="false"><span>Opsi</span><span class="acc-chev">&#9662;</span></button>` : ""}
          </div>
          <p class="relative z-10 text-xs font-extrabold text-white/90 mt-1 lt-tabular">${escapeHtml(metaText)}</p>
        </div>
        ${hasReset ? `
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="lt-dropdown-surface lt-dropdown-${tone} flex items-center justify-between gap-2">
              <span class="text-xs font-bold text-wolf">Mulai ulang?</span>
              <button type="button" data-action="reset" class="duo-btn duo-btn-red text-xs py-1.5 px-3">&#8634; Ulangi</button>
            </div>
          </div>
        </div>` : ""}
        <div class="lt-p-card space-y-3 bg-polar">
          ${progressHtml}
          ${primaryBtn}
        </div>
      `;
      card.querySelectorAll('[data-action="start"]').forEach(btn => {
        btn.onclick = () => startSessionQuiz(sess.id);
      });
      card.querySelectorAll('[data-action="reset"]').forEach(btn => {
        btn.onclick = () => resetAndStartSession(sess.id);
      });
      container.appendChild(card);
    }
  } catch (err) {
    console.error(err);
    container.innerHTML = `<div class="lt-card lt-card-red p-5 text-center text-xs font-extrabold text-cardinal-shade">Gagal memuat sesi. Periksa koneksi.</div>`;
  }
}

// Server answers 409 when the session was deactivated by the teacher (e.g. mid-quiz)
let sessionClosedNotice = "";

function handleSessionClosed() {
  sessionClosedNotice = "Sesi yang kamu buka sudah ditutup guru. Silakan kerjakan sesi yang sedang aktif.";
  localStorage.removeItem("logitrace_active_session_id");
  loadClassroomSessions();
}

async function startSessionQuiz(sessionId) {
  activeSessionId = sessionId;
  localStorage.setItem("logitrace_active_session_id", sessionId);
  lastSubmitResult = null;
  consecutiveKcErrors = {};
  loadPersistedSessionStats();
  await fetchNextQuestion();
}

function resetAndStartSession(sessionId) {
  openConfirmModal({
    title: "Ulangi dari Soal 1?",
    body: "Progres pengerjaanmu pada sesi ini akan dimulai kembali dari Soal 1.",
    okLabel: "Ya, Mulai Ulang",
    onConfirm: async () => {
      try {
        const resp = await fetch(`${API_BASE}/api/sessions/${sessionId}/reset-student/${currentStudentCode}`, { method: "POST" });
        if (!resp.ok) throw new Error("Gagal mereset sesi siswa");
        activeSessionId = sessionId;
        localStorage.setItem("logitrace_active_session_id", sessionId);
        totalHintsUsed = 0;
        lastReportedMastery = null;
        lastSubmitResult = null;
        consecutiveKcErrors = {};
        localStorage.removeItem(getHintStorageKey(currentStudentCode, sessionId));
        localStorage.removeItem(getMasteryStorageKey(currentStudentCode, sessionId));
        await fetchNextQuestion();
      } catch (e) {
        showQuizError("Gagal mereset sesi. Silakan coba lagi.");
      }
    }
  });
}

function restartActiveAttempt() {
  resetAndStartSession(activeSessionId);
}

// ---- Leaving the app (tab switch, other app, screen off) while a question is on screen ----
// Only visibility is reported; nothing about what the student did elsewhere.
const FOCUS_NOTICE_MIN_MS = 3000;
let focusHiddenAt = null;

function sendFocusEvent(state, awayMs) {
  if (!currentStudentCode) return;
  const body = JSON.stringify({
    student_code: currentStudentCode,
    state,
    item_id: (typeof currentTestItemId === "function" && currentTestItemId())
      || (currentItem && currentItem.item_id !== "COMPLETED" ? currentItem.item_id : null),
    session_id: (typeof currentTestItemId === "function" && currentTestItemId()) ? null : activeSessionId,
    client_away_ms: awayMs === undefined ? null : Math.round(awayMs)
  });
  // A hidden page may be frozen before fetch finishes; sendBeacon survives that.
  if (state === "hidden" && navigator.sendBeacon) {
    navigator.sendBeacon(`${API_BASE}/api/quiz/focus`, new Blob([body], { type: "application/json" }));
    return;
  }
  fetch(`${API_BASE}/api/quiz/focus`, {
    method: "POST", headers: { "Content-Type": "application/json" }, body, keepalive: true
  }).catch(() => {});
}

function showFocusNotice(awayMs) {
  const box = document.getElementById("focus-notice");
  const text = document.getElementById("focus-notice-text");
  if (!box || !text) return;
  text.textContent = `Kamu keluar dari LogiTrace selama ${Math.round(awayMs / 1000)} detik. Ini tercatat dan terlihat oleh guru.`;
  box.classList.remove("hidden");
  clearTimeout(showFocusNotice._t);
  showFocusNotice._t = setTimeout(() => box.classList.add("hidden"), 6000);
}

document.addEventListener("visibilitychange", () => {
  const onQuiz = ["screen-quiz", "screen-test"].some(id => {
    const el = document.getElementById(id);
    return el && !el.classList.contains("hidden");
  });
  if (document.visibilityState === "hidden") {
    if (!onQuiz || !currentStudentCode) return;
    focusHiddenAt = Date.now();
    sendFocusEvent("hidden");
  } else if (focusHiddenAt !== null) {
    const away = Date.now() - focusHiddenAt;
    focusHiddenAt = null;
    sendFocusEvent("visible", away);
    if (away >= FOCUS_NOTICE_MIN_MS) showFocusNotice(away);
  }
});

function showQuizError(msg) {
  const errEl = document.getElementById("quiz-error-banner");
  const textEl = document.getElementById("quiz-error-text");
  if (!errEl || !textEl) return;
  textEl.textContent = msg;
  errEl.classList.remove("hidden");
}

async function fetchNextQuestion() {
  showScreen("screen-quiz");
  selectedChoice = null;
  isAnswerLocked = false;
  hintUsed = false;
  hintLevel = 0;

  const submitBtn = document.getElementById("btn-submit");
  submitBtn.disabled = true;
  submitBtn.innerHTML = `<span>Cek Jawaban</span>`;

  document.getElementById("hint-panel").classList.add("hidden");
  document.getElementById("hint-status-pill").classList.add("hidden");
  hintCache = {};
  resetHintLevelButtons();
  [1, 2, 3].forEach(lvl => {
    const bodyEl = document.getElementById(`hint-body-${lvl}`);
    if (bodyEl) bodyEl.textContent = `Ketuk untuk membuka petunjuk Lv ${lvl}.`;
  });

  try {
    const url = `${API_BASE}/api/quiz/${currentStudentCode}/next?session_id=${encodeURIComponent(activeSessionId)}`;
    const resp = await fetch(url);
    if (!resp.ok) {
      if (resp.status === 409) {
        handleSessionClosed();
        return;
      }
      if (resp.status === 404) {
        logoutStudent();
        return;
      }
      throw new Error("Gagal mengambil soal berikutnya");
    }
    const data = await resp.json();

    if (data.is_completed) {
      currentItem = data;
      await showSummary();
      return;
    }

    currentItem = data;
    renderQuestion(data);
    if ((consecutiveKcErrors[data.primary_kc] || 0) >= 2) {
      document.getElementById("hint-panel").classList.remove("hidden");
      toggleHintLevel(1, true);
    }
    questionStartTime = Date.now();
  } catch (err) {
    console.error(err);
    showQuizError("Gangguan koneksi ke server LogiTrace. Coba muat ulang atau periksa jaringan lab.");
  }
}

function renderQuestion(item) {
  const seq = item.sequence_number;
  const maxSeq = item.max_items || 20;

  if (seq > maxSeq || item.is_completed) {
    showSummary();
    return;
  }

  if (window.LtMascot) LtMascot.resume("#quiz-mascot");

  document.getElementById("label-sequence").textContent = `${seq}/${maxSeq}`;
  const progressPercent = Math.min(100, Math.max(5, Math.round(((seq - 1) / maxSeq) * 100)));
  document.getElementById("progress-bar").style.width = `${progressPercent}%`;

  const badgeStage = document.getElementById("badge-stage");
  if (item.is_calibration) {
    badgeStage.textContent = "Pemetaan Awal";
    badgeStage.className = "hidden sm:inline-block px-2.5 py-1 rounded-xl text-[11px] font-extrabold bg-macaw-soft text-macaw-shade";
  } else {
    badgeStage.textContent = "Adaptif ZPD";
    badgeStage.className = "hidden sm:inline-block px-2.5 py-1 rounded-xl text-[11px] font-extrabold bg-feather-soft text-feather-shade";
  }

  document.getElementById("text-kc-name").textContent = item.kc_name || item.primary_kc;

  const diffBadge = document.getElementById("badge-diff");
  if (item.difficulty === 1) {
    diffBadge.textContent = "Mudah";
    diffBadge.className = "px-3 py-1 rounded-xl text-xs font-extrabold bg-feather-soft text-feather-shade";
  } else if (item.difficulty === 2) {
    diffBadge.textContent = "Sedang";
    diffBadge.className = "px-3 py-1 rounded-xl text-xs font-extrabold bg-macaw-soft text-macaw-shade";
  } else {
    diffBadge.textContent = "Sulit";
    diffBadge.className = "px-3 py-1 rounded-xl text-xs font-extrabold bg-fox-soft text-fox";
  }

  document.getElementById("question-prompt").innerHTML = renderInlineCode(item.prompt_text);

  const optContainer = document.getElementById("options-container");
  optContainer.innerHTML = "";

  const keys = ["A", "B", "C", "D"];
  keys.forEach(k => {
    if (!item.options[k]) return;
    const optCard = document.createElement("button");
    optCard.type = "button";
    optCard.dataset.choice = k;
    optCard.setAttribute("aria-pressed", "false");
    optCard.className = "mc-opt";
    optCard.onclick = () => selectOption(k, optCard);

    optCard.innerHTML = `
      <span class="opt-key">${k}</span>
      <span class="text-sm sm:text-base font-bold text-eel leading-snug">${renderInlineCode(item.options[k])}</span>
    `;
    optContainer.appendChild(optCard);
  });
}

function selectOption(key, element) {
  if (isAnswerLocked) return;
  selectedChoice = key;

  document.querySelectorAll("#options-container .mc-opt").forEach(el => {
    el.classList.remove("is-selected");
    el.setAttribute("aria-pressed", "false");
  });
  element.classList.add("is-selected");
  element.setAttribute("aria-pressed", "true");
  document.getElementById("btn-submit").disabled = false;
}

function resetHintLevelButtons() {
  if (typeof ltCloseAccGroup === "function") ltCloseAccGroup("stu-hints");
  document.querySelectorAll(".lt-hint-row").forEach(row => {
    row.dataset.open = "false";
    const btn = row.querySelector(".btn-hint-lvl");
    if (btn) btn.setAttribute("aria-expanded", "false");
  });
}

function toggleHintLevel(level, forceOpen) {
  const row = document.querySelector(`.lt-hint-row[data-hint-level="${level}"]`);
  if (!row) return;
  const open = typeof forceOpen === "boolean" ? forceOpen : row.dataset.open !== "true";
  if (typeof ltSetAccOpen === "function") ltSetAccOpen(row, open);
  else row.dataset.open = open ? "true" : "false";
  if (open && !hintCache[level]) {
    loadHint(level);
  }
  if (open && window.LtMascot && !isAnswerLocked) {
    LtMascot.react("#quiz-mascot", "inspect", 3800);
  }
}

async function loadHint(level) {
  if (!currentItem || isAnswerLocked) return;
  const hintBody = document.getElementById(`hint-body-${level}`) || document.getElementById("hint-body");
  hintBody.textContent = `Memuat petunjuk Lv ${level}...`;

  try {
    const resp = await fetch(`${API_BASE}/api/quiz/hint`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        student_code: currentStudentCode,
        item_id: currentItem.item_id,
        requested_level: level,
        session_id: currentItem.session_id || null
      })
    });

    if (!resp.ok) throw new Error("Gagal mengambil petunjuk");
    const data = await resp.json();

    hintCache[level] = data.hint_text;
    hintBody.textContent = data.hint_text;
    if (!hintUsed) {
      totalHintsUsed++;
      savePersistedSessionStats();
    }
    hintUsed = true;
    hintLevel = level;
    document.getElementById("hint-status-pill").classList.remove("hidden");
  } catch (err) {
    console.error(err);
    hintBody.textContent = "Petunjuk belum termuat. Ketuk sekali lagi.";
  }
}

document.getElementById("btn-toggle-hint").onclick = () => {
  document.getElementById("hint-panel").classList.toggle("hidden");
};

document.getElementById("btn-submit").onclick = async () => {
  if (!selectedChoice || !currentItem || isAnswerLocked) return;

  primeFeedbackAudio();
  const responseTimeMs = Date.now() - (questionStartTime || Date.now());
  const btn = document.getElementById("btn-submit");
  btn.disabled = true;
  btn.textContent = "Memeriksa...";
  document.getElementById("quiz-error-banner").classList.add("hidden");

  try {
    const payload = {
      student_code: currentStudentCode,
      item_id: currentItem.item_id,
      choice: selectedChoice,
      session_id: activeSessionId,
      response_time_ms: responseTimeMs,
      used_hint: hintUsed,
      hint_level: hintLevel
    };

    const resp = await fetch(`${API_BASE}/api/quiz/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    });

    if (resp.status === 409) {
      handleSessionClosed();
      return;
    }
    if (!resp.ok) throw new Error("Gagal mengirim jawaban");
    const result = await resp.json();
    isAnswerLocked = true;
    lastSubmitResult = result;
    showFeedback(result);
  } catch (err) {
    console.error(err);
    showQuizError("Gagal memproses jawaban. Coba tekan Cek Jawaban sekali lagi.");
    btn.disabled = false;
    btn.innerHTML = `<span>Cek Jawaban</span>`;
  }
};

function showFeedback(result) {
  const banner = document.getElementById("feedback-banner");
  const iconBox = document.getElementById("fb-icon-container");
  const title = document.getElementById("fb-title");
  const subtitle = document.getElementById("fb-subtitle");
  const nextBtn = document.getElementById("btn-next-question");
  const deltaElem = document.getElementById("fb-delta-m");

  // Highlight option cards
  document.querySelectorAll("#options-container .mc-opt").forEach(el => {
    const c = el.dataset.choice;
    el.disabled = true;
    el.classList.remove("is-selected");
    if (c === result.correct_choice) {
      el.classList.add("is-correct");
    } else if (c === selectedChoice && !result.is_correct) {
      el.classList.add("is-wrong");
    }
  });

  // Update top progress bar smoothly upon submission
  const maxSeq = currentItem ? (currentItem.max_items || 20) : 20;
  const completedSeq = result.sequence_number || (currentItem ? currentItem.sequence_number : 1);
  document.getElementById("progress-bar").style.width = `${Math.min(100, Math.round((completedSeq / maxSeq) * 100))}%`;

  playFeedbackSound(Boolean(result.is_correct));

  if (result.is_correct) {
    if (currentItem && currentItem.primary_kc) {
      consecutiveKcErrors[currentItem.primary_kc] = 0;
    }
    const praiseIdx = (completedSeq - 1) % PRAISE_TITLES.length;
    banner.className = "fixed inset-x-0 bottom-0 z-50 border-t-2 border-feather bg-feather-soft px-4 py-5 banner-slide";
    iconBox.className = "w-7 h-7 rounded-full bg-feather flex items-center justify-center shrink-0 text-white";
    iconBox.innerHTML = CHECK_SVG;
    title.className = "font-display text-2xl font-extrabold leading-tight text-feather-shade";
    title.textContent = PRAISE_TITLES[praiseIdx];
    subtitle.className = "text-sm font-bold text-eel mt-0.5";
    subtitle.textContent = hintUsed ? "Bagus — terselesaikan dengan bantuan petunjuk!" : "Dijawab mandiri tanpa petunjuk!";
    nextBtn.className = "w-full duo-btn duo-btn-green py-3.5 px-6 tap-target";
    nextBtn.innerHTML = `<span>${result.is_completed ? "Lihat Perayaan" : "Lanjut"}</span>`;
    if (window.LtMascot) {
      LtMascot.react("#fb-mascot", "happy");
      LtMascot.react("#quiz-mascot", "happy");
    }
  } else {
    if (currentItem && currentItem.primary_kc) {
      consecutiveKcErrors[currentItem.primary_kc] = (consecutiveKcErrors[currentItem.primary_kc] || 0) + 1;
    }
    const retryIdx = (completedSeq - 1) % RETRY_TITLES.length;
    banner.className = "fixed inset-x-0 bottom-0 z-50 border-t-2 border-cardinal bg-cardinal-soft px-4 py-5 banner-slide";
    iconBox.className = "w-7 h-7 rounded-full bg-cardinal flex items-center justify-center shrink-0 text-white";
    iconBox.innerHTML = CROSS_SVG;
    title.className = "font-display text-2xl font-extrabold leading-tight text-cardinal-shade";
    title.textContent = RETRY_TITLES[retryIdx];
    subtitle.className = "text-sm font-extrabold text-cardinal-shade mt-0.5";
    subtitle.textContent = `Jawaban yang benar: Pilihan ${result.correct_choice}`;
    nextBtn.className = "w-full duo-btn duo-btn-red py-3.5 px-6 tap-target";
    nextBtn.innerHTML = `<span>${result.is_completed ? "Lihat Hasil" : "Paham, Lanjut"}</span>`;
    if (window.LtMascot) {
      LtMascot.react("#fb-mascot", "thinking");
      LtMascot.react("#quiz-mascot", "thinking");
    }
  }

  if (result.is_rapid_guess) {
    // Answered faster than the item can be read: not counted toward mastery
    subtitle.className = "text-sm font-extrabold text-bee-shade mt-0.5";
    subtitle.textContent = "Jawabanmu terlalu cepat, jadi tidak dihitung ke penguasaan. Baca soal dan pilihannya dulu, ya.";
  }

  lastReportedMastery = result.mastery_after;
  savePersistedSessionStats();

  document.getElementById("fb-p-hat").textContent = `${(result.predicted_p * 100).toFixed(0)}%`;
  document.getElementById("fb-mastery-shift").textContent = `${result.mastery_before.toFixed(2)} → ${result.mastery_after.toFixed(2)}`;

  if (result.mastery_delta >= 0) {
    deltaElem.textContent = `+${result.mastery_delta.toFixed(3)}`;
    deltaElem.className = "font-num text-xs font-bold tabular-nums px-2.5 py-1 rounded-full bg-polar text-feather-shade border border-feather/30";
  } else {
    deltaElem.textContent = `${result.mastery_delta.toFixed(3)}`;
    deltaElem.className = "font-num text-xs font-bold tabular-nums px-2.5 py-1 rounded-full bg-polar text-cardinal-shade border border-cardinal/30";
  }

  document.getElementById("fb-explanation").textContent = result.explanation || "Teruskan latihanmu untuk memperkuat konsep ini!";

  document.getElementById("quiz-dock").classList.add("hidden");
  banner.classList.remove("hidden");
}

document.getElementById("btn-next-question").onclick = () => {
  stopAllFeedbackAudio();
  document.getElementById("feedback-banner").classList.add("hidden");
  if (window.LtMascot) LtMascot.resume("#quiz-mascot");
  const btn = document.getElementById("btn-submit");
  btn.innerHTML = `<span>Cek Jawaban</span>`;

  const maxSeq = currentItem ? (currentItem.max_items || 20) : 20;
  const doneByResult = lastSubmitResult && lastSubmitResult.is_completed;
  const doneBySeq = currentItem && (currentItem.sequence_number >= maxSeq || currentItem.is_completed);

  if (doneByResult || doneBySeq) {
    showSummary();
  } else {
    fetchNextQuestion();
  }
};

function spawnConfetti() {
  const layer = document.getElementById("confetti-layer");
  layer.innerHTML = "";
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    return;
  }
  const colors = ["#FFC800", "#1CB0F6", "#FF9600", "#FF4B4B", "#CE82FF", "#89E219", "#FFFFFF"];
  for (let i = 0; i < 65; i++) {
    const piece = document.createElement("div");
    piece.className = "confetti-piece";
    piece.style.left = `${Math.random() * 100}vw`;
    piece.style.background = colors[i % colors.length];
    piece.style.animationDuration = `${2.0 + Math.random() * 1.8}s`;
    piece.style.animationDelay = `${Math.random() * 0.9}s`;
    layer.appendChild(piece);
    setTimeout(() => piece.remove(), 4800);
  }
}

async function showSummary() {
  showScreen("screen-summary");
  spawnConfetti();
  if (window.LtMascot) LtMascot.react("#summary-mascot", "happy");

  const cached = sessionStatusCache[activeSessionId] || {};
  let maxItems = (currentItem && currentItem.max_items) || cached.max_items || 20;
  let finalMastery = lastReportedMastery !== null ? lastReportedMastery : cached.final_mastery;

  // Fetch fresh status if mastery isn't loaded yet (e.g. clicking "Lihat Hasil" directly)
  if ((finalMastery === null || finalMastery === undefined) && currentStudentCode && activeSessionId) {
    try {
      const resp = await fetch(`${API_BASE}/api/sessions/${activeSessionId}/student/${currentStudentCode}/status`);
      if (resp.ok) {
        const st = await resp.json();
        sessionStatusCache[activeSessionId] = st;
        if (st.final_mastery !== null && st.final_mastery !== undefined) {
          finalMastery = st.final_mastery;
        }
        if (st.max_items) maxItems = st.max_items;
      }
    } catch (e) {}
  }

  document.getElementById("sum-student").textContent = `${currentStudentCode} (XI TKJ 1)`;
  document.getElementById("sum-total-items").textContent = `${maxItems} Soal`;
  document.getElementById("sum-hints").textContent = `${totalHintsUsed} kali`;
  document.getElementById("sum-avg-mastery").textContent = (finalMastery !== null && finalMastery !== undefined)
    ? Number(finalMastery).toFixed(2)
    : "Tuntas";
}

document.getElementById("login-form").addEventListener("submit", loginStudent);
document.getElementById("login-class-code").addEventListener("input", (e) => {
  e.target.value = e.target.value.toUpperCase();
});
updateSoundToggleButton();
initStudentDropdown();

(async function bootStudent() {
  try {
    const resp = await _rawFetch(`${API_BASE}/api/auth/student/me`);
    if (resp.ok) {
      const me = await resp.json();
      enterAsStudent(me.student_code, me);
      return;
    }
    const data = await resp.json().catch(() => ({}));
    showScreen("screen-login");
    if (data.detail === "DEVICE_REPLACED") showLoginError(LOGOUT_MESSAGES.DEVICE_REPLACED);
  } catch (e) {
    showScreen("screen-login");
    showLoginError("Tidak bisa terhubung ke server LogiTrace.");
  }
})();
