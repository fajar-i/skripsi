// LogiTrace teacher dashboard — pre-test / post-test panel.
// Opens a sitting (pre -> Form A, post -> Form B), shows its code and progress, closes it,
// lists per-student scores (target max 40, NEDV max 8) and links the CSV export.
// Depends on app.js globals: API_BASE, escapeHtml, showToast, openConfirmModal.

const KIND_LABEL = { pre: "Tes awal", post: "Tes akhir" };
let openedResultsId = null;

async function loadTests() {
  const box = document.getElementById("tests-list");
  try {
    const res = await fetch(`${API_BASE}/api/tests`);
    if (!res.ok) throw new Error();
    const tests = await res.json();
    if (!tests.length) { box.textContent = "Belum ada tes yang dibuka."; return; }
    box.innerHTML = tests.map(t => `
      <div class="flex flex-wrap items-center justify-between gap-3 p-3.5 rounded-2xl border-2 ${t.is_open ? "border-macaw/50 bg-macaw-soft/40" : "border-swan bg-snow"}">
        <div class="min-w-0">
          <p class="text-sm font-extrabold text-eel">${KIND_LABEL[t.kind] || t.kind} &bull; Bentuk ${escapeHtml(t.form)}
            <span class="ml-1 px-2 py-0.5 rounded-full text-[11px] ${t.is_open ? "bg-feather-soft text-feather-shade" : "bg-swan text-wolf"}">${t.is_open ? "dibuka" : "ditutup"}</span></p>
          <p class="text-xs font-bold text-wolf mt-0.5 font-num">${new Date(t.opened_at).toLocaleString("id-ID")} &bull; ${t.duration_minutes} menit &bull; ${t.total_items} butir &bull; ${t.started} mulai, ${t.finished} selesai</p>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <span class="font-num text-xl tracking-[0.25em] font-bold text-eel bg-polar border-2 border-swan rounded-xl px-3 py-1" title="Kode tes untuk siswa">${escapeHtml(t.code)}</span>
          <button type="button" onclick="showTestResults('${t.id}')" class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs">Hasil</button>
          <a href="${API_BASE}/api/tests/${t.id}/export.csv" class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs" download>CSV</a>
          ${t.is_open
            ? `<button type="button" onclick="closeTest('${t.id}')" class="duo-btn duo-btn-red px-3 py-1.5 text-xs">Tutup</button>`
            : `<button type="button" onclick="reopenTest('${t.id}')" class="duo-btn duo-btn-ghost px-3 py-1.5 text-xs">Buka lagi</button>`}
        </div>
      </div>`).join("");
    if (openedResultsId) showTestResults(openedResultsId);
  } catch (e) {
    box.textContent = "Daftar tes belum bisa dimuat.";
  }
}

function openTest(kind) {
  openConfirmModal({
    title: `Buka ${KIND_LABEL[kind].toLowerCase()}?`,
    body: `${KIND_LABEL[kind]} memakai Bentuk ${kind === "pre" ? "A" : "B"} untuk semua siswa. Tes ${kind === "pre" ? "awal" : "akhir"} lain yang masih dibuka akan ditutup. Bagikan kode yang muncul kepada siswa.`,
    okLabel: "Buka tes",
    onConfirm: async () => {
      const res = await fetch(`${API_BASE}/api/tests`, {
        method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ kind })
      });
      const data = await res.json().catch(() => ({}));
      if (!res.ok) { showToast(typeof data.detail === "string" ? data.detail : "Tes gagal dibuka.", "error"); return; }
      showToast(`${KIND_LABEL[kind]} dibuka. Kode: ${data.code}`, "success");
      document.getElementById("tests-details").open = true;
      loadTests();
    }
  });
}

function closeTest(id) {
  openConfirmModal({
    title: "Tutup tes?",
    body: "Siswa tidak bisa lagi menyimpan jawaban. Jawaban yang sudah tersimpan tetap tercatat.",
    okLabel: "Tutup tes",
    onConfirm: async () => {
      const res = await fetch(`${API_BASE}/api/tests/${id}/close`, { method: "POST" });
      showToast(res.ok ? "Tes ditutup." : "Tes gagal ditutup.", res.ok ? "success" : "error");
      loadTests();
    }
  });
}

async function reopenTest(id) {
  const res = await fetch(`${API_BASE}/api/tests/${id}/reopen`, { method: "POST" });
  showToast(res.ok ? "Tes dibuka lagi." : "Tes gagal dibuka.", res.ok ? "success" : "error");
  loadTests();
}

const STATUS_LABEL = { IN_PROGRESS: "mengerjakan", FINISHED: "selesai", TIMED_OUT: "waktu habis", CLOSED: "ditutup guru" };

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
        <td class="py-2 px-3 font-num tabular-nums">${s.answered}/${r.session.total_items}</td>
        <td class="py-2 px-3 font-num tabular-nums font-bold text-eel">${s.target_score}</td>
        <td class="py-2 px-3 font-num tabular-nums">${s.nedv_score}</td>
        ${showConf ? `<td class="py-2 px-3 font-num tabular-nums">${s.confidence_answered ?? 0}/${s.answered}</td>` : ""}
        <td class="py-2 px-3 font-num tabular-nums ${s.left_app_count ? "text-fox font-bold" : ""}">${s.left_app_count}</td>
      </tr>`).join("");
    box.innerHTML = `
      <div class="flex items-center justify-between px-3 py-2 bg-snow border-b-2 border-swan">
        <p class="text-xs font-extrabold text-eel">${KIND_LABEL[r.session.kind]} &bull; Bentuk ${escapeHtml(r.session.form)} &bull; kode ${escapeHtml(r.session.code)}</p>
        <button type="button" onclick="hideTestResults()" class="text-xs font-extrabold text-wolf hover:text-eel">Tutup tabel</button>
      </div>
      <table class="w-full min-w-[560px] text-center text-xs font-bold text-wolf border-collapse">
        <thead class="bg-snow text-[11px] uppercase tracking-wide">
          <tr><th class="py-2 px-3 text-left">Siswa</th><th class="py-2 px-3">Status</th><th class="py-2 px-3">Dijawab</th>
          <th class="py-2 px-3">Skor target (maks ${r.max_target})</th><th class="py-2 px-3">Skor NEDV (maks ${r.max_nedv})</th>
          ${showConf ? `<th class="py-2 px-3">Keyakinan terisi</th>` : ""}
          <th class="py-2 px-3">Keluar aplikasi</th></tr>
        </thead>
        <tbody class="divide-y divide-swan">${rows || `<tr><td colspan="${showConf ? 7 : 6}" class="py-4">Belum ada siswa yang mulai.</td></tr>`}</tbody>
      </table>`;
    box.classList.remove("hidden");
  } catch (e) {
    showToast("Hasil tes belum bisa dimuat.", "error");
  }
}

function hideTestResults() {
  openedResultsId = null;
  document.getElementById("test-results").classList.add("hidden");
}

const ACCEPT_LABEL = { "acceptable": "dapat diterima", "marginal": "marginal", "not acceptable": "tidak dapat diterima" };

async function loadSusResults() {
  const box = document.getElementById("sus-summary");
  try {
    const res = await fetch(`${API_BASE}/api/sus/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    const s = r.summary;
    if (!s.n) { box.textContent = "Belum ada jawaban."; return; }
    const num = x => (x === null || x === undefined) ? "–" : Number(x).toFixed(1).replace(".", ",");
    box.textContent = `${s.n} siswa mengisi · rerata ${num(s.mean)} (SD ${num(s.sd)}) · ` +
      `${ACCEPT_LABEL[s.acceptability] || s.acceptability}, kata sifat terdekat "${s.adjective}" · ` +
      `target ≥ ${num(r.target_mean)} ${s.meets_target ? "tercapai" : "belum tercapai"}`;
  } catch (e) {
    box.textContent = "Rekap angket belum bisa dimuat.";
  }
}

async function loadAngketResults() {
  const box = document.getElementById("angket-summary");
  try {
    const res = await fetch(`${API_BASE}/api/angket/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    if (!r.n_pre && !r.n_post) { box.textContent = "Belum ada jawaban."; return; }
    const top = Object.entries(r.q1).sort((a, b) => b[1] - a[1])
      .filter(([, n]) => n > 0).slice(0, 3).map(([k, n]) => `${r.labels.q1[k]} ${n}`).join(", ");
    const num = x => (x === null || x === undefined) ? "–" : Number(x).toFixed(2).replace(".", ",");
    box.textContent = `Setelah tes awal: ${r.n_pre} siswa · langkah pertama saat macet: ${top || "–"} · ` +
      `keyakinan rerata ${num(r.q3_pre_mean)}. Setelah tes akhir: ${r.n_post} siswa · keyakinan rerata ${num(r.q3_post_mean)}` +
      (r.q3_paired_n ? ` (perubahan rerata ${num(r.q3_paired_mean_change)} pada ${r.q3_paired_n} siswa yang mengisi keduanya)` : "");
  } catch (e) {
    box.textContent = "Rekap angket belum bisa dimuat.";
  }
}

async function loadMetakognisiResults() {
  const box = document.getElementById("metakognisi-summary");
  const wrap = document.getElementById("metakognisi-box");
  if (!box) return;
  try {
    const res = await fetch(`${API_BASE}/api/metakognisi/self/results`);
    if (!res.ok) throw new Error();
    const r = await res.json();
    if (wrap) wrap.classList.toggle("hidden", !r.enabled);
    if (!r.enabled) return;
    if (!r.n_pre && !r.n_post) { box.textContent = "Penilaian diri per KC: belum ada jawaban."; return; }
    box.textContent = `Penilaian diri per KC terisi — setelah tes awal: ${r.n_pre} siswa · setelah tes akhir: ${r.n_post} siswa · keduanya: ${r.n_both} siswa.`;
  } catch (e) {
    box.textContent = "Rekap keterisian metakognisi belum bisa dimuat.";
  }
}

document.getElementById("tests-details").addEventListener("toggle", e => {
  if (e.target.open) { loadTests(); loadSusResults(); loadAngketResults(); loadMetakognisiResults(); }
});
// Refresh counts while the panel is open (students start and finish during the sitting).
setInterval(() => {
  if (document.getElementById("tests-details").open && document.visibilityState === "visible") { loadTests(); loadSusResults(); loadAngketResults(); loadMetakognisiResults(); }
}, 15000);
