/* LogiTrace: Stasiun Praktik (LKPD, PPT, Bahan Ajar & Pendukung) manager.
 * Uses pure JSON base64 uploads so classroom labs need zero extra Python deps.
 */

let praktikMaterialsCache = null;
let praktikEditingId = null;
let praktikSourceMode = "file";
let praktikPickedFile = null; // { name, mime, base64, size }

const PRAKTIK_MAX_BYTES = 15 * 1024 * 1024;
const PRAKTIK_KIND_LABEL = {
  lkpd: "LKPD",
  ppt: "PPT",
  bahan: "Bahan Ajar",
  pendukung: "Pendukung",
  link: "Tautan",
};

function formatFileSize(bytes) {
  const n = Number(bytes || 0);
  if (!n || n <= 0) return "";
  if (n < 1024) return `${n} B`;
  if (n < 1024 * 1024) return `${Math.max(1, Math.round(n / 1024))} KB`;
  return `${(n / (1024 * 1024)).toFixed(1)} MB`;
}

function fileExtLabel(name) {
  const s = String(name || "");
  const dot = s.lastIndexOf(".");
  return dot >= 0 && dot < s.length - 1 ? s.slice(dot + 1).toUpperCase() : "FILE";
}

function safeUrlHost(url) {
  const s = String(url || "").trim();
  if (!s) return "";
  if (s.startsWith("/")) return s;
  try { return new URL(s).host || s; } catch (e) { return s; }
}

function setPraktikSourceMode(mode) {
  praktikSourceMode = mode === "url" ? "url" : "file";
  const btnFile = document.getElementById("pf-mode-file");
  const btnUrl = document.getElementById("pf-mode-url");
  const wrapFile = document.getElementById("pf-file-wrap");
  const wrapUrl = document.getElementById("pf-url-wrap");
  if (btnFile) btnFile.setAttribute("aria-pressed", String(praktikSourceMode === "file"));
  if (btnUrl) btnUrl.setAttribute("aria-pressed", String(praktikSourceMode === "url"));
  if (wrapFile) wrapFile.classList.toggle("hidden", praktikSourceMode !== "file");
  if (wrapUrl) wrapUrl.classList.toggle("hidden", praktikSourceMode !== "url");
}

function onPraktikFilePicked(input) {
  const file = input && input.files ? input.files[0] : null;
  const hint = document.getElementById("pf-file-hint");
  if (!file) {
    praktikPickedFile = null;
    if (hint) hint.textContent = "Format: PDF, PPT/PPTX, DOC/DOCX, XLS/XLSX, MD, TXT, PNG/JPG, ZIP, PKT (maks. 15 MB).";
    return;
  }
  if (file.size > PRAKTIK_MAX_BYTES) {
    praktikPickedFile = null;
    input.value = "";
    showToast("Ukuran berkas melebihi 15 MB.", "error");
    return;
  }
  const reader = new FileReader();
  reader.onload = () => {
    const result = String(reader.result || "");
    const b64 = result.includes(",") ? result.split(",", 2)[1] : result;
    praktikPickedFile = {
      name: file.name,
      mime: file.type || "",
      base64: b64,
      size: file.size,
    };
    if (hint) hint.textContent = `Dipilih: ${file.name} (${formatFileSize(file.size)})`;
    const titleEl = document.getElementById("pf-title");
    if (titleEl && !titleEl.value.trim()) {
      titleEl.value = file.name.replace(/\.[^.]+$/, "").replace(/[_-]+/g, " ").trim();
    }
  };
  reader.onerror = () => {
    praktikPickedFile = null;
    showToast("Gagal membaca berkas lokal.", "error");
  };
  reader.readAsDataURL(file);
}

function openPraktikForm(material = null) {
  const drawer = document.getElementById("praktik-form-drawer");
  const titleEl = document.getElementById("praktik-form-title");
  const kindEl = document.getElementById("pf-kind");
  const nameEl = document.getElementById("pf-title");
  const descEl = document.getElementById("pf-desc");
  const urlEl = document.getElementById("pf-url");
  const fileEl = document.getElementById("pf-file");
  const hintEl = document.getElementById("pf-file-hint");
  const submitEl = document.getElementById("pf-submit-btn");
  if (!drawer) return;

  praktikPickedFile = null;
  if (fileEl) fileEl.value = "";

  if (material) {
    praktikEditingId = material.id;
    if (titleEl) titleEl.textContent = "Edit Lampiran Praktik";
    if (kindEl) kindEl.value = material.kind || "lkpd";
    if (nameEl) nameEl.value = material.title || "";
    if (descEl) descEl.value = material.description || "";
    if (urlEl) urlEl.value = material.url || "";
    if (submitEl) submitEl.textContent = "Perbarui";
    if (material.has_file) {
      setPraktikSourceMode("file");
      if (hintEl) hintEl.textContent = `Berkas saat ini: ${material.original_filename || "lampiran"} (${formatFileSize(material.file_size)}). Pilih berkas baru untuk mengganti.`;
    } else {
      setPraktikSourceMode("url");
      if (hintEl) hintEl.textContent = "Format: PDF, PPT/PPTX, DOC/DOCX, XLS/XLSX, MD, TXT, PNG/JPG, ZIP, PKT (maks. 15 MB).";
    }
  } else {
    praktikEditingId = null;
    if (titleEl) titleEl.textContent = "Tambah Lampiran Praktik";
    if (kindEl) kindEl.value = "lkpd";
    if (nameEl) nameEl.value = "";
    if (descEl) descEl.value = "";
    if (urlEl) urlEl.value = "";
    if (submitEl) submitEl.textContent = "Simpan";
    setPraktikSourceMode("file");
    if (hintEl) hintEl.textContent = "Format: PDF, PPT/PPTX, DOC/DOCX, XLS/XLSX, MD, TXT, PNG/JPG, ZIP, PKT (maks. 15 MB).";
  }

  drawer.dataset.open = "true";
  if (nameEl) window.setTimeout(() => nameEl.focus(), 120);
}

function closePraktikForm() {
  const drawer = document.getElementById("praktik-form-drawer");
  if (drawer) drawer.dataset.open = "false";
  praktikEditingId = null;
  praktikPickedFile = null;
  const fileEl = document.getElementById("pf-file");
  if (fileEl) fileEl.value = "";
}

async function loadSessionMaterials(opts = {}) {
  const { silent = false } = opts;
  if (!currentSessionId) return;
  const loading = document.getElementById("praktik-loading");
  if (!silent && loading) loading.classList.remove("hidden");

  try {
    const res = await fetch(`${API_BASE}/api/sessions/${encodeURIComponent(currentSessionId)}/materials`);
    if (!res.ok) throw new Error("Gagal mengambil lampiran praktik");
    const data = await res.json();
    praktikMaterialsCache = data;
    renderPraktikMaterials(data);
    if (typeof renderRotationCards === "function") renderRotationCards();
  } catch (err) {
    if (!silent) showToast(err.message || "Gagal memuat lampiran praktik.", "error");
    const otherBox = document.getElementById("praktik-list-other");
    if (!silent && otherBox && !praktikMaterialsCache) {
      otherBox.innerHTML = `<div class="lt-praktik-empty text-cardinal-shade">${escapeHtml(err.message)}</div>`;
    }
  } finally {
    if (loading) loading.classList.add("hidden");
  }
}

function renderPraktikMaterials(data) {
  const items = Array.isArray(data && data.materials) ? data.materials : [];
  const total = items.length;

  const chip = document.getElementById("praktik-count-chip");
  if (chip) chip.textContent = `${total} lampiran`;
  const badge = document.getElementById("lkpd-count-badge");
  if (badge) badge.textContent = String(total);

  const injectBtn = document.getElementById("btn-praktik-inject");
  if (injectBtn) {
    const avail = Boolean(data && data.modul_ajar_available);
    const pCount = (data && data.preset_count) || 0;
    injectBtn.disabled = !avail;
    injectBtn.title = avail
      ? `Impor ${pCount} berkas dari folder modul_ajar untuk Sesi ${data.session_number}`
      : `Preset Modul Ajar tidak tersedia untuk Sesi ${(data && data.session_number) || "-"} (tersedia: Sesi 1–4)`;
    injectBtn.textContent = avail ? `Impor Modul Ajar (${pCount})` : "Impor Modul Ajar";
  }

  const lkpdItems = items.filter(m => m.kind === "lkpd");
  const pptItems = items.filter(m => m.kind === "ppt");
  const otherItems = items.filter(m => m.kind !== "lkpd" && m.kind !== "ppt");

  const cLkpd = document.getElementById("praktik-count-lkpd");
  const cPpt = document.getElementById("praktik-count-ppt");
  const cOther = document.getElementById("praktik-count-other");
  if (cLkpd) cLkpd.textContent = String(lkpdItems.length);
  if (cPpt) cPpt.textContent = String(pptItems.length);
  if (cOther) cOther.textContent = String(otherItems.length);

  renderPraktikList("praktik-list-lkpd", lkpdItems, "Belum ada LKPD untuk pertemuan ini.");
  renderPraktikList("praktik-list-ppt", pptItems, "Belum ada slide PPT untuk pertemuan ini.");
  renderPraktikList("praktik-list-other", otherItems, "Belum ada bahan ajar, pendukung, atau tautan.");
}

function renderPraktikList(containerId, items, emptyText) {
  const box = document.getElementById(containerId);
  if (!box) return;
  if (!items.length) {
    box.innerHTML = `<div class="lt-praktik-empty">${escapeHtml(emptyText)}</div>`;
    return;
  }

  box.innerHTML = "";
  items.forEach(m => {
    const el = document.createElement("article");
    el.className = "lt-praktik-item acc-item";
    el.dataset.open = "false";

    const metaParts = [];
    if (m.has_file) {
      metaParts.push(fileExtLabel(m.original_filename));
      const sz = formatFileSize(m.file_size);
      if (sz) metaParts.push(sz);
    } else if (m.url) {
      metaParts.push(safeUrlHost(m.url));
    }

    const badges = [];
    if (m.kind !== "lkpd" && m.kind !== "ppt") {
      badges.push(`<span class="lt-praktik-chip ${m.kind === "link" ? "is-link" : "is-bahan"}">${escapeHtml(PRAKTIK_KIND_LABEL[m.kind] || m.kind)}</span>`);
    }
    if (m.source_tag === "injected") {
      badges.push(`<span class="lt-praktik-chip is-modul">Modul</span>`);
    }

    const hasDesc = Boolean(m.description && m.description.trim());
    const primaryAction = m.has_file
      ? `<a href="${escapeHtml(m.download_url)}" class="duo-btn duo-btn-blue lt-praktik-action" download>Unduh</a>`
      : `<a href="${escapeHtml(m.url || "#")}" target="_blank" rel="noopener noreferrer" class="duo-btn duo-btn-blue lt-praktik-action">Buka</a>`;

    el.innerHTML = `
      <div class="lt-praktik-row">
        <div class="min-w-0 flex-1 space-y-1">
          <div class="flex flex-wrap items-center gap-1.5">
            <p class="text-xs sm:text-sm font-extrabold text-eel leading-snug">${escapeHtml(m.title)}</p>
            ${badges.join("")}
          </div>
          <p class="text-[11px] font-bold text-wolf lt-tabular truncate">${escapeHtml(metaParts.join(" · ") || "Lampiran")}</p>
        </div>
        <div class="flex flex-wrap items-center gap-1.5 shrink-0 lt-praktik-actions">
          ${hasDesc ? `<button type="button" class="acc-trigger duo-btn duo-btn-ghost lt-praktik-action" aria-expanded="false">Detail <span class="acc-chev">&#9662;</span></button>` : ""}
          ${primaryAction}
          <button type="button" data-action="edit" class="duo-btn duo-btn-ghost lt-praktik-action" title="Edit lampiran" aria-label="Edit ${escapeHtml(m.title)}">Edit</button>
          <button type="button" data-action="delete" class="duo-btn duo-btn-ghost lt-praktik-action text-cardinal-shade" title="Hapus lampiran" aria-label="Hapus ${escapeHtml(m.title)}">&times;</button>
        </div>
      </div>
      ${hasDesc ? `
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="px-3.5 pb-3 pt-1 text-xs font-bold text-wolf border-t border-swan bg-white">
              ${escapeHtml(m.description)}
              ${m.original_filename ? `<p class="mt-1 text-[11px] text-hare font-num truncate">${escapeHtml(m.original_filename)}</p>` : ""}
            </div>
          </div>
        </div>` : ""}
    `;

    el.querySelector('[data-action="edit"]').onclick = () => openPraktikForm(m);
    el.querySelector('[data-action="delete"]').onclick = () => confirmDeletePraktikMaterial(m);
    box.appendChild(el);
  });
}

async function submitPraktikMaterial(event) {
  event.preventDefault();
  if (!currentSessionId) {
    showToast("Pilih sesi terlebih dahulu.", "error");
    return;
  }

  const kind = document.getElementById("pf-kind").value;
  const title = document.getElementById("pf-title").value.trim();
  const description = document.getElementById("pf-desc").value.trim();
  const urlVal = document.getElementById("pf-url").value.trim();
  const submitBtn = document.getElementById("pf-submit-btn");

  if (!title) {
    showToast("Judul lampiran wajib diisi.", "error");
    return;
  }

  const payload = { kind, title, description };
  if (praktikSourceMode === "file") {
    if (praktikPickedFile) {
      payload.file_name = praktikPickedFile.name;
      payload.file_content_base64 = praktikPickedFile.base64;
      payload.mime_type = praktikPickedFile.mime;
    } else if (!praktikEditingId) {
      showToast("Pilih berkas untuk diunggah atau ubah ke mode Tautan URL.", "error");
      return;
    }
  } else {
    if (!urlVal) {
      showToast("Isi tautan URL terlebih dahulu.", "error");
      return;
    }
    payload.url = urlVal;
    if (praktikEditingId) payload.remove_file = true;
  }

  const isEdit = Boolean(praktikEditingId);
  const endpoint = isEdit
    ? `${API_BASE}/api/sessions/${encodeURIComponent(currentSessionId)}/materials/${encodeURIComponent(praktikEditingId)}`
    : `${API_BASE}/api/sessions/${encodeURIComponent(currentSessionId)}/materials`;

  if (submitBtn) submitBtn.disabled = true;
  try {
    const res = await fetch(endpoint, {
      method: isEdit ? "PATCH" : "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.detail || "Gagal menyimpan lampiran.");
    showToast(isEdit ? "Lampiran diperbarui." : "Lampiran ditambahkan.", "success");
    closePraktikForm();
    await loadSessionMaterials();
  } catch (err) {
    showToast(err.message || "Gagal menyimpan lampiran.", "error");
  } finally {
    if (submitBtn) submitBtn.disabled = false;
  }
}

function confirmDeletePraktikMaterial(material) {
  openConfirmModal({
    title: "Hapus lampiran ini?",
    body: `"${material.title}" akan dihapus dari Stasiun Praktik pertemuan ini.`,
    okLabel: "Hapus",
    onConfirm: async () => {
      const res = await fetch(
        `${API_BASE}/api/sessions/${encodeURIComponent(currentSessionId)}/materials/${encodeURIComponent(material.id)}`,
        { method: "DELETE" }
      );
      if (!res.ok) {
        const d = await res.json().catch(() => ({}));
        showToast(d.detail || "Gagal menghapus lampiran.", "error");
        return;
      }
      showToast("Lampiran dihapus.", "success");
      await loadSessionMaterials();
    },
  });
}

function confirmInjectModulAjar() {
  if (!currentSessionId) return;
  const sNum = (praktikMaterialsCache && praktikMaterialsCache.session_number) || "?";
  const pCount = (praktikMaterialsCache && praktikMaterialsCache.preset_count) || 0;
  openConfirmModal({
    title: `Impor Modul Ajar Sesi ${sNum}?`,
    body: `Menyalin hingga ${pCount} berkas milik sendiri (LKPD, PPT, Bahan Ajar & Pendukung) dari folder modul_ajar. Berkas yang sudah ada akan dilewati.`,
    okLabel: "Impor",
    onConfirm: async () => {
      const btn = document.getElementById("btn-praktik-inject");
      if (btn) btn.disabled = true;
      try {
        const res = await fetch(
          `${API_BASE}/api/sessions/${encodeURIComponent(currentSessionId)}/materials/inject-modul-ajar`,
          { method: "POST" }
        );
        const data = await res.json().catch(() => ({}));
        if (!res.ok) throw new Error(data.detail || "Gagal mengimpor Modul Ajar.");
        showToast(data.message || "Impor Modul Ajar selesai.", "success");
        await loadSessionMaterials();
      } catch (err) {
        showToast(err.message || "Gagal mengimpor Modul Ajar.", "error");
      } finally {
        if (btn) btn.disabled = false;
      }
    },
  });
}
