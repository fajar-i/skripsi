let currentSummaryData = null;
let activeManageTab = "cards";
const MANAGE_TAB_ORDER = ["cards", "materi", "labeler", "reset"];

// Compatibility helpers
function openManageView(tab = "cards") {
  if (tab === "materi") { navigateTeacher("praktik", { sessionId: currentSessionId }); return; }
  if (tab === "labeler") { navigateTeacher("review"); return; }
  navigateTeacher("siswa");
}
function openManageModal() { openManageView("cards"); }
function closeManageModal() { goNavBack(); }
function switchManageTab(tab) { openManageView(tab); }

// ---------- Inline Summary Tab (inside Stasiun Formatif) ----------
function openSummaryModal() {
  navigateTeacher("formatif", { sessionId: currentSessionId });
  switchTeacherTab("ringkasan");
}

function closeSummaryModal() {
  switchTeacherTab("topik");
}

async function loadSummaryInline() {
  const loading = document.getElementById("summary-loading");
  const content = document.getElementById("summary-content");
  if (!loading || !content) return;
  loading.classList.remove("hidden");
  loading.innerHTML = `
    <div class="w-9 h-9 border-4 border-swan border-t-feather rounded-full animate-spin"></div>
    <p class="text-xs font-sans font-bold text-wolf">Memuat ringkasan...</p>
  `;
  content.classList.add("hidden");

  try {
    const url = currentSessionId
      ? `${API_BASE}/api/teacher/session-summary?session_id=${encodeURIComponent(currentSessionId)}`
      : `${API_BASE}/api/teacher/session-summary`;
    const res = await fetch(url);
    if (!res.ok) throw new Error("Gagal mengambil ringkasan sesi");
    currentSummaryData = await res.json();
    renderSessionSummary(currentSummaryData);
  } catch (err) {
    showToast("Gagal memuat ringkasan: " + err.message, "error");
    loading.innerHTML = `
      <div class="text-center text-cardinal-shade p-4 space-y-1">
        <p class="font-display text-lg font-extrabold">Gagal memuat</p>
        <p class="text-xs text-wolf font-sans font-bold">${escapeHtml(err.message)}</p>
      </div>
    `;
  }
}

const WEAK_TOPIC_MAX = 0.55;
const STRONG_TOPIC_MIN = 0.75;

function isTeacherGroup(pt) {
  return String(pt.tutor_student_code || "").startsWith("Guru");
}

function humanizeNarrative(text) {
  return String(text || "")
    .replace(/m\s*=\s*(0?\.\d+|1(?:\.0+)?)/g, (_, v) => pct(parseFloat(v)))
    .replace(/\bKC\b/g, "topik")
    .replace(/peserta didik/g, "siswa");
}

function renderSessionSummary(data) {
  document.getElementById("summary-loading").classList.add("hidden");
  document.getElementById("summary-content").classList.remove("hidden");

  document.getElementById("sum-session-line").textContent = `${data.session_title} · ${data.class_rombel}`;

  const total = data.total_students || 0;
  const done = data.completed_students || 0;
  const started = done + (data.in_progress_students || 0);
  document.getElementById("sum-completion").textContent = `${done}/${total}`;
  document.getElementById("sum-completion-sub").textContent = data.in_progress_students
    ? `${data.in_progress_students} aktif` : "Selesai";
  document.getElementById("sum-accuracy").textContent = pct(data.accuracy_rate || 0);
  document.getElementById("sum-total-resp").textContent = `${data.total_responses} soal`;

  const avgEl = document.getElementById("sum-avg-mastery");
  const avgLvl = document.getElementById("sum-avg-level");
  if (data.total_responses > 0) {
    const lvl = masteryLevel(data.class_avg_mastery);
    avgEl.textContent = pct(data.class_avg_mastery);
    avgEl.className = `lt-kpi-num ${lvl.text}`;
    avgLvl.textContent = lvl.label;
  } else {
    avgEl.textContent = "—";
    avgEl.className = "lt-kpi-num text-wolf";
    avgLvl.textContent = "Kelas";
  }

  const warn = document.getElementById("sum-coverage-warning");
  if (total > 0 && started / total < 0.5) {
    warn.classList.remove("hidden");
    warn.innerHTML = `<span aria-hidden="true">&#9888;</span><span>Baru ${started}/${total} siswa mengerjakan.</span>`;
  } else {
    warn.classList.add("hidden");
  }

  const weak = (data.bottlenecks || []).filter(b => b.avg_mastery < WEAK_TOPIC_MAX);
  const btnBox = document.getElementById("sum-bottlenecks-list");
  if (weak.length === 0) {
    btnBox.innerHTML = `<p class="text-xs font-bold text-wolf">Tidak ada topik lemah.</p>`;
  } else {
    btnBox.innerHTML = weak.map(b => {
      const lvl = masteryLevel(b.avg_mastery);
      return `
        <div class="flex items-center justify-between gap-3 p-3 rounded-2xl border-2 border-cardinal/30 bg-polar">
          <div class="min-w-0">
            <p class="text-xs sm:text-sm font-extrabold text-eel truncate">${escapeHtml(b.kc_name)}</p>
            <p class="text-[11px] font-bold text-wolf">${b.struggling_count}/${b.student_count} belum paham</p>
          </div>
          <span class="font-num font-bold text-base lt-tabular shrink-0 ${lvl.text}">${pct(b.avg_mastery)}</span>
        </div>`;
    }).join("");
  }

  const strong = (data.strengths || []).filter(s => s.avg_mastery >= STRONG_TOPIC_MIN);
  document.getElementById("sum-strengths-list").innerHTML = strong.length
    ? strong.map(s => `<span class="px-3 py-1 rounded-full bg-polar text-feather-shade text-xs font-extrabold border-2 border-feather/30 lt-tabular">&#10003; ${escapeHtml(s.kc_name)} · ${pct(s.avg_mastery)}</span>`).join("")
    : `<span class="text-xs font-bold text-wolf">Belum ada.</span>`;

  const peerBox = document.getElementById("sum-peer-tutoring-cards");
  const groups = data.peer_tutoring_recommendations || [];
  if (groups.length === 0) {
    peerBox.innerHTML = `<p class="text-xs font-bold text-wolf">Belum diperlukan.</p>`;
  } else {
    const chip = (code, cls) => `<span class="px-2 py-0.5 rounded-lg font-num text-xs font-bold ${cls}">${escapeHtml(code)}</span>`;
    peerBox.innerHTML = groups.map((pt, i) => {
      const mentees = pt.mentee_student_codes.map(c => chip(c, "bg-bee-soft text-eel border border-bee/60")).join("");
      const teacher = isTeacherGroup(pt);
      const leader = teacher
        ? `<span class="px-2 py-0.5 rounded-lg text-xs font-extrabold bg-cardinal-soft text-cardinal-shade border border-cardinal/30">Guru</span>`
        : `${chip(pt.tutor_student_code, "bg-feather-soft text-feather-shade border border-feather/40")}`;
      return `
        <article class="relative overflow-hidden px-3 py-2 rounded-xl border-2 ${teacher ? "border-cardinal/30" : "border-swan"} bg-polar flex flex-wrap items-center justify-between gap-2">
          <span class="wm-num-light" style="font-size:48px;bottom:-14px;right:-2px" aria-hidden="true">${i + 1}</span>
          <p class="relative z-10 text-xs font-extrabold text-eel truncate min-w-0 flex-1">${escapeHtml(pt.kc_name)}</p>
          <div class="relative z-10 flex flex-wrap items-center gap-1 shrink-0">
            ${leader}
            <span class="text-hare font-extrabold text-xs" aria-hidden="true">&rarr;</span>
            ${mentees}
          </div>
        </article>`;
    }).join("");
  }

  const narrativeBox = document.getElementById("sum-narrative-text");
  narrativeBox.innerHTML = "";
  humanizeNarrative(data.narrative_summary).split(/\n\n+/).forEach(p => {
    if (!p.trim()) return;
    const pEl = document.createElement("p");
    pEl.textContent = p.trim();
    narrativeBox.appendChild(pEl);
  });
}

function buildSummaryExportText(includeTimestamp) {
  const d = currentSummaryData;
  const tsLine = includeTimestamp ? `Waktu ekspor: ${new Date().toLocaleString("id-ID")}\n` : "";
  const weak = (d.bottlenecks || []).filter(b => b.avg_mastery < WEAK_TOPIC_MAX);
  const groups = (d.peer_tutoring_recommendations || []).map((pt, i) => {
    const leader = isTeacherGroup(pt) ? "Guru (bimbingan langsung)" : `${pt.tutor_student_code} (${pct(pt.tutor_mastery)})`;
    return `Kelompok ${i + 1} - ${pt.kc_name}\n  Pengajar : ${leader}\n  Dibantu  : ${pt.mentee_student_codes.join(", ")}`;
  });
  return (
    `RINGKASAN KELAS - LOGITRACE\n` +
    `Sesi: ${d.session_title} (${d.class_rombel})\n` +
    tsLine +
    `Selesai: ${d.completed_students} dari ${d.total_students} siswa\n` +
    `Jawaban benar: ${pct(d.accuracy_rate)} dari ${d.total_responses} soal\n` +
    `Penguasaan rata-rata: ${pct(d.class_avg_mastery)} (${masteryLevel(d.class_avg_mastery).label})\n\n` +
    `TOPIK PERLU DIULANG\n` +
    (weak.length ? weak.map(b => `- ${b.kc_name}: ${pct(b.avg_mastery)}, ${b.struggling_count} dari ${b.student_count} siswa belum paham`).join("\n") : "- Tidak ada") +
    `\n\nKELOMPOK BELAJAR PERTEMUAN BERIKUTNYA\n` +
    (groups.length ? groups.join("\n\n") : "- Tidak diperlukan") +
    `\n\nCATATAN\n${humanizeNarrative(d.narrative_summary)}\n`
  );
}

function downloadSummaryFile() {
  if (!currentSummaryData) return;
  const blob = new Blob([buildSummaryExportText(true)], { type: "text/plain;charset=utf-8" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = `LogiTrace_Ringkasan_${currentSummaryData.session_id}.txt`;
  a.click();
  URL.revokeObjectURL(a.href);
  showToast("Terunduh!", "success");
}

// ---------- Daftar soal yang dipakai di sesi ini + success rate ----------
let sessionItemsStatsData = null;
let sessionItemsSortMode = "rate"; // "rate" | "attempts" | "difficulty"
let sessionItemsKcFilter = "all";
let sessionItemsLoadedForId = null;

function setSessionItemsSort(mode) {
  if (mode !== "rate" && mode !== "attempts" && mode !== "difficulty") return;
  sessionItemsSortMode = mode;
  document.querySelectorAll("[data-ses-item-sort]").forEach(btn => {
    btn.setAttribute("aria-pressed", btn.dataset.sesItemSort === mode ? "true" : "false");
  });
  renderSessionItemStats();
}

function setSessionItemsKcFilter(kcId) {
  sessionItemsKcFilter = kcId || "all";
  renderSessionItemStats();
}

function populateSessionItemsKcFilter(items) {
  const sel = document.getElementById("session-items-kc-filter");
  if (!sel) return;
  const counts = new Map();
  items.forEach(it => {
    const entry = counts.get(it.primary_kc_id) || { id: it.primary_kc_id, name: it.primary_kc_name, n: 0 };
    entry.n += 1;
    counts.set(it.primary_kc_id, entry);
  });
  const sorted = [...counts.values()].sort((a, b) => a.name.localeCompare(b.name));
  if (sessionItemsKcFilter !== "all" && !counts.has(sessionItemsKcFilter)) {
    sessionItemsKcFilter = "all";
  }
  sel.innerHTML = `<option value="all">Semua topik (${items.length})</option>` +
    sorted.map(k => `<option value="${escapeHtml(k.id)}">${escapeHtml(k.name)} (${k.n})</option>`).join("");
  sel.value = sessionItemsKcFilter;
}

async function loadSessionItemStats() {
  const listEl = document.getElementById("session-items-stats-list");
  const sumEl = document.getElementById("session-items-summary");
  const badge = document.getElementById("tab-badge-ses-soal");
  if (!currentSessionId) {
    if (sumEl) sumEl.textContent = "Pilih sesi terlebih dahulu.";
    if (listEl) listEl.innerHTML = "";
    if (badge) badge.textContent = "0";
    return;
  }

  if (sessionItemsLoadedForId !== currentSessionId) {
    sessionItemsKcFilter = "all";
    sessionItemsLoadedForId = currentSessionId;
  }

  if (listEl && activeTeacherTab === "soal") {
    listEl.innerHTML = `<p class="text-xs font-bold text-wolf">Memuat...</p>`;
  }

  try {
    const res = await fetch(`${API_BASE}/api/teacher/sessions/${encodeURIComponent(currentSessionId)}/items-stats`);
    if (!res.ok) throw new Error("Gagal memuat daftar soal sesi");
    sessionItemsStatsData = await res.json();
    if (badge) badge.textContent = sessionItemsStatsData.total_items || 0;
    populateSessionItemsKcFilter(sessionItemsStatsData.items || []);
    renderSessionItemStats();
  } catch (err) {
    if (sumEl) sumEl.textContent = "Gagal memuat.";
    if (listEl) listEl.innerHTML = `<p class="text-xs font-bold text-cardinal-shade">Gagal: ${escapeHtml(err.message)}</p>`;
  }
}

function renderSessionItemStats() {
  const listEl = document.getElementById("session-items-stats-list");
  const sumEl = document.getElementById("session-items-summary");
  if (!listEl || !sessionItemsStatsData) return;

  const allItems = sessionItemsStatsData.items || [];
  const items = sessionItemsKcFilter === "all"
    ? [...allItems]
    : allItems.filter(it => it.primary_kc_id === sessionItemsKcFilter);

  if (sumEl) {
    if (sessionItemsKcFilter === "all") {
      sumEl.textContent = `${sessionItemsStatsData.total_items} soal · ${sessionItemsStatsData.total_attempts} jawaban`;
    } else {
      const att = items.reduce((acc, it) => acc + (it.attempts || 0), 0);
      sumEl.textContent = `${items.length}/${sessionItemsStatsData.total_items} soal · ${att} jawaban`;
    }
  }
  if (!items.length) {
    listEl.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">${
      allItems.length ? "Tidak ada soal pada topik ini." : "Belum ada soal yang dijawab di sesi ini."
    }</div>`;
    return;
  }

  if (sessionItemsSortMode === "attempts") {
    items.sort((a, b) => (b.attempts - a.attempts) || (a.success_rate - b.success_rate));
  } else if (sessionItemsSortMode === "difficulty") {
    items.sort((a, b) => ((b.difficulty_nominal || 0) - (a.difficulty_nominal || 0)) || (a.success_rate - b.success_rate) || (b.attempts - a.attempts));
  } else {
    items.sort((a, b) => (a.success_rate - b.success_rate) || (b.attempts - a.attempts));
  }

  listEl.innerHTML = items.map((it, idx) => {
    const lvl = masteryLevel(it.success_rate);
    const ratePct = pct(it.success_rate);
    const diffLabel = DIFFICULTY_LABELS[it.difficulty_nominal] || "—";
    const opts = Object.entries(it.options || {}).map(([k, v]) => {
      const isKey = String(k).toUpperCase() === String(it.correct_answer || "").toUpperCase();
      return `<li class="${isKey ? "text-feather-shade font-extrabold" : "text-eel font-bold"}"><b>${escapeHtml(k)}.</b> ${escapeHtml(v)}${isKey ? " &#10003;" : ""}</li>`;
    }).join("");
    const avgSec = it.avg_response_time_ms ? `${Math.round(it.avg_response_time_ms / 1000)} dtk` : "—";
    return `
      <article class="lt-card ${lvl.card} acc-item" data-open="false">
        <button type="button" class="acc-trigger relative w-full px-4 py-3 flex items-center justify-between gap-3 text-left cursor-pointer overflow-hidden" aria-expanded="false">
          <span class="wm-num-light lt-tabular" style="font-size:66px;bottom:-18px" aria-hidden="true">${idx + 1}</span>
          <div class="relative z-10 min-w-0 flex-1 space-y-1.5">
            <p class="text-xs sm:text-sm font-extrabold text-eel truncate">${escapeHtml(it.prompt_text)}</p>
            <div class="flex flex-wrap items-center gap-2">
              <div class="lt-progress-track max-w-xs flex-1" style="height:8px;min-width:90px">
                <div class="lt-progress-fill spring-bar" style="width:${Math.max(3, Math.round(it.success_rate * 100))}%;background:${lvl.hex}"></div>
              </div>
              <span class="px-2 py-0.5 rounded-full bg-snow border border-swan text-[10px] font-extrabold text-wolf">${escapeHtml(diffLabel)}</span>
            </div>
          </div>
          <div class="relative z-10 flex items-center gap-2 shrink-0 lt-tabular">
            <span class="text-[11px] font-extrabold text-wolf">${it.correct_count}/${it.attempts}</span>
            <span class="font-num font-bold text-sm sm:text-base ${lvl.text}">${ratePct}</span>
            <span class="acc-chev text-wolf">&#9662;</span>
          </div>
        </button>
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="lt-dropdown-surface lt-dropdown-neutral space-y-2.5">
              <p class="text-xs sm:text-sm font-bold text-eel leading-snug">${escapeHtml(it.prompt_text)}</p>
              <ul class="space-y-1 text-xs">${opts}</ul>
              <div class="flex flex-wrap gap-1.5 text-[11px] font-extrabold lt-tabular">
                <span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-eel">${escapeHtml(it.primary_kc_name)}</span>
                <span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-wolf">${escapeHtml(bloomText(it.bloom_level))}</span>
                <span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-wolf">${escapeHtml(diffLabel)}</span>
                <span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-wolf">Rerata ${avgSec}</span>
                ${it.hint_count > 0 ? `<span class="px-2 py-0.5 rounded-full bg-macaw-soft text-macaw-shade">${it.hint_count} pakai petunjuk</span>` : ""}
                ${it.rapid_guess_count > 0 ? `<span class="px-2 py-0.5 rounded-full bg-bee-soft text-fox">${it.rapid_guess_count} terlalu cepat</span>` : ""}
                ${it.is_calibration ? `<span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-wolf">Kalibrasi</span>` : ""}
              </div>
            </div>
          </div>
        </div>
      </article>`;
  }).join("");
}

// ---------- Shared helpers ----------
const BLOOM_LABELS = {
  C1: "Mengingat", C2: "Memahami", C3: "Menerapkan",
  C4: "Menganalisis", C5: "Mengevaluasi", C6: "Mencipta"
};
const DIFFICULTY_LABELS = { 1: "Mudah", 2: "Sedang", 3: "Sulit" };

function bloomText(code) {
  return code ? `${code} · ${BLOOM_LABELS[code] || ""}`.trim() : "—";
}

function kcName(kcId, fallback) {
  const kc = typeof KC_BY_ID !== "undefined" ? KC_BY_ID[kcId] : null;
  return kc ? kc.name : (fallback || kcId);
}

function formatSessionDate(iso) {
  if (!iso) return "";
  const d = new Date(/[zZ]|[+-]\d\d:\d\d$/.test(iso) ? iso : iso + "Z");
  if (isNaN(d)) return "";
  return d.toLocaleString("id-ID", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

function currentSessionLabel() {
  const s = sessionsList.find(x => x.id === currentSessionId);
  if (!s) return "—";
  const dup = sessionsList.filter(x => x.title === s.title).length > 1;
  return dup ? `${s.title} (${formatSessionDate(s.created_at)})` : s.title;
}

// ---------- Home: Daftar Sesi ----------
function renderCreateSessionKcPicker(selectedIds = null) {
  const pillsEl = document.getElementById("create-preset-pills");
  const gridEl = document.getElementById("create-kc-checkboxes");
  if (!gridEl) return;

  if (pillsEl) {
    const presets = Array.isArray(MEETING_PRESETS) ? MEETING_PRESETS : [];
    pillsEl.innerHTML = presets.map((p, idx) => `
      <button type="button" data-preset-idx="${idx}" class="px-2.5 py-1 rounded-full bg-polar border-2 border-swan hover:border-macaw text-[11px] font-extrabold text-eel cursor-pointer">
        ${escapeHtml(p.short_label || `P${p.session_number}`)}
      </button>`).join("") + `
      <button type="button" data-preset-all="1" class="px-2.5 py-1 rounded-full bg-polar border-2 border-swan hover:border-feather text-[11px] font-extrabold text-wolf cursor-pointer">
        Semua topik
      </button>`;

    pillsEl.querySelectorAll("[data-preset-idx]").forEach(btn => {
      btn.onclick = () => {
        const p = presets[Number(btn.dataset.presetIdx)];
        if (!p) return;
        const titleEl = document.getElementById("create-title");
        const numEl = document.getElementById("create-session-num");
        const maxEl = document.getElementById("create-max-items");
        if (titleEl) titleEl.value = p.title;
        if (numEl) numEl.value = p.session_number;
        if (maxEl) maxEl.value = p.max_items || 12;
        setCreateKcSelection(p.allowed_kc_ids || []);
      };
    });
    const allBtn = pillsEl.querySelector("[data-preset-all]");
    if (allBtn) allBtn.onclick = () => setCreateKcSelection(KC_KEYS);
  }

  const chosen = new Set(Array.isArray(selectedIds) && selectedIds.length ? selectedIds : KC_KEYS);
  gridEl.innerHTML = KC_META.map(k => `
    <label class="flex items-center gap-2 px-2.5 py-1.5 rounded-xl bg-polar border-2 border-swan text-xs font-bold text-eel cursor-pointer select-none">
      <input type="checkbox" name="create-kc" value="${escapeHtml(k.id)}" ${chosen.has(k.id) ? "checked" : ""} class="accent-macaw w-4 h-4 rounded">
      <span class="font-num text-[11px] text-wolf shrink-0">${escapeHtml(k.code)}</span>
      <span class="truncate" title="${escapeHtml(k.name)}">${escapeHtml(k.short || k.name)}</span>
    </label>`).join("");
}

function setCreateKcSelection(kcIds) {
  const set = new Set(kcIds || []);
  document.querySelectorAll('#create-kc-checkboxes input[name="create-kc"]').forEach(cb => {
    cb.checked = set.size === 0 || set.has(cb.value);
  });
}

function getCreateKcSelection() {
  const boxes = [...document.querySelectorAll('#create-kc-checkboxes input[name="create-kc"]')];
  if (!boxes.length) return null;
  const checked = boxes.filter(cb => cb.checked).map(cb => cb.value);
  if (checked.length === 0 || checked.length === boxes.length) return null;
  return checked;
}

function toggleCreateForm(forceState) {
  const wrap = document.getElementById("create-session-wrap");
  if (!wrap) return;
  const open = typeof forceState === "boolean" ? forceState : wrap.dataset.open !== "true";
  if (typeof ltSetAccOpen === "function") ltSetAccOpen(wrap, open);
  else wrap.dataset.open = open ? "true" : "false";
  if (open) {
    const nextNum = sessionsList.reduce((mx, s) => Math.max(mx, s.session_number || 0), 0) + 1;
    const boundedNum = Math.min(10, nextNum || 1);
    document.getElementById("create-session-num").value = boundedNum;
    const preset = (Array.isArray(MEETING_PRESETS) ? MEETING_PRESETS : []).find(p => p.session_number === boundedNum);
    renderCreateSessionKcPicker(preset ? preset.allowed_kc_ids : KC_KEYS);
    if (preset && !document.getElementById("create-title").value.trim()) {
      document.getElementById("create-title").value = preset.title;
      document.getElementById("create-max-items").value = preset.max_items || 12;
    }
    setTimeout(() => document.getElementById("create-title").focus(), 140);
  }
}

function renderSessionCardsInModal() {
  const container = document.getElementById("modal-session-cards");
  if (!container) return;

  if (sessionsList.length === 0) {
    container.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Belum ada sesi.</div>`;
    return;
  }

  const sorted = [...sessionsList].sort((a, b) =>
    (b.is_active - a.is_active) || (a.session_number - b.session_number) || String(a.created_at).localeCompare(String(b.created_at)));

  container.innerHTML = "";
  sorted.forEach(s => {
    const total = s.total_students || (s.completed_count + s.in_progress_count + s.not_started_count) || 1;
    const pDone = (s.completed_count / total) * 100;
    const pProg = (s.in_progress_count / total) * 100;
    const tone = s.is_active ? "green" : "slate";
    const scopeLabel = typeof formatKcScopeLabel === "function" ? formatKcScopeLabel(s.allowed_kc_ids) : "Semua topik";
    const scopedSet = new Set(Array.isArray(s.allowed_kc_ids) && s.allowed_kc_ids.length ? s.allowed_kc_ids : KC_KEYS);

    const card = document.createElement("article");
    card.className = `lt-card lt-card-${tone} acc-item`;
    card.dataset.open = "false";
    card.innerHTML = `
      <div class="lt-banner lt-banner-${tone} lt-banner-seamless py-4 px-5">
        <span class="wm-num wm-num-sm lt-tabular" aria-hidden="true">${s.session_number}</span>
        ${ltVec("network", "vec-banner vec-sz-md text-white")}
        <div class="relative z-10 flex flex-wrap items-center justify-between gap-2.5">
          <div class="min-w-0 flex-1">
            <p class="text-sm sm:text-base font-extrabold text-white leading-snug">${escapeHtml(s.title)}</p>
            <p class="text-[11px] font-bold text-white/90 lt-tabular mt-0.5">
              ${s.is_active ? "Aktif" : "Arsip"} · Topik ${escapeHtml(scopeLabel)} · ${s.max_items} soal · ${s.completed_count}/${total} selesai
            </p>
          </div>
          <div class="lt-session-action-row">
            <button type="button" data-action="open" class="hdr-acc-btn" style="background:#FFFFFF;border-color:#FFFFFF;color:${s.is_active ? "#2D6A00" : "#303030"}">Buka</button>
            <button type="button" class="acc-trigger hdr-acc-btn" aria-expanded="false">
              <span>Atur</span><span class="acc-chev">&#9662;</span>
            </button>
          </div>
        </div>
      </div>

      <div class="lt-progress-strip">
        <div class="lt-progress-track flex">
          <div class="bg-feather h-full spring-bar" style="width:${pDone}%"></div>
          <div class="bg-bee h-full spring-bar" style="width:${pProg}%"></div>
        </div>
      </div>

      <div class="acc-panel">
        <div class="acc-inner">
          <div class="lt-dropdown-surface lt-dropdown-${tone === "slate" ? "neutral" : "green"} space-y-3 text-xs font-extrabold lt-tabular">
            <div class="flex flex-wrap items-center justify-between gap-2">
              <span class="text-wolf">${s.completed_count} selesai · ${s.in_progress_count} aktif · ${escapeHtml(formatSessionDate(s.created_at))}</span>
              <div class="flex flex-wrap gap-2">
                <a href="/api/teacher/items/export?session_id=${encodeURIComponent(s.id)}&format=json" download class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs">Soal JSON</a>
                <a href="/api/teacher/items/export?session_id=${encodeURIComponent(s.id)}&format=csv" download class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs">Soal CSV</a>
                <a href="/api/export/audit-logs?session_id=${encodeURIComponent(s.id)}" download class="duo-btn duo-btn-blue px-3 py-1.5 text-xs">Audit JSON</a>
                ${!s.is_active ? `<button type="button" data-action="activate" class="duo-btn duo-btn-green px-3 py-1.5 text-xs">Aktifkan</button>` : ""}
                <button type="button" data-action="reset-manage" class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs">Reset</button>
              </div>
            </div>
            ${KC_META.length ? `
            <div class="pt-2.5 border-t border-swan/80 space-y-2">
              <div class="flex flex-wrap items-center justify-between gap-2">
                <span class="text-[11px] uppercase text-wolf">Cakupan Topik (KC) &amp; Batas Soal</span>
                <div class="flex items-center gap-2">
                  <label class="text-[11px] text-wolf">Maks soal:
                    <input type="number" data-scope-max min="6" max="50" value="${s.max_items}" class="w-16 ml-1 bg-polar border-2 border-swan rounded-xl px-2 py-0.5 text-xs font-num text-eel">
                  </label>
                  <button type="button" data-action="save-scope" class="duo-btn duo-btn-blue px-3 py-1 text-[11px]">Simpan cakupan</button>
                </div>
              </div>
              <div class="flex flex-wrap gap-1.5" data-scope-kcs>
                ${KC_META.map(k => `
                  <label class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-xl bg-polar border-2 border-swan text-[11px] font-bold text-eel cursor-pointer">
                    <input type="checkbox" value="${escapeHtml(k.id)}" ${scopedSet.has(k.id) ? "checked" : ""} class="accent-macaw w-3.5 h-3.5">
                    <span class="font-num text-wolf">${escapeHtml(k.code)}</span>
                    <span>${escapeHtml(k.short || k.name)}</span>
                  </label>`).join("")}
              </div>
            </div>` : ""}
          </div>
        </div>
      </div>
    `;
    card.querySelector('[data-action="open"]').onclick = () => openSessionDashboard(s.id);
    const actBtn = card.querySelector('[data-action="activate"]');
    if (actBtn) actBtn.onclick = () => confirmActivateSession(s);
    const saveScopeBtn = card.querySelector('[data-action="save-scope"]');
    if (saveScopeBtn) {
      saveScopeBtn.onclick = async () => {
        const checked = [...card.querySelectorAll('[data-scope-kcs] input[type="checkbox"]:checked')].map(cb => cb.value);
        if (checked.length === 0) {
          showToast("Pilih minimal 1 topik KC.", "error");
          return;
        }
        const maxVal = parseInt(card.querySelector('[data-scope-max]').value, 10) || s.max_items;
        const payload = {
          max_items: Math.min(50, Math.max(6, maxVal)),
          allowed_kc_ids: checked,
        };
        try {
          const res = await fetch(`${API_BASE}/api/sessions/${encodeURIComponent(s.id)}/scope`, {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
          });
          if (!res.ok) throw new Error("Gagal menyimpan cakupan sesi");
          showToast("Cakupan topik sesi disimpan.", "success");
          await loadSessions();
          if (currentSessionId === s.id) await refreshAmbientState();
        } catch (err) {
          showToast("Gagal: " + err.message, "error");
        }
      };
    }
    card.querySelector('[data-action="reset-manage"]').onclick = () => {
      currentSessionId = s.id;
      promptResetAllCurrentSession();
    };
    container.appendChild(card);
  });
}

function confirmActivateSession(s) {
  const current = sessionsList.find(x => x.is_active);
  openConfirmModal({
    title: "Ganti sesi aktif?",
    body: `Siswa mengerjakan "${s.title}".` + (current ? `\n"${current.title}" menjadi arsip.` : ""),
    okLabel: "Aktifkan",
    onConfirm: () => activateSession(s.id)
  });
}

async function activateSession(sessionId) {
  try {
    const res = await fetch(`${API_BASE}/api/sessions/${sessionId}/activate`, { method: "POST" });
    if (!res.ok) throw new Error("Gagal mengaktifkan sesi");
    showToast("Sesi aktif diganti.", "success");
    currentSessionId = sessionId;
    await loadSessions();
    await refreshAmbientState();
  } catch (err) {
    showToast("Gagal: " + err.message, "error");
  }
}

async function handleCreateSession(e) {
  e.preventDefault();
  const title = document.getElementById("create-title").value.trim();
  const session_number = parseInt(document.getElementById("create-session-num").value, 10) || 1;
  const max_items = parseInt(document.getElementById("create-max-items").value, 10) || 12;
  const allowed_kc_ids = getCreateKcSelection();
  if (!title) return;

  try {
    const res = await fetch(`${API_BASE}/api/sessions`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ title, session_number, max_items, allowed_kc_ids, class_rombel: "XI TKJ 1" })
    });
    if (!res.ok) throw new Error("Gagal membuat sesi baru");
    const data = await res.json();
    showToast("Sesi dibuat & aktif.", "success");
    currentSessionId = data.session_id;
    document.getElementById("create-title").value = "";
    toggleCreateForm(false);
    await loadSessions();
    await refreshAmbientState();
  } catch (err) {
    showToast("Gagal: " + err.message, "error");
  }
}

// ---------- Kelola Sub-Tab: Materi ----------
const MATERI_VECS = ["book", "network", "chip", "signal", "route", "trend"];

function renderMateriTab() {
  const list = document.getElementById("materi-kc-list");
  const tag = document.getElementById("materi-bank-tag");
  const label = document.getElementById("materi-bank-label");
  if (!list) return;

  if (tag) tag.textContent = ACTIVE_BANK_INFO.bank ? `Bank · ${ACTIVE_BANK_INFO.bank}` : "Bank aktif";
  if (label) label.textContent = ACTIVE_BANK_INFO.label || "Materi Kelas";

  if (!KC_META.length) {
    list.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Materi belum termuat.</div>`;
    return;
  }

  const cells = (typeof lastState !== "undefined" && lastState && lastState.heatmap) ? lastState.heatmap : [];
  const agg = {};
  cells.forEach(c => {
    if (c.confidence === "low") return;
    (agg[c.kc_id] ||= { n: 0, sum: 0 });
    agg[c.kc_id].n++;
    agg[c.kc_id].sum += c.mastery;
  });

  list.innerHTML = KC_META.map((k, idx) => {
    const a = agg[k.id];
    const avg = a && a.n > 0 ? a.sum / a.n : null;
    const lvl = avg !== null ? masteryLevel(avg) : null;
    const vecKind = MATERI_VECS[idx % MATERI_VECS.length];
    return `
      <div class="lt-card ${lvl ? lvl.card : "lt-card-blue"} acc-item" data-open="false">
        <button type="button" class="acc-trigger relative w-full px-5 py-4 flex items-center justify-between gap-4 cursor-pointer overflow-hidden" aria-expanded="false">
          <span class="wm-num-light lt-tabular" aria-hidden="true">${idx + 1}</span>
          ${ltVec(vecKind, `vec-bar vec-sz-md ${lvl ? lvl.text : "text-macaw"}`)}
          <div class="relative z-10 min-w-0 flex-1 text-left">
            <span class="inline-block px-2 py-0.5 rounded-lg bg-snow border border-swan text-[11px] font-num font-bold text-wolf mb-1">${escapeHtml(k.code)}</span>
            <p class="text-sm font-extrabold text-eel truncate" title="${escapeHtml(k.name)}">${escapeHtml(k.name)}</p>
          </div>
          <div class="relative z-10 flex items-center gap-2.5 shrink-0 lt-tabular">
            <span class="font-num font-bold text-sm ${lvl ? lvl.text : "text-wolf"}">${avg !== null ? pct(avg) : "—"}</span>
            <span class="acc-chev text-wolf">&#9662;</span>
          </div>
        </button>
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="lt-dropdown-surface lt-dropdown-neutral flex flex-wrap items-center gap-x-4 gap-y-1 text-xs font-extrabold">
              <span class="text-wolf font-num">${escapeHtml(k.id)}</span>
              <span class="text-eel">Label: ${escapeHtml(k.short)}</span>
              ${lvl ? `<span class="${lvl.text}">${lvl.label} (${a.n} siswa)</span>` : `<span class="text-wolf">Belum ada jawaban</span>`}
            </div>
          </div>
        </div>
      </div>`;
  }).join("");
}

// ---------- Tinjau Soal (/teacher/review & /teacher/review/{scope_id}) ----------
function openReviewDetail(scopeId) {
  if (!scopeId) return;
  navigateTeacher("review-detail", { reviewScopeId: scopeId });
}

function buildReviewSessionCardsData(queue, summary) {
  const flaggedBySession = new Map();
  const unassignedFlagged = [];

  queue.forEach(item => {
    const sids = Array.isArray(item.session_ids) ? item.session_ids : [];
    const snums = Array.isArray(item.session_numbers) ? item.session_numbers : [];
    if (sids.length === 0) {
      unassignedFlagged.push({ item, otherNumbers: [] });
      return;
    }
    sids.forEach(sid => {
      const ses = (typeof sessionsList !== "undefined" ? sessionsList : []).find(x => x.id === sid);
      const num = ses ? Number(ses.session_number) : (snums[0] || 0);
      const otherNumbers = snums.filter(n => n !== num);
      if (!flaggedBySession.has(sid)) flaggedBySession.set(sid, []);
      flaggedBySession.get(sid).push({ item, otherNumbers });
    });
  });

  const sortedSessions = [...(typeof sessionsList !== "undefined" ? sessionsList : [])].sort((a, b) =>
    (b.is_active - a.is_active) || String(b.created_at).localeCompare(String(a.created_at)));

  const perSesMap = (summary && summary.sessions) ? summary.sessions : {};
  const cards = sortedSessions.map(s => {
    const stats = perSesMap[s.id] || { total_items: 0, reviewed_items: 0, flagged_items: 0 };
    const items = flaggedBySession.get(s.id) || [];
    return {
      key: s.id,
      sessionId: s.id,
      isUnassigned: false,
      isActive: Boolean(s.is_active),
      sessionNumber: Number(s.session_number) || 0,
      wm: String(s.session_number || ""),
      title: s.title,
      totalItems: stats.total_items || 0,
      reviewedItems: stats.reviewed_items || 0,
      flaggedItems: items.length,
      items
    };
  });

  const uStats = (summary && summary.unassigned) ? summary.unassigned : { total_items: 0, reviewed_items: 0, flagged_items: 0 };
  if (uStats.total_items > 0 || unassignedFlagged.length > 0) {
    cards.push({
      key: "unassigned",
      sessionId: "unassigned",
      isUnassigned: true,
      isActive: false,
      sessionNumber: -1,
      wm: "—",
      title: "Bank umum · Belum muncul di sesi",
      totalItems: uStats.total_items || unassignedFlagged.length,
      reviewedItems: uStats.reviewed_items || 0,
      flaggedItems: unassignedFlagged.length,
      items: unassignedFlagged
    });
  }
  return cards;
}

function createReviewItemCard(item, idx, scopeKey, otherNumbers, kcOptions) {
  const el = document.createElement("article");
  el.className = "lt-card acc-item";
  el.dataset.open = idx === 0 ? "true" : "false";
  const opts = Object.entries(item.options || {})
    .map(([k, v]) => `<li><b class="text-wolf">${escapeHtml(k)}.</b> ${escapeHtml(v)}</li>`).join("");
  const sharedChip = otherNumbers && otherNumbers.length > 0
    ? `<span class="lt-review-shared-chip">Juga Sesi ${escapeHtml(otherNumbers.join(", "))}</span>`
    : "";
  const selectId = `kc-${scopeKey}-${item.item_id}-${idx}`;
  el.innerHTML = `
    <button type="button" class="acc-trigger relative w-full px-4 py-3 flex items-center justify-between gap-3 text-left cursor-pointer overflow-hidden" aria-expanded="${idx === 0 ? "true" : "false"}">
      <span class="wm-num-light" style="font-size:74px;bottom:-18px" aria-hidden="true">${idx + 1}</span>
      <span class="relative z-10 text-xs sm:text-sm font-extrabold text-eel truncate flex-1">${escapeHtml(item.prompt_text)}</span>
      <span class="relative z-10 flex items-center gap-2 shrink-0">
        ${sharedChip}
        <span class="px-2 py-0.5 rounded-full bg-bee-soft text-fox text-[11px] font-extrabold lt-tabular">${pct(item.confidence)}</span>
        <span class="acc-chev text-wolf">&#9662;</span>
      </span>
    </button>
    <div class="acc-panel">
      <div class="acc-inner">
        <div class="lt-dropdown-surface lt-dropdown-neutral space-y-2.5">
          <p class="text-xs sm:text-sm font-bold text-eel leading-snug">${escapeHtml(item.prompt_text)}</p>
          <ul class="space-y-0.5 text-xs font-bold text-eel">${opts}</ul>
          <div class="flex flex-wrap gap-1.5 text-[11px] font-extrabold">
            <span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-wolf">${escapeHtml(bloomText(item.current_bloom_level))}</span>
            <span class="px-2 py-0.5 rounded-full bg-polar border border-swan text-wolf">${escapeHtml(DIFFICULTY_LABELS[item.current_difficulty] || "—")}</span>
          </div>
          <div class="flex flex-col sm:flex-row gap-2">
            <label class="sr-only" for="${escapeHtml(selectId)}">Topik soal</label>
            <select id="${escapeHtml(selectId)}" class="flex-1 min-w-0 bg-polar border-2 border-swan rounded-xl px-2.5 py-2 text-xs font-extrabold text-eel focus:border-macaw focus:outline-none">
              ${kcOptions(item.current_primary_kc_id)}
            </select>
            <button type="button" class="duo-btn duo-btn-green px-4 py-2 text-xs whitespace-nowrap">Setujui</button>
          </div>
        </div>
      </div>
    </div>
  `;
  const select = el.querySelector("select");
  el.querySelector(".duo-btn-green").onclick = () => approveReviewItem(
    item.item_id, select.value, item.current_bloom_level || "C2", item.current_difficulty);
  return el;
}

function renderReviewDetail(group, kcOptions) {
  const card = document.getElementById("review-detail-card");
  const banner = document.getElementById("review-detail-banner");
  const wm = document.getElementById("review-detail-wm");
  const statusTag = document.getElementById("review-detail-status-tag");
  const metaLbl = document.getElementById("review-detail-meta-label");
  const titleEl = document.getElementById("review-detail-title");
  const progressText = document.getElementById("review-detail-progress-text");
  const jsonLink = document.getElementById("review-detail-json-link");
  const csvLink = document.getElementById("review-detail-csv-link");
  const auditLink = document.getElementById("review-detail-audit-link");
  const barDone = document.getElementById("review-detail-bar-done");
  const barFlag = document.getElementById("review-detail-bar-flag");
  const itemsWrap = document.getElementById("review-detail-items");
  if (!card || !itemsWrap) return;

  if (!group) {
    itemsWrap.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Pertemuan tidak ditemukan. <button type="button" onclick="navigateTeacher('review')" class="text-macaw-shade hover:underline">Kembali</button></div>`;
    return;
  }

  const tone = group.isUnassigned ? "blue" : (group.isActive ? "green" : "slate");
  card.className = `lt-card lt-card-${tone}`;
  if (banner) banner.className = `lt-banner lt-banner-${tone} lt-banner-seamless py-5 px-5 sm:px-6 flex flex-wrap items-center justify-between gap-4`;
  if (wm) wm.textContent = group.wm;
  if (statusTag) {
    statusTag.textContent = group.isUnassigned ? "Bank umum" : (group.isActive ? "Aktif" : "Arsip");
    statusTag.className = group.isActive || group.isUnassigned
      ? "px-2.5 py-0.5 rounded-full text-[11px] font-num font-bold uppercase bg-white/25 text-white border border-white/40"
      : "px-2.5 py-0.5 rounded-full text-[11px] font-num font-bold uppercase bg-black/20 text-white border border-white/25";
  }
  if (metaLbl) metaLbl.textContent = group.isUnassigned ? "Belum muncul di sesi" : `Sesi ${group.sessionNumber}`;
  if (titleEl) titleEl.textContent = group.title;

  const total = group.totalItems;
  const pDone = total > 0 ? Math.min(100, (group.reviewedItems / total) * 100) : 0;
  const remaining = Math.max(0, total - group.reviewedItems);
  const pFlag = total > 0 ? Math.min(100 - pDone, (Math.min(group.flaggedItems, remaining) / total) * 100) : 0;
  if (progressText) {
    progressText.textContent = `${group.reviewedItems}/${total} ditinjau · ${group.flaggedItems} perlu tinjau`;
  }
  if (barDone) barDone.style.width = `${pDone}%`;
  if (barFlag) barFlag.style.width = `${pFlag}%`;

  const encId = encodeURIComponent(group.sessionId);
  if (jsonLink) jsonLink.href = `/api/teacher/items/export?session_id=${encId}&format=json`;
  if (csvLink) csvLink.href = `/api/teacher/items/export?session_id=${encId}&format=csv`;
  if (auditLink) {
    auditLink.classList.toggle("hidden", group.isUnassigned);
    if (!group.isUnassigned) auditLink.href = `/api/export/audit-logs?session_id=${encId}`;
  }

  itemsWrap.innerHTML = "";
  if (group.items.length === 0) {
    itemsWrap.innerHTML = `<div class="lt-card lt-card-green p-4 text-xs font-extrabold text-feather-shade">Tidak ada soal yang perlu ditinjau di pertemuan ini.</div>`;
  } else {
    group.items.forEach(({ item, otherNumbers }, idx) => {
      itemsWrap.appendChild(createReviewItemCard(item, idx, group.key, otherNumbers, kcOptions));
    });
  }
}

async function loadReviewQueue() {
  const container = document.getElementById("review-queue-container");
  const detailWrap = document.getElementById("review-detail-items");
  const badge = document.getElementById("review-count-badge");
  if (!container && !detailWrap) return;

  if (typeof activeTeacherView !== "undefined" && activeTeacherView === "review-detail" && detailWrap) {
    detailWrap.innerHTML = `<p class="text-xs font-bold text-wolf">Memuat...</p>`;
  } else if (container) {
    container.innerHTML = `<p class="text-xs font-bold text-wolf">Memuat...</p>`;
  }

  try {
    const [qRes, sRes] = await Promise.all([
      fetch(`${API_BASE}/api/teacher/items/review-queue?limit=500`),
      fetch(`${API_BASE}/api/teacher/items/review-summary`)
    ]);
    if (!qRes.ok) throw new Error("Gagal mengambil daftar soal");
    const queue = await qRes.json();
    const summary = sRes.ok ? await sRes.json() : null;

    const totalFlagged = summary ? summary.total_unique_flagged : queue.length;
    if (badge) {
      badge.textContent = totalFlagged;
      badge.classList.toggle("hidden", totalFlagged === 0);
    }

    const cards = buildReviewSessionCardsData(queue, summary);
    const kcOptions = (selectedId) => KC_META.map(k =>
      `<option value="${escapeHtml(k.id)}" ${k.id === selectedId ? "selected" : ""}>${escapeHtml(k.name)}</option>`).join("");

    if (typeof activeTeacherView !== "undefined" && activeTeacherView === "review-detail") {
      const target = cards.find(c => c.key === currentReviewScopeId) || null;
      renderReviewDetail(target, kcOptions);
      if (typeof updateNavbarChrome === "function") updateNavbarChrome("review-detail");
      return;
    }

    if (!container) return;
    if (cards.length === 0) {
      container.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Belum ada pertemuan atau soal.</div>`;
      return;
    }

    container.innerHTML = "";
    cards.forEach(group => {
      const tone = group.isUnassigned ? "neutral" : (group.isActive ? "green" : "slate");
      const cardToneClass = tone === "neutral" ? "lt-review-card-neutral" : `lt-card-${tone}`;
      const bannerToneClass = tone === "neutral" ? "bg-snow text-eel" : `lt-banner-${tone} lt-banner-seamless`;
      const wmClass = tone === "neutral" ? "wm-num-light" : "wm-num wm-num-sm";
      const total = group.totalItems;
      const pDone = total > 0 ? Math.min(100, (group.reviewedItems / total) * 100) : 0;
      const remaining = Math.max(0, total - group.reviewedItems);
      const pFlag = total > 0 ? Math.min(100 - pDone, (Math.min(group.flaggedItems, remaining) / total) * 100) : 0;

      const subtitle = group.isUnassigned
        ? `${group.flaggedItems} perlu tinjau · ${group.totalItems} belum keluar`
        : `${group.isActive ? "Aktif" : "Arsip"} · ${group.flaggedItems} perlu tinjau · ${group.totalItems} keluar`;

      const bukaTextColor = group.isActive ? "#2D6A00" : "#303030";
      const bukaBtnStyle = tone === "neutral" ? "" : `style="background:#FFFFFF;border-color:#FFFFFF;color:${bukaTextColor}"`;

      const card = document.createElement("article");
      card.className = `lt-card ${cardToneClass}`;
      card.innerHTML = `
        <div class="lt-banner ${bannerToneClass} py-4 px-5">
          <span class="${wmClass} lt-tabular" aria-hidden="true">${escapeHtml(group.wm)}</span>
          ${tone === "neutral" ? "" : ltVec("network", "vec-banner vec-sz-md text-white")}
          <div class="relative z-10 flex flex-wrap items-center justify-between gap-2.5">
            <div class="min-w-0 flex-1">
              <p class="text-sm sm:text-base font-extrabold ${tone === "neutral" ? "text-eel" : "text-white"} leading-snug">${escapeHtml(group.title)}</p>
              <p class="text-[11px] font-bold ${tone === "neutral" ? "text-wolf" : "text-white/90"} lt-tabular mt-0.5">${escapeHtml(subtitle)}</p>
            </div>
            <button type="button" data-action="review-buka" class="hdr-acc-btn lt-review-btn-buka shrink-0" ${bukaBtnStyle}>Buka</button>
          </div>
        </div>

        <div class="lt-progress-strip">
          <div class="lt-progress-track flex" role="img" aria-label="Progres validasi soal">
            <div class="bg-feather h-full spring-bar" style="width:${pDone}%"></div>
            <div class="bg-bee h-full spring-bar" style="width:${pFlag}%"></div>
          </div>
        </div>
      `;

      card.querySelector('[data-action="review-buka"]').onclick = () => openReviewDetail(group.key);
      container.appendChild(card);
    });
  } catch (err) {
    const targetBox = (typeof activeTeacherView !== "undefined" && activeTeacherView === "review-detail" && detailWrap) ? detailWrap : container;
    if (targetBox) targetBox.innerHTML = `<p class="text-xs font-bold text-cardinal-shade">Gagal: ${escapeHtml(err.message)}</p>`;
  }
}

async function approveReviewItem(itemId, kcId, bloom, diff) {
  try {
    const res = await fetch(`${API_BASE}/api/teacher/items/${itemId}/approve-label`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        primary_kc_id: kcId,
        bloom_level: bloom,
        difficulty_nominal: diff,
        teacher_notes: "Disetujui melalui Antrean Tinjauan Guru"
      })
    });
    if (!res.ok) throw new Error("Gagal menyimpan persetujuan");
    showToast("Disetujui.", "success");
    loadReviewQueue();
  } catch (err) {
    showToast("Gagal: " + err.message, "error");
  }
}
