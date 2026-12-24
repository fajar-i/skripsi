// LogiTrace teacher dashboard — pre-test / post-test panel.
// Depends on app.js globals: API_BASE, escapeHtml, showToast, openConfirmModal, switchTeacherTab, activeTeacherTab.

const KIND_LABEL = { pre: "Tes awal", post: "Tes akhir" };
let openedResultsId = null;

function refreshTestsPanel() {
  loadTests();
}

function refreshRisetPanel() {
  loadSusResults();
  loadAngketResults();
  loadMetakognisiResults();
}

function _risetClassTotal() {
  const s = (typeof sessionsList !== "undefined" && sessionsList.length) ? sessionsList[0] : null;
  return (s && s.total_students) ? s.total_students : 39;
}

function _setRisetBar(id, count) {
  const el = document.getElementById(id);
  if (!el) return;
  const total = _risetClassTotal() || 1;
  el.style.width = `${Math.min(100, Math.round((Number(count || 0) / total) * 100))}%`;
}

async function loadTests() {
  const box = document.getElementById("tests-list");
  const nilaiDot = document.getElementById("ctab-nilai-dot");
  try {
    const res = await fetch(`${API_BASE}/api/tests`);
    if (!res.ok) throw new Error();
    const tests = await res.json();
    const hasOpen = tests.some(t => t.is_open);
    if (nilaiDot) nilaiDot.classList.toggle("hidden", !hasOpen);
    if (!tests.length) {
      box.innerHTML = `<div class="lt-card p-4 text-xs font-bold text-wolf text-center">Belum ada tes dibuka.</div>`;
      return;
    }
    box.innerHTML = tests.map((t, idx) => {
      const tone = t.is_open ? (t.kind === "pre" ? "blue" : "green") : "slate";
      const openByDefault = t.is_open || idx === 0;
      return `
      <div class="lt-card lt-card-${tone} acc-item" data-open="${openByDefault ? "true" : "false"}">
        <div class="lt-banner lt-banner-${tone} py-3.5 px-4 flex flex-wrap items-center justify-between gap-2">
          <span class="wm-num wm-num-sm" aria-hidden="true">${escapeHtml(t.form)}</span>
          ${ltVec(t.kind === "pre" ? "clipboard" : "check", "vec-banner vec-sz-md text-white")}
          <div class="relative z-10 min-w-0">
            <p class="text-sm font-extrabold text-white">${KIND_LABEL[t.kind] || t.kind} · ${t.is_open ? "Dibuka" : "Ditutup"}</p>
            <p class="text-[11px] font-bold text-white/90 font-num lt-tabular">${escapeHtml(t.code)} · ${t.started} mulai · ${t.finished} selesai</p>
          </div>
          <button type="button" class="relative z-10 acc-trigger hdr-acc-btn" aria-expanded="${openByDefault ? "true" : "false"}">
            <span>Opsi</span><span class="acc-chev">&#9662;</span>
          </button>
        </div>
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="lt-dropdown-surface lt-dropdown-${tone === "slate" ? "neutral" : tone} flex flex-wrap items-center justify-between gap-3">
              <span class="font-num text-xl tracking-[0.22em] font-bold text-eel bg-polar border-2 border-swan rounded-xl px-3 py-1" title="Kode tes">${escapeHtml(t.code)}</span>
              <div class="flex flex-wrap gap-2">
                <button type="button" onclick="showTestResults('${t.id}')" class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs">Hasil</button>
                <a href="${API_BASE}/api/tests/${t.id}/export.csv" class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs" download>CSV</a>
                ${t.is_open
                  ? `<button type="button" onclick="closeTest('${t.id}')" class="duo-btn duo-btn-red px-3 py-1.5 text-xs">Tutup</button>`
                  : `<button type="button" onclick="reopenTest('${t.id}')" class="duo-btn duo-btn-green px-3 py-1.5 text-xs">Buka lagi</button>`}
              </div>
            </div>
          </div>
        </div>
      </div>`;
    }).join("");
    if (openedResultsId) showTestResults(openedResultsId);
  } catch (e) {
    box.textContent = "Daftar tes belum bisa dimuat.";
  }
}

function openTest(kind) {
  openConfirmModal({
    title: `Buka ${KIND_LABEL[kind].toLowerCase()}?`,
    body: `Bentuk ${kind === "pre" ? "A" : "B"} untuk semua siswa.`,
    okLabel: "Buka",
    onConfirm: async () => {
      const res = await fetch(`${API_BASE}/api/tests`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kind })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) { showToast(typeof data.detail === "string" ? data.detail : "Gagal dibuka.", "error"); return; }
      showToast(`Kode: ${data.code}`, "success");
      if (typeof navigateTeacher === "function") navigateTeacher("nilai");
      loadTests();
    }
  });
}

function closeTest(id) {
  openConfirmModal({
    title: "Tutup tes?",
    body: "Siswa tidak bisa lagi menyimpan jawaban baru.",
    okLabel: "Tutup",
    onConfirm: async () => {
      const res = await fetch(`${API_BASE}/api/tests/${id}/close`, { method: "POST" });
      showToast(res.ok ? "Tes ditutup." : "Gagal ditutup.", res.ok ? "success" : "error");
      loadTests();
    }
  });
}

async function reopenTest(id) {
  const res = await fetch(`${API_BASE}/api/tests/${id}/reopen`, { method: "POST" });
  showToast(res.ok ? "Tes dibuka lagi." : "Gagal dibuka.", res.ok ? "success" : "error");
  loadTests();
}

const STATUS_LABEL = { IN_PROGRESS: "aktif", FINISHED: "selesai", TIMED_OUT: "habis", CLOSED: "ditutup" };

async function showTestResults(id) {
  const box = document.getElementById("test-results");
  openedResultsId = id;
  try {
    const res = await fetch(`${API_BASE}/api/tests/${id}/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    const showConf = Boolean(r.metakognisi);
    const rows = r.students.map(s => `
      <tr>
        <td class="py-2 px-3 text-left font-num font-bold text-eel">${escapeHtml(s.student_code || "-")}</td>
        <td class="py-2 px-3">${STATUS_LABEL[s.status] || escapeHtml(s.status)}</td>
        <td class="py-2 px-3 font-num lt-tabular">${s.answered}/${r.session.total_items}</td>
        <td class="py-2 px-3 font-num lt-tabular font-bold text-eel">${s.target_score}</td>
        <td class="py-2 px-3 font-num lt-tabular">${s.nedv_score}</td>
        ${showConf ? `<td class="py-2 px-3 font-num lt-tabular">${s.confidence_answered ?? 0}/${s.answered}</td>` : ""}
        <td class="py-2 px-3 font-num lt-tabular ${s.left_app_count ? "text-fox font-bold" : ""}">${s.left_app_count}</td>
      </tr>`).join("");
    box.innerHTML = `
      <div class="flex items-center justify-between px-4 py-2.5 bg-snow border-b-2 border-swan">
        <p class="text-xs font-extrabold text-eel">${KIND_LABEL[r.session.kind]} · ${escapeHtml(r.session.form)} · ${escapeHtml(r.session.code)}</p>
        <button type="button" onclick="hideTestResults()" class="text-xs font-extrabold text-wolf hover:text-eel">Tutup</button>
      </div>
      <table class="w-full min-w-[560px] text-center text-xs font-bold text-wolf border-collapse">
        <thead class="bg-snow text-[11px] uppercase tracking-wide">
          <tr><th class="py-2 px-3 text-left">Siswa</th><th class="py-2 px-3">Status</th><th class="py-2 px-3">Dijawab</th>
          <th class="py-2 px-3">Target (/${r.max_target})</th><th class="py-2 px-3">NEDV (/${r.max_nedv})</th>
          ${showConf ? `<th class="py-2 px-3">Yakin</th>` : ""}
          <th class="py-2 px-3">Keluar</th></tr>
        </thead>
        <tbody class="divide-y divide-swan">${rows || `<tr><td colspan="${showConf ? 7 : 6}" class="py-4">Belum ada data.</td></tr>`}</tbody>
      </table>`;
    box.classList.remove("hidden");
  } catch (e) {
    showToast("Hasil belum bisa dimuat.", "error");
  }
}

function hideTestResults() {
  openedResultsId = null;
  document.getElementById("test-results").classList.add("hidden");
}

const ACCEPT_LABEL = { "acceptable": "dapat diterima", "marginal": "marginal", "not acceptable": "tidak dapat diterima" };

async function loadSusResults() {
  const box = document.getElementById("sus-summary");
  const badge = document.getElementById("sus-badge-count");
  if (!box) return;
  try {
    const res = await fetch(`${API_BASE}/api/sus/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    const s = r.summary;
    if (badge) badge.textContent = `${s.n || 0}/${_risetClassTotal()} isi`;
    _setRisetBar("sus-progbar", s.n);
    if (!s.n) { box.textContent = "Belum ada jawaban."; return; }
    const num = x => (x === null || x === undefined) ? "–" : Number(x).toFixed(1).replace(".", ",");
    box.textContent = `${s.n} siswa · rerata ${num(s.mean)} (SD ${num(s.sd)}) · ` +
      `${ACCEPT_LABEL[s.acceptability] || s.acceptability} ("${s.adjective}") · ` +
      `target ≥ ${num(r.target_mean)} ${s.meets_target ? "tercapai" : "belum"}`;
  } catch (e) {
    box.textContent = "Rekap SUS gagal dimuat.";
  }
}

async function loadAngketResults() {
  const box = document.getElementById("angket-summary");
  const badge = document.getElementById("angket-badge-count");
  if (!box) return;
  try {
    const res = await fetch(`${API_BASE}/api/angket/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    if (badge) badge.textContent = `Pre ${r.n_pre} · Post ${r.n_post}`;
    _setRisetBar("angket-progbar", Math.max(r.n_pre || 0, r.n_post || 0));
    if (!r.n_pre && !r.n_post) { box.textContent = "Belum ada jawaban."; return; }
    const num = x => (x === null || x === undefined) ? "–" : Number(x).toFixed(2).replace(".", ",");
    box.textContent = `Pre: ${r.n_pre} (keyakinan ${num(r.q3_pre_mean)}) · Post: ${r.n_post} (keyakinan ${num(r.q3_post_mean)})` +
      (r.q3_paired_n ? ` · Δ ${num(r.q3_paired_mean_change)} (n=${r.q3_paired_n})` : "");
  } catch (e) {
    box.textContent = "Rekap angket gagal dimuat.";
  }
}

async function loadMetakognisiResults() {
  const box = document.getElementById("metakognisi-summary");
  const badge = document.getElementById("metakognisi-badge-count");
  const wrap = document.getElementById("metakognisi-box");
  if (!box) return;
  try {
    const res = await fetch(`${API_BASE}/api/metakognisi/self/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    if (wrap) wrap.classList.toggle("hidden", !r.enabled);
    if (!r.enabled) return;
    if (badge) badge.textContent = `Pre ${r.n_pre} · Post ${r.n_post}`;
    _setRisetBar("meta-progbar", r.n_both || Math.max(r.n_pre || 0, r.n_post || 0));
    if (!r.n_pre && !r.n_post) { box.textContent = "Belum ada jawaban."; return; }
    box.textContent = `Pre: ${r.n_pre} · Post: ${r.n_post} · Keduanya: ${r.n_both}`;
  } catch (e) {
    box.textContent = "Rekap metakognisi gagal dimuat.";
  }
}

// Refresh counts while Kelas > Nilai or Data Riset is open
setInterval(() => {
  if (document.visibilityState !== "visible") return;
  const nilaiPanel = document.getElementById("teacher-view-nilai");
  const risetPanel = document.getElementById("teacher-view-riset");
  if (nilaiPanel && !nilaiPanel.classList.contains("hidden")) refreshTestsPanel();
  if (risetPanel && !risetPanel.classList.contains("hidden")) refreshRisetPanel();
}, 15000);
