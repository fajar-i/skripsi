const API_BASE = window.location.origin;
const WS_URL = `${window.location.protocol === "https:" ? "wss:" : "ws:"}//${window.location.host}/api/teacher/ws/ambient`;

// KC list and fixed meeting presets of the active content bank (VoIP or nirkabel), loaded from /api/teacher/kcs at startup.
let KC_META = [];
let KC_KEYS = [];
let KC_BY_ID = {};
let MEETING_PRESETS = [];
let ACTIVE_BANK_INFO = { bank: "", label: "" };

function formatKcScopeLabel(allowedKcIds) {
  if (!Array.isArray(allowedKcIds) || allowedKcIds.length === 0) {
    return KC_META.length ? `Semua topik (${KC_META.length} KC)` : "Semua topik";
  }
  const allowedSet = new Set(allowedKcIds);
  if (KC_META.length && KC_META.every(k => allowedSet.has(k.id))) {
    const first = KC_META[0].code;
    const last = KC_META[KC_META.length - 1].code;
    return `${first}–${last} (Semua)`;
  }
  const indices = [];
  KC_META.forEach((k, idx) => {
    if (allowedSet.has(k.id)) indices.push(idx);
  });
  if (indices.length > 0) {
    const isContiguous = indices.every((v, i) => i === 0 || v === indices[i - 1] + 1);
    if (isContiguous && indices.length >= 2) {
      return `${KC_META[indices[0]].code}–${KC_META[indices[indices.length - 1]].code} (${indices.length} KC)`;
    }
    return indices.map(i => KC_META[i].code).join(", ");
  }
  return `${allowedKcIds.length} KC`;
}

async function loadKcMeta() {
  try {
    const res = await fetch(`${API_BASE}/api/teacher/kcs`);
    if (!res.ok) return;
    const data = await res.json();
    ACTIVE_BANK_INFO = { bank: data.bank || "", label: data.label || "" };
    KC_META = data.kcs || [];
    KC_KEYS = KC_META.map(k => k.id);
    KC_BY_ID = Object.fromEntries(KC_META.map(k => [k.id, k]));
    MEETING_PRESETS = data.presets || [];
    const badge = document.getElementById("tab-badge-topik");
    if (badge) badge.textContent = KC_META.length;
    const mBadge = document.getElementById("materi-count-badge");
    if (mBadge) mBadge.textContent = KC_META.length;
    const streamBank = document.getElementById("stream-bank-label");
    if (streamBank && ACTIVE_BANK_INFO.label) streamBank.textContent = ACTIVE_BANK_INFO.label;
    if (typeof renderCreateSessionKcPicker === "function") renderCreateSessionKcPicker();
    if (typeof renderMateriTab === "function") renderMateriTab();
    renderStreamFeed();
    renderSidebarNav();
    if (typeof renderSessionCardsInModal === "function") renderSessionCardsInModal();
  } catch (e) {
    console.error("KC list:", e);
  }
}

let ws = null;
let fallbackPollTimer = null;
let pingTimer = null;
let currentSessionId = null;
let currentReviewScopeId = null;
let selectedClassRombel = "XI TKJ 1";
let sessionsList = [];
let activeConfirmCallback = null;
let activeTeacherView = "home"; // home | beranda | pertemuan | siswa | nilai | session | praktik | formatif
let activeTeacherTab = "topik"; // Privacy-first default inside Formatif
let activePraktikTab = "lkpd";
let openStuckCode = null;
let openKcId = null;

const CLASS_TABS = ["beranda", "pertemuan", "siswa", "nilai"];
const TEACHER_TAB_ORDER = ["topik", "bantu", "siswa", "ringkasan", "soal"];
const PRAKTIK_TAB_ORDER = ["lkpd", "materi"];
const ALL_TEACHER_VIEWS = ["home", "beranda", "pertemuan", "siswa", "nilai", "session", "praktik", "formatif", "review", "review-detail", "riset"];

// ---------- Client-side Google Classroom Route Hierarchy ----------
function parseTeacherRoute(pathname) {
  const clean = String(pathname || "").replace(/\/+$/, "") || "/teacher";
  if (clean === "/teacher" || clean === "/teacher/home") return { view: "home", sessionId: null, reviewScopeId: null };
  if (clean === "/teacher/riset") return { view: "riset", sessionId: null, reviewScopeId: null };
  if (clean === "/teacher/review") return { view: "review", sessionId: null, reviewScopeId: null };
  const rm = clean.match(/^\/teacher\/review\/([^/]+)$/);
  if (rm) return { view: "review-detail", sessionId: null, reviewScopeId: decodeURIComponent(rm[1]) };
  if (clean === "/teacher/class" || clean === "/teacher/class/beranda") return { view: "beranda", sessionId: null, reviewScopeId: null };
  if (clean === "/teacher/class/pertemuan") return { view: "pertemuan", sessionId: null, reviewScopeId: null };
  if (clean === "/teacher/class/siswa" || clean === "/teacher/class/manage") return { view: "siswa", sessionId: null, reviewScopeId: null };
  if (clean === "/teacher/class/nilai") return { view: "nilai", sessionId: null, reviewScopeId: null };
  if (clean === "/teacher/class/session") return { view: "session", sessionId: null, reviewScopeId: null };
  const m = clean.match(/^\/teacher\/class\/session\/([^/]+)(?:\/(praktik|formatif|tes))?$/);
  if (m) {
    const sub = m[2];
    if (sub === "tes") return { view: "nilai", sessionId: decodeURIComponent(m[1]), reviewScopeId: null };
    return { view: sub || "session", sessionId: decodeURIComponent(m[1]), reviewScopeId: null };
  }
  return { view: "home", sessionId: null, reviewScopeId: null };
}

function buildTeacherUrl(view, sessionId, reviewScopeId) {
  const sid = sessionId || currentSessionId;
  const rsid = reviewScopeId || currentReviewScopeId;
  if (view === "home") return "/teacher/home";
  if (view === "riset") return "/teacher/riset";
  if (view === "review") return "/teacher/review";
  if (view === "review-detail") return rsid ? `/teacher/review/${encodeURIComponent(rsid)}` : "/teacher/review";
  if (view === "beranda") return "/teacher/class";
  if (view === "pertemuan") return "/teacher/class/pertemuan";
  if (view === "siswa") return "/teacher/class/siswa";
  if (view === "nilai") return "/teacher/class/nilai";
  if (view === "praktik") return sid ? `/teacher/class/session/${encodeURIComponent(sid)}/praktik` : "/teacher/class/session";
  if (view === "formatif") return sid ? `/teacher/class/session/${encodeURIComponent(sid)}/formatif` : "/teacher/class/session";
  return sid ? `/teacher/class/session/${encodeURIComponent(sid)}` : "/teacher/class/session";
}

// ---------- Collapsible Sidebar (Google Classroom style) ----------
const SIDEBAR_PREF_KEY = "logitrace_teacher_sidebar";

function isDesktopViewport() {
  return window.innerWidth >= 900;
}

function setSidebarOpen(open, persist = false) {
  const shell = document.getElementById("lt-shell");
  const sb = document.getElementById("lt-sidebar");
  const backdrop = document.getElementById("lt-sidebar-backdrop");
  const btn = document.getElementById("btn-sidebar-toggle");
  if (!shell || !sb) return;
  shell.dataset.sidebar = open ? "open" : "closed";
  sb.dataset.open = open ? "true" : "false";
  if (backdrop) backdrop.dataset.open = (open && !isDesktopViewport()) ? "true" : "false";
  if (btn) btn.setAttribute("aria-expanded", open ? "true" : "false");
  if (persist && isDesktopViewport()) {
    try { localStorage.setItem(SIDEBAR_PREF_KEY, open ? "1" : "0"); } catch (e) {}
  }
  window.setTimeout(() => {
    if (typeof ltRefreshAllTabIndicators === "function") ltRefreshAllTabIndicators();
  }, 340);
}

function toggleSidebar(forceState) {
  const sb = document.getElementById("lt-sidebar");
  if (!sb) return;
  const open = typeof forceState === "boolean" ? forceState : sb.dataset.open !== "true";
  setSidebarOpen(open, true);
}

function closeSidebarOnMobile() {
  if (!isDesktopViewport()) setSidebarOpen(false, false);
}

function toggleSidebarGroup(btn) {
  const group = btn.closest(".lt-sb-group");
  if (!group) return;
  const open = group.dataset.open !== "false";
  group.dataset.open = open ? "false" : "true";
  btn.setAttribute("aria-expanded", open ? "false" : "true");
}

function openSidebarReview() {
  closeSidebarOnMobile();
  navigateTeacher("review");
}

function initSidebarState() {
  if (!isDesktopViewport()) {
    setSidebarOpen(false, false);
    return;
  }
  let saved = "1";
  try { saved = localStorage.getItem(SIDEBAR_PREF_KEY) || "1"; } catch (e) {}
  setSidebarOpen(saved !== "0", false);
}

function renderSidebarNav() {
  const classList = document.getElementById("sb-class-list");
  const sesList = document.getElementById("sb-session-list");
  const sbHome = document.getElementById("sb-home");
  const sbReview = document.getElementById("sb-review");
  const sbRiset = document.getElementById("sb-riset");
  if (sbHome) sbHome.dataset.active = String(activeTeacherView === "home");
  if (sbReview) sbReview.dataset.active = String(activeTeacherView === "review" || activeTeacherView === "review-detail");
  if (sbRiset) sbRiset.dataset.active = String(activeTeacherView === "riset");

  if (classList) {
    const rombels = [...new Set(sessionsList.map(s => s.class_rombel || "XI TKJ 1"))];
    if (!rombels.length) rombels.push(selectedClassRombel);
    const inClass = CLASS_TABS.includes(activeTeacherView);
    classList.innerHTML = rombels.map(r => `
      <button type="button" class="lt-sb-item" data-active="${inClass && r === selectedClassRombel}" data-rombel="${escapeHtml(r)}">
        <span class="lt-sb-avatar">${escapeHtml((r[0] || "K").toUpperCase())}</span>
        <span class="lt-sb-text">
          <span class="lt-sb-title">${escapeHtml(r)}</span>
          <span class="lt-sb-sub">${escapeHtml(ACTIVE_BANK_INFO.label || "Kelas")}</span>
        </span>
      </button>`).join("");
    classList.querySelectorAll("button").forEach(b => {
      b.onclick = () => {
        selectedClassRombel = b.dataset.rombel;
        closeSidebarOnMobile();
        navigateTeacher("beranda");
      };
    });
  }

  if (sesList) {
    const sorted = [...sessionsList].sort((a, b) =>
      (a.session_number - b.session_number) || String(a.created_at).localeCompare(String(b.created_at)));
    const inSession = ["session", "praktik", "formatif"].includes(activeTeacherView);
    sesList.innerHTML = sorted.length
      ? sorted.map(s => `
        <button type="button" class="lt-sb-item" data-active="${inSession && s.id === currentSessionId && activeTeacherTab !== "soal"}" data-sid="${escapeHtml(s.id)}">
          <span class="lt-sb-avatar ${s.is_active ? "is-green" : "is-slate"}">${s.session_number}</span>
          <span class="lt-sb-text">
            <span class="lt-sb-title">${escapeHtml(s.title)}</span>
            <span class="lt-sb-sub">${s.is_active ? "Aktif" : "Arsip"} · ${escapeHtml(formatKcScopeLabel(s.allowed_kc_ids))} · ${s.max_items} soal</span>
          </span>
        </button>`).join("")
      : `<p class="px-4 py-2 text-xs font-bold text-wolf">Belum ada sesi.</p>`;
    sesList.querySelectorAll("button[data-sid]").forEach(b => {
      b.onclick = () => {
        closeSidebarOnMobile();
        openSessionDashboard(b.dataset.sid);
      };
    });
  }
}

document.addEventListener("DOMContentLoaded", initSidebarState);
window.addEventListener("resize", () => {
  const backdrop = document.getElementById("lt-sidebar-backdrop");
  if (backdrop && isDesktopViewport()) backdrop.dataset.open = "false";
});

function updateNavbarChrome(view) {
  const tabbarWrap = document.getElementById("class-tabbar-wrap");
  const isClassView = CLASS_TABS.includes(view);

  if (tabbarWrap) {
    tabbarWrap.classList.toggle("hidden", !isClassView);
    if (isClassView) {
      CLASS_TABS.forEach(k => {
        const t = document.getElementById(`ctab-${k}`);
        if (t) t.setAttribute("aria-selected", k === view ? "true" : "false");
      });
    }
  }

  // Breadcrumbs: LogiTrace > Kelas > Sesi > Subpage (or LogiTrace > Tinjau Soal [> Sesi X / Bank umum] / Data Riset)
  const isReview = view === "review";
  const isReviewDetail = view === "review-detail";
  const isRiset = view === "riset";
  const showClass = view !== "home" && !isReview && !isReviewDetail && !isRiset;
  const showSession = ["session", "praktik", "formatif"].includes(view);
  const showReviewCrumb = isReviewDetail;
  const showSub = view === "praktik" || view === "formatif" || isReview || isReviewDetail || isRiset;

  ["crumb-sep-class", "crumb-btn-class"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.toggle("hidden", !showClass);
  });
  ["crumb-sep-session", "crumb-btn-session"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.toggle("hidden", !showSession);
  });
  ["crumb-sep-review", "crumb-btn-review"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.toggle("hidden", !showReviewCrumb);
  });
  ["crumb-sep-sub", "crumb-sub-label"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.classList.toggle("hidden", !showSub);
  });

  const clsTitle = document.getElementById("crumb-class-title");
  if (clsTitle) clsTitle.textContent = selectedClassRombel;

  const s = sessionsList.find(x => x.id === currentSessionId);
  const sesTitle = document.getElementById("crumb-session-title");
  const sesSub = document.getElementById("crumb-session-sub");
  if (sesTitle) sesTitle.textContent = s ? `Sesi ${s.session_number}` : "Sesi";
  if (sesSub) sesSub.textContent = s ? (s.is_active ? "Aktif" : "Arsip") : "Pertemuan";

  const subLbl = document.getElementById("crumb-sub-label");
  if (subLbl) {
    if (isReview) subLbl.textContent = "Tinjau Soal";
    else if (isRiset) subLbl.textContent = "Data Riset";
    else if (isReviewDetail) {
      if (currentReviewScopeId === "unassigned") subLbl.textContent = "Bank umum";
      else {
        const rs = sessionsList.find(x => x.id === currentReviewScopeId);
        subLbl.textContent = rs ? `Sesi ${rs.session_number}` : "Detail";
      }
    } else subLbl.textContent = view === "praktik" ? "Praktik" : (view === "formatif" ? "Formatif" : "");
  }

  renderSidebarNav();
}

function goNavBack() {
  if (CLASS_TABS.includes(activeTeacherView)) {
    navigateTeacher("home");
  } else if (activeTeacherView === "session") {
    navigateTeacher("pertemuan");
  } else if (activeTeacherView === "praktik" || activeTeacherView === "formatif") {
    navigateTeacher("session", { sessionId: currentSessionId });
  } else if (activeTeacherView === "review-detail") {
    navigateTeacher("review");
  } else if (activeTeacherView === "review" || activeTeacherView === "riset") {
    navigateTeacher("home");
  }
}

function navigateTeacher(view, opts = {}) {
  const { sessionId = null, reviewScopeId = null, replace = false } = opts;
  if (!ALL_TEACHER_VIEWS.includes(view)) view = "home";
  if (sessionId) currentSessionId = sessionId;
  if (reviewScopeId) currentReviewScopeId = reviewScopeId;
  if (view === "review") currentReviewScopeId = null;

  const prevView = activeTeacherView;
  let direction = "enter";
  if (CLASS_TABS.includes(prevView) && CLASS_TABS.includes(view)) {
    direction = CLASS_TABS.indexOf(view) > CLASS_TABS.indexOf(prevView) ? "right" : (CLASS_TABS.indexOf(view) < CLASS_TABS.indexOf(prevView) ? "left" : "enter");
  }

  const targetUrl = buildTeacherUrl(view, sessionId || currentSessionId, reviewScopeId || currentReviewScopeId);
  if (window.location.pathname !== targetUrl) {
    window.history[replace ? "replaceState" : "pushState"]({ view, sessionId: currentSessionId, reviewScopeId: currentReviewScopeId }, "", targetUrl);
  }
  applyTeacherView(view, direction);
}

function applyTeacherView(view, direction = "enter") {
  activeTeacherView = view;
  ALL_TEACHER_VIEWS.forEach(v => {
    const el = document.getElementById(`teacher-view-${v}`);
    if (el) {
      el.classList.toggle("hidden", v !== view);
      if (v === view && typeof ltReplayPanel === "function") ltReplayPanel(el, direction);
    }
  });
  updateNavbarChrome(view);
  toggleHeroPanel(null);

  window.requestAnimationFrame(() => {
    if (typeof ltRefreshAllTabIndicators === "function") ltRefreshAllTabIndicators();
  });

  if (view === "home") {
    renderClassCards();
  } else if (view === "beranda") {
    renderStreamFeed();
    if (typeof loadClassCode === "function") loadClassCode();
  } else if (view === "pertemuan") {
    if (typeof renderSessionCardsInModal === "function") renderSessionCardsInModal();
  } else if (view === "siswa") {
    if (typeof loadCardsTab === "function") loadCardsTab();
  } else if (view === "nilai") {
    refreshAmbientState();
    if (typeof refreshTestsPanel === "function") refreshTestsPanel();
  } else if (view === "session") {
    refreshAmbientState();
    if (typeof loadSessionMaterials === "function") loadSessionMaterials({ silent: true });
  } else if (view === "praktik") {
    const lbl = document.getElementById("praktik-session-label");
    if (lbl && typeof currentSessionLabel === "function") lbl.textContent = currentSessionLabel();
    switchPraktikTab("lkpd");
    if (typeof loadSessionMaterials === "function") loadSessionMaterials();
  } else if (view === "formatif") {
    switchTeacherTab("topik");
    refreshAmbientState();
    if (typeof loadSessionItemStats === "function") loadSessionItemStats();
  } else if (view === "review" || view === "review-detail") {
    if (typeof loadReviewQueue === "function") loadReviewQueue();
  } else if (view === "riset") {
    if (typeof refreshRisetPanel === "function") refreshRisetPanel();
  }
  syncTimerButtons();
}

function showTeacherView(view, opts) { navigateTeacher(view, opts); }

function openSessionSubpage(subpage) {
  if (subpage === "praktik" || subpage === "formatif") {
    navigateTeacher(subpage, { sessionId: currentSessionId });
  } else if (subpage === "tes") {
    navigateTeacher("nilai");
  }
}

window.addEventListener("popstate", () => {
  const route = parseTeacherRoute(window.location.pathname);
  if (route.sessionId) currentSessionId = route.sessionId;
  currentReviewScopeId = route.reviewScopeId || null;
  applyTeacherView(route.view);
});

// Exclusive drawers inside Stasiun Formatif Hero Header (Status vs Blue Play button)
function toggleHeroPanel(which) {
  const statusDrawer = document.getElementById("hero-status-drawer");
  const startDrawer = document.getElementById("mulai-sesi-drawer");
  const statusBtn = document.getElementById("btn-hero-status");
  const startBtn = document.getElementById("btn-mulai-sesi");
  const statusChev = document.getElementById("hero-status-chev");
  if (!statusDrawer || !startDrawer) return;

  const openStatus = which === "status" && statusDrawer.dataset.open !== "true";
  const openStart = which === "start" && startDrawer.dataset.open !== "true";

  statusDrawer.dataset.open = openStatus ? "true" : "false";
  startDrawer.dataset.open = openStart ? "true" : "false";
  if (statusBtn) statusBtn.setAttribute("aria-expanded", openStatus ? "true" : "false");
  if (startBtn) startBtn.setAttribute("aria-expanded", openStart ? "true" : "false");
  if (statusChev) statusChev.style.transform = openStatus ? "rotate(180deg)" : "rotate(0deg)";

  if (openStart && typeof loadClassCode === "function") loadClassCode();
}

// Stasiun Praktik tabs
function switchPraktikTab(tab) {
  if (!PRAKTIK_TAB_ORDER.includes(tab)) return;
  const prevIdx = PRAKTIK_TAB_ORDER.indexOf(activePraktikTab);
  const nextIdx = PRAKTIK_TAB_ORDER.indexOf(tab);
  const direction = nextIdx > prevIdx ? "right" : (nextIdx < prevIdx ? "left" : "enter");
  activePraktikTab = tab;

  PRAKTIK_TAB_ORDER.forEach(key => {
    const btn = document.getElementById(`ptab-${key}`);
    const panel = document.getElementById(`ppanel-${key}`);
    if (btn) btn.setAttribute("aria-selected", key === tab ? "true" : "false");
    if (panel) {
      panel.classList.toggle("hidden", key !== tab);
      if (key === tab && typeof ltReplayPanel === "function") ltReplayPanel(panel, direction);
    }
  });
  const tablist = document.getElementById("praktik-tablist");
  if (tablist && typeof ltUpdateTabIndicator === "function") ltUpdateTabIndicator(tablist);
  if (tab === "materi" && typeof renderMateriTab === "function") renderMateriTab();
}

// Stasiun Formatif tabs (Topik default -> Bantu -> Siswa -> Ringkasan -> Soal)
function switchTeacherTab(tab) {
  if (!TEACHER_TAB_ORDER.includes(tab)) return;
  const prevIdx = TEACHER_TAB_ORDER.indexOf(activeTeacherTab);
  const nextIdx = TEACHER_TAB_ORDER.indexOf(tab);
  const direction = nextIdx > prevIdx ? "right" : (nextIdx < prevIdx ? "left" : "enter");
  activeTeacherTab = tab;

  TEACHER_TAB_ORDER.forEach(key => {
    const btn = document.getElementById(`ttab-${key}`);
    const panel = document.getElementById(`tpanel-${key}`);
    if (btn) btn.setAttribute("aria-selected", key === tab ? "true" : "false");
    if (panel) {
      panel.classList.toggle("hidden", key !== tab);
      if (key === tab && typeof ltReplayPanel === "function") ltReplayPanel(panel, direction);
    }
  });
  const tablist = document.getElementById("session-tablist");
  if (tablist && typeof ltUpdateTabIndicator === "function") ltUpdateTabIndicator(tablist);
  renderSidebarNav();

  if (tab === "ringkasan" && typeof loadSummaryInline === "function") loadSummaryInline();
  if (tab === "soal" && typeof loadSessionItemStats === "function") loadSessionItemStats();
}

function refreshAllTeacherData() {
  loadSessions();
  refreshAmbientState();
  if (activeTeacherView === "siswa" && typeof loadCardsTab === "function") loadCardsTab();
  if (activeTeacherView === "nilai" && typeof refreshTestsPanel === "function") refreshTestsPanel();
  if (activeTeacherView === "formatif" && activeTeacherTab === "ringkasan" && typeof loadSummaryInline === "function") loadSummaryInline();
  if (activeTeacherView === "formatif" && activeTeacherTab === "soal" && typeof loadSessionItemStats === "function") loadSessionItemStats();
  if (activeTeacherView === "riset" && typeof refreshRisetPanel === "function") refreshRisetPanel();
  if ((activeTeacherView === "praktik" || activeTeacherView === "session") && typeof loadSessionMaterials === "function") loadSessionMaterials({ silent: true });
  if ((activeTeacherView === "review" || activeTeacherView === "review-detail") && typeof loadReviewQueue === "function") loadReviewQueue();
}

// Preserve open accordion state across live WebSocket updates
document.addEventListener("click", (e) => {
  const trigger = e.target.closest(".acc-trigger");
  if (!trigger) return;
  const item = trigger.closest(".acc-item");
  if (!item) return;
  queueMicrotask(() => {
    if (item.dataset.studentCode) openStuckCode = item.dataset.open === "true" ? item.dataset.studentCode : null;
    if (item.dataset.kcId) openKcId = item.dataset.open === "true" ? item.dataset.kcId : null;
  });
});

// Station Rotation 35-minute Timer + Kelompok A/B Round Swap
let timerSeconds = 35 * 60;
let timerInterval = null;
let isTimerRunning = false;
let rotationRound = 1; // 1: A->Praktik, B->Formatif | 2: B->Praktik, A->Formatif

function getCurrentSession() {
  return sessionsList.find(x => x.id === currentSessionId) || null;
}

function hasAnyActiveSession() {
  return sessionsList.some(x => x.is_active);
}

function canStartTimerForContext(context = "session") {
  if (context === "stream") return hasAnyActiveSession();
  if (context === "projector" && (activeTeacherView === "home" || CLASS_TABS.includes(activeTeacherView))) {
    return hasAnyActiveSession();
  }
  const s = getCurrentSession();
  return Boolean(s && s.is_active);
}

function syncTimerButtons() {
  const playGlyph = isTimerRunning ? "&#10074;&#10074;" : "&#9654;";
  const btnConfigs = [
    { id: "btn-timer-toggle", canStart: canStartTimerForContext("session"), reason: "Aktifkan sesi terlebih dahulu" },
    { id: "overview-timer-btn", canStart: canStartTimerForContext("session"), reason: "Aktifkan sesi terlebih dahulu" },
    { id: "stream-timer-btn", canStart: canStartTimerForContext("stream"), reason: "Tidak ada sesi aktif" }
  ];
  btnConfigs.forEach(({ id, canStart, reason }) => {
    const el = document.getElementById(id);
    if (!el) return;
    el.innerHTML = playGlyph;
    const blocked = !isTimerRunning && !canStart;
    el.disabled = blocked;
    el.title = blocked ? reason : (isTimerRunning ? "Jeda timer" : "Mulai timer");
  });
  const projBtn = document.getElementById("proj-timer-btn");
  if (projBtn) {
    const projBlocked = !isTimerRunning && !canStartTimerForContext("projector");
    projBtn.innerHTML = isTimerRunning ? "&#10074;&#10074; Jeda" : "&#9654; Mulai";
    projBtn.className = `duo-btn ${isTimerRunning ? "duo-btn-ghost" : "duo-btn-green"} px-5 py-2.5 text-xs`;
    projBtn.disabled = projBlocked;
    projBtn.title = projBlocked ? "Aktifkan sesi terlebih dahulu" : (isTimerRunning ? "Jeda timer" : "Mulai timer");
  }
  const ovMulai = document.getElementById("btn-overview-mulai");
  if (ovMulai) {
    ovMulai.innerHTML = isTimerRunning ? "&#10074;&#10074; Jeda Sesi" : "&#9654; Mulai Sesi";
    ovMulai.className = `duo-btn ${isTimerRunning ? "duo-btn-ghost" : "duo-btn-green"} px-4 py-2.5 text-xs`;
  }
  const chip = document.getElementById("mulai-sesi-timer-chip");
  if (chip) chip.classList.toggle("hidden", !isTimerRunning && timerSeconds === 35 * 60);
}

function renderRotationCards() {
  const pGrp = rotationRound === 1 ? "A" : "B";
  const fGrp = rotationRound === 1 ? "B" : "A";
  const badge = document.getElementById("proj-round-badge");
  if (badge) badge.textContent = `Putaran ${rotationRound}`;
  const pw = document.getElementById("proj-praktik-wm");
  const fw = document.getElementById("proj-formatif-wm");
  if (pw) pw.textContent = pGrp;
  if (fw) fw.textContent = fGrp;
  const pg = document.getElementById("proj-praktik-group");
  const fg = document.getElementById("proj-formatif-group");
  if (pg) pg.textContent = `Kelompok ${pGrp}`;
  if (fg) fg.textContent = `Kelompok ${fGrp}`;
  const op = document.getElementById("overview-praktik-group");
  const of = document.getElementById("overview-formatif-group");
  if (op) {
    const matCount = (typeof praktikMaterialsCache === "object" && praktikMaterialsCache && praktikMaterialsCache.session_id === currentSessionId)
      ? (praktikMaterialsCache.count || 0) : null;
    op.textContent = matCount !== null
      ? `Kelompok ${pGrp} · ${matCount} lampiran · Materi`
      : `Kelompok ${pGrp} · LKPD · PPT · Materi`;
  }
  if (of) of.textContent = `Kelompok ${fGrp}`;
  const pt = document.getElementById("proj-session-title");
  if (pt && typeof currentSessionLabel === "function") pt.textContent = currentSessionLabel();
}

function toggleRotationRound() {
  rotationRound = rotationRound === 1 ? 2 : 1;
  renderRotationCards();
  showToast(`Rotasi ditukar: Kelompok ${rotationRound === 1 ? "A" : "B"} → Praktik, Kelompok ${rotationRound === 1 ? "B" : "A"} → Formatif.`, "info");
}

function toggleRotationTimer(context = "session") {
  if (isTimerRunning) {
    clearInterval(timerInterval);
    isTimerRunning = false;
  } else {
    if (!canStartTimerForContext(context)) {
      showToast("Aktifkan sesi terlebih dahulu untuk memulai timer.", "error");
      syncTimerButtons();
      return;
    }
    isTimerRunning = true;
    timerInterval = setInterval(() => {
      if (timerSeconds > 0) {
        timerSeconds--;
        updateTimerDisplay();
      } else {
        clearInterval(timerInterval);
        isTimerRunning = false;
        syncTimerButtons();
        showToast("Waktu 35 menit selesai. Saatnya tukar kelompok A / B.", "success");
      }
    }, 1000);
  }
  syncTimerButtons();
}

function startSessionNow() {
  const s = getCurrentSession();
  if (!s) {
    showToast("Pilih atau buat sesi terlebih dahulu.", "error");
    return;
  }
  if (!s.is_active) {
    openConfirmModal({
      title: "Aktifkan & mulai sesi?",
      body: `Sesi "${s.title}" belum aktif. Aktifkan sekarang dan mulai timer 35 menit?`,
      okLabel: "Aktifkan & Mulai",
      onConfirm: async () => {
        const res = await fetch(`${API_BASE}/api/sessions/${s.id}/activate`, { method: "POST" });
        if (!res.ok) { showToast("Gagal mengaktifkan sesi.", "error"); return; }
        await loadSessions();
        await refreshAmbientState();
        if (!isTimerRunning) toggleRotationTimer("session");
        showToast("Sesi aktif & timer dimulai.", "success");
      }
    });
    return;
  }
  toggleRotationTimer("session");
  showToast(isTimerRunning ? "Timer sesi dimulai." : "Timer sesi dijeda.", "info");
}

function resetRotationTimer() {
  clearInterval(timerInterval);
  isTimerRunning = false;
  timerSeconds = 35 * 60;
  updateTimerDisplay();
  syncTimerButtons();
}

function updateTimerDisplay() {
  const m = Math.floor(timerSeconds / 60);
  const s = timerSeconds % 60;
  const formatted = `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  ["rotation-timer", "stream-timer-readout", "overview-timer-readout", "proj-timer-readout", "mulai-sesi-timer-chip"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = formatted;
  });
}

function toggleCurrentSessionStatus() {
  const s = sessionsList.find(x => x.id === currentSessionId);
  if (!s) return;
  if (s.is_active) {
    openConfirmModal({
      title: "Nonaktifkan sesi ini?",
      body: `Sesi "${s.title}" akan disetel Tidak Aktif. Data dan jawaban siswa tetap tersimpan.`,
      okLabel: "Nonaktifkan",
      onConfirm: async () => {
        const res = await fetch(`${API_BASE}/api/sessions/${s.id}/deactivate`, { method: "POST" });
        if (!res.ok) { showToast("Gagal menonaktifkan sesi.", "error"); return; }
        if (isTimerRunning) {
          clearInterval(timerInterval);
          isTimerRunning = false;
        }
        showToast("Sesi disetel tidak aktif.", "success");
        await loadSessions();
        await refreshAmbientState();
      }
    });
  } else {
    openConfirmModal({
      title: "Aktifkan sesi ini?",
      body: `Siswa akan mengerjakan "${s.title}". Sesi lain yang aktif menjadi arsip.`,
      okLabel: "Aktifkan",
      onConfirm: async () => {
        const res = await fetch(`${API_BASE}/api/sessions/${s.id}/activate`, { method: "POST" });
        if (!res.ok) { showToast("Gagal mengaktifkan sesi.", "error"); return; }
        showToast("Sesi diaktifkan.", "success");
        await loadSessions();
        await refreshAmbientState();
      }
    });
  }
}

function escapeHtml(str) {
  if (!str) return "";
  return String(str)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;")
    .replace(/'/g, "&#039;");
}

function showToast(message, type = "info") {
  const container = document.getElementById("toast-container");
  const toast = document.createElement("div");

  let styleClass = "bg-eel text-white border-black/20";
  if (type === "success") styleClass = "bg-feather text-white border-feather-shade";
  if (type === "error") styleClass = "bg-cardinal text-white border-cardinal-shade";

  toast.className = `${styleClass} lt-enter px-4 py-3 rounded-2xl border-2 border-b-4 flex items-center gap-2.5 text-xs font-sans font-extrabold pointer-events-auto transition-all duration-300`;
  toast.textContent = String(message || "");
  container.appendChild(toast);

  setTimeout(() => {
    toast.classList.add("opacity-0", "translate-y-2");
    setTimeout(() => toast.remove(), 300);
  }, 4000);
}

// Custom Confirm Modal
function openConfirmModal({ title, body, okLabel, onConfirm }) {
  document.getElementById("confirm-title").textContent = title;
  document.getElementById("confirm-body").textContent = body;
  document.getElementById("confirm-ok-btn").textContent = okLabel || "Ya";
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
  if (e.key !== "Escape") return;
  if (!document.getElementById("modal-confirm").classList.contains("hidden")) {
    closeConfirmModal();
    return;
  }
  toggleHeroPanel(null);
});

// /teacher/home: Daftar Kelas
function renderClassCards() {
  const container = document.getElementById("teacher-class-cards");
  if (!container) return;

  const map = new Map();
  sessionsList.forEach(s => {
    const key = s.class_rombel || "XI TKJ 1";
    if (!map.has(key)) map.set(key, { rombel: key, sessions: [], active: null, totalStudents: 0 });
    const entry = map.get(key);
    entry.sessions.push(s);
    if (s.is_active) entry.active = s;
    if (s.total_students > entry.totalStudents) entry.totalStudents = s.total_students;
  });
  if (map.size === 0) {
    map.set(selectedClassRombel, { rombel: selectedClassRombel, sessions: [], active: null, totalStudents: 0 });
  }

  const classes = Array.from(map.values());
  const homeClsCnt = document.getElementById("home-class-count");
  if (homeClsCnt) homeClsCnt.textContent = classes.length;
  const totalStd = classes.reduce((acc, c) => acc + c.totalStudents, 0);
  const homeStdCnt = document.getElementById("home-student-count");
  if (homeStdCnt && totalStd > 0) homeStdCnt.textContent = totalStd;

  container.innerHTML = "";
  classes.forEach((cls, idx) => {
    const tone = cls.active ? "green" : "blue";
    const activeLabel = cls.active ? cls.active.title : `${cls.sessions.length} pertemuan`;
    const card = document.createElement("article");
    card.className = `lt-card lt-card-${tone}`;
    card.innerHTML = `
      <div class="lt-banner lt-banner-${tone} py-5 px-5" style="min-height:112px">
        <span class="wm-num" aria-hidden="true">${idx + 1}</span>
        ${ltVec("network", "vec-banner vec-sz-lg text-white")}
        <div class="relative z-10 space-y-1">
          <h3 class="font-display text-2xl font-extrabold text-white leading-tight">${escapeHtml(cls.rombel)}</h3>
          <p class="text-xs font-extrabold text-white/90 truncate" title="${escapeHtml(activeLabel)}">${escapeHtml(activeLabel)}</p>
        </div>
      </div>
      <div class="p-4 flex items-center justify-between gap-2 bg-polar">
        <span class="text-xs font-extrabold text-wolf lt-tabular">${cls.sessions.length} pertemuan · ${cls.totalStudents} siswa</span>
        <button type="button" class="duo-btn duo-btn-${tone === "green" ? "green" : "blue"} px-4 py-2 text-xs">Buka</button>
      </div>
    `;
    card.querySelector("button").onclick = () => {
      selectedClassRombel = cls.rombel;
      const t = document.getElementById("stream-class-title");
      if (t) t.textContent = cls.rombel;
      navigateTeacher("beranda");
    };
    container.appendChild(card);
  });
}

// /teacher/class (Beranda / Stream) right feed
function renderStreamFeed() {
  const box = document.getElementById("stream-feed-container");
  if (!box) return;
  if (!sessionsList.length) {
    box.innerHTML = `<div class="lt-card p-5 text-center text-xs font-bold text-wolf">Belum ada pertemuan. Buat di tab Pertemuan.</div>`;
    return;
  }

  const sorted = [...sessionsList].sort((a, b) =>
    (b.is_active - a.is_active) || (a.session_number - b.session_number) || String(a.created_at).localeCompare(String(b.created_at)));

  box.innerHTML = sorted.map(s => {
    const tone = s.is_active ? "green" : "slate";
    const total = s.total_students || (s.completed_count + s.in_progress_count + s.not_started_count) || 1;
    const pDone = (s.completed_count / total) * 100;
    const pProg = (s.in_progress_count / total) * 100;
    const scopeText = formatKcScopeLabel(s.allowed_kc_ids);
    return `
      <article class="lt-card lt-card-${tone}">
        <div class="lt-banner lt-banner-${tone} lt-banner-seamless py-4 px-5 flex flex-wrap items-center justify-between gap-3">
          <span class="wm-num wm-num-sm lt-tabular" aria-hidden="true">${s.session_number}</span>
          ${ltVec(s.is_active ? "network" : "clipboard", "vec-banner vec-sz-md text-white")}
          <div class="relative z-10 min-w-0 flex-1">
            <span class="text-[11px] font-extrabold uppercase text-white/90">${s.is_active ? "Aktif" : "Arsip"} · Sesi ${s.session_number} · ${escapeHtml(scopeText)} · ${s.max_items} soal</span>
            <p class="text-sm sm:text-base font-extrabold text-white leading-snug">${escapeHtml(s.title)}</p>
          </div>
          <button type="button" onclick="openSessionDashboard('${escapeHtml(s.id)}')" class="relative z-10 hdr-acc-btn" style="background:#FFFFFF;border-color:#FFFFFF;color:${s.is_active ? "#2D6A00" : "#303030"}">
            Buka
          </button>
        </div>
        <div class="lt-progress-strip flex items-center gap-3">
          <div class="lt-progress-track flex flex-1">
            <div class="bg-feather h-full spring-bar" style="width:${pDone}%"></div>
            <div class="bg-bee h-full spring-bar" style="width:${pProg}%"></div>
          </div>
          <span class="text-xs font-extrabold text-wolf lt-tabular shrink-0">${s.completed_count}/${total}</span>
        </div>
      </article>`;
  }).join("");
}

// Session Management Helpers
async function loadSessions() {
  try {
    const res = await fetch(`${API_BASE}/api/sessions?class_rombel=${encodeURIComponent(selectedClassRombel)}`);
    if (!res.ok) throw new Error("Gagal mengambil data sesi");
    sessionsList = await res.json();

    const stdCount = sessionsList.length > 0 ? sessionsList[0].total_students : 0;
    if (stdCount) {
      ["home-student-count", "stream-student-count"].forEach(id => {
        const el = document.getElementById(id);
        if (el) el.textContent = stdCount;
      });
    }

    if (typeof loadClassCode === "function") loadClassCode();
    if (!currentSessionId && sessionsList.length > 0) {
      const active = sessionsList.find(s => s.is_active);
      currentSessionId = active ? active.id : sessionsList[0].id;
    }
    updateBannerTag();
    renderClassCards();
    renderStreamFeed();
    renderSidebarNav();
    if (typeof renderSessionCardsInModal === "function") renderSessionCardsInModal();
  } catch (err) {
    console.error("Error loading sessions:", err);
  }
}

function updateBannerTag() {
  const s = sessionsList.find(x => x.id === currentSessionId);
  const isActive = !s || s.is_active;

  [
    { card: "session-hero-card", banner: "session-hero-banner", tag: "banner-active-tag" },
    { card: "session-overview-card", banner: "session-overview-banner", tag: "overview-active-tag" }
  ].forEach(pair => {
    const card = document.getElementById(pair.card);
    const banner = document.getElementById(pair.banner);
    const tag = document.getElementById(pair.tag);
    if (tag) {
      tag.textContent = isActive ? "Aktif" : "Arsip";
      tag.className = isActive
        ? "px-2.5 py-0.5 rounded-full text-[11px] font-num font-bold uppercase bg-white/25 text-white border border-white/40"
        : "px-2.5 py-0.5 rounded-full text-[11px] font-num font-bold uppercase bg-black/20 text-white border border-white/25";
    }
    if (card) {
      card.classList.toggle("lt-card-green", isActive);
      card.classList.toggle("lt-card-slate", !isActive);
    }
    if (banner) {
      banner.classList.toggle("lt-banner-green", isActive);
      banner.classList.toggle("lt-banner-slate", !isActive);
    }
  });
  const infoDrawer = document.getElementById("hero-info-drawer");
  if (infoDrawer) infoDrawer.style.background = isActive ? "#3E9300" : "#383838";

  const statusLbl = document.getElementById("session-status-toggle-label");
  const statusDot = document.getElementById("session-status-toggle-dot");
  if (statusLbl) statusLbl.textContent = isActive ? "Set Tidak Aktif" : "Set Aktif";
  if (statusDot) statusDot.className = `lt-status-dot-live ${isActive ? "bg-feather" : "bg-hare"}`;
  const ovAudit = document.getElementById("overview-audit-link");
  if (ovAudit) {
    ovAudit.classList.toggle("hidden", !currentSessionId);
    if (currentSessionId) {
      ovAudit.href = `/api/export/audit-logs?session_id=${encodeURIComponent(currentSessionId)}`;
      ovAudit.setAttribute("download", `logitrace_audit_sesi_${s ? s.session_number : ""}.json`);
    }
  }
  renderRotationCards();
  syncTimerButtons();
  updateNavbarChrome(activeTeacherView);
}

function openSessionDashboard(sessionId) {
  if (!sessionId) return;
  openStuckCode = null;
  openKcId = null;
  navigateTeacher("session", { sessionId });
}

function promptResetAllCurrentSession() {
  if (!currentSessionId) {
    showToast("Pilih sesi terlebih dahulu.", "error");
    return;
  }
  openConfirmModal({
    title: "Ulangi seluruh kelas?",
    body:
      `Sesi: ${typeof currentSessionLabel === "function" ? currentSessionLabel() : ""}\n` +
      "Semua siswa kembali ke Soal 1. Log audit tetap tersimpan.",
    okLabel: "Ya, reset",
    onConfirm: async () => {
      try {
        const res = await fetch(`${API_BASE}/api/sessions/${currentSessionId}/reset-all`, { method: "POST" });
        if (!res.ok) throw new Error("Gagal me-reset sesi");
        const data = await res.json();
        showToast(data.message || "Seluruh kelas di-reset ke Soal 1.", "success");
        await loadSessions();
        await refreshAmbientState();
      } catch (err) {
        showToast("Gagal: " + err.message, "error");
      }
    }
  });
}

function quickResetStudent(studentCode) {
  if (!currentSessionId) return;
  openConfirmModal({
    title: `Reset ${studentCode}?`,
    body: `${studentCode} kembali ke Soal 1. Log audit tetap tersimpan.`,
    okLabel: "Ya, reset",
    onConfirm: async () => {
      try {
        const res = await fetch(`${API_BASE}/api/sessions/${currentSessionId}/reset-student/${studentCode}`, { method: "POST" });
        if (!res.ok) throw new Error("Gagal me-reset siswa");
        openStuckCode = null;
        showToast(`${studentCode} di-reset ke Soal 1.`, "success");
        await loadSessions();
        await refreshAmbientState();
      } catch (err) {
        showToast("Gagal: " + err.message, "error");
      }
    }
  });
}

const LEVELS = [
  { max: 0.35, label: "Belum paham", cell: "bg-cardinal text-white", text: "text-cardinal-shade", bar: "bg-cardinal", card: "lt-card-red",   hex: "#FF4B4B" },
  { max: 0.55, label: "Berkembang",  cell: "bg-bee text-eel",        text: "text-fox",            bar: "bg-bee",      card: "lt-card-amber", hex: "#FFC800" },
  { max: 0.75, label: "Cakap",       cell: "bg-mask text-[#224100]", text: "text-feather-shade",  bar: "bg-mask",     card: "lt-card-green", hex: "#89E219" },
  { max: 1.01, label: "Mahir",       cell: "bg-feather text-white",  text: "text-feather-shade",  bar: "bg-feather",  card: "lt-card-green", hex: "#58CC02" }
];

function masteryLevel(m) {
  return LEVELS.find(l => m < l.max) || LEVELS[LEVELS.length - 1];
}

function pct(m) {
  return `${Math.round(m * 100)}%`;
}

function connectWebSocket() {
  try {
    ws = new WebSocket(WS_URL);
    ws.onopen = () => {
      setConnectionStatus(true, "Tersambung");
      if (fallbackPollTimer) { clearInterval(fallbackPollTimer); fallbackPollTimer = null; }
      if (pingTimer) clearInterval(pingTimer);
      pingTimer = setInterval(() => {
        if (ws && ws.readyState === WebSocket.OPEN) ws.send("ping");
      }, 20000);
    };
    ws.onmessage = (event) => {
      if (event.data === "pong") return;
      try {
        const data = JSON.parse(event.data);
        if (!currentSessionId || !data.session_id || data.session_id === currentSessionId) {
          renderAmbientState(data);
        }
      } catch (e) { console.error("Error parsing WebSocket JSON:", e); }
    };
    ws.onclose = () => {
      if (pingTimer) { clearInterval(pingTimer); pingTimer = null; }
      if (typeof teacherAuthed !== "undefined" && !teacherAuthed) return;
      setConnectionStatus(false, "Mode Polling");
      startPollingFallback();
      setTimeout(connectWebSocket, 3000);
    };
    ws.onerror = (err) => {
      if (pingTimer) { clearInterval(pingTimer); pingTimer = null; }
      console.error("[LogiTrace Ambient] WebSocket error:", err);
      ws.close();
    };
  } catch (err) {
    console.error("Failed to initiate WebSocket:", err);
    startPollingFallback();
  }
}

function setConnectionStatus(connected, text) {
  const ind = document.getElementById("ws-indicator");
  const label = document.getElementById("ws-status-text");
  if (ind) ind.className = `lt-status-dot-live ${connected ? "bg-feather" : "bg-bee"}`;
  if (label) label.textContent = text;
}

function startPollingFallback() {
  if (!fallbackPollTimer) {
    refreshAmbientState();
    fallbackPollTimer = setInterval(refreshAmbientState, 5000);
  }
}

async function refreshAmbientState() {
  try {
    const url = currentSessionId
      ? `${API_BASE}/api/teacher/ambient?session_id=${encodeURIComponent(currentSessionId)}`
      : `${API_BASE}/api/teacher/ambient`;
    const resp = await fetch(url);
    if (!resp.ok) throw new Error("Gagal mengambil status ambient");
    renderAmbientState(await resp.json());
  } catch (err) {
    console.error("Error refreshing ambient state:", err);
  }
}

let lastState = null;
let showAllKc = false;

function renderAmbientState(state) {
  lastState = state;

  if (state.session_title) {
    const sesNum = state.session_number || 1;
    ["banner-session-title", "overview-session-title"].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.textContent = state.session_title;
    });
    const scopeCodeLabel = formatKcScopeLabel(state.allowed_kc_ids);
    ["banner-session-code", "overview-session-code"].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.textContent = `Sesi ${sesNum} · ${scopeCodeLabel}`;
    });
    ["banner-wm-num", "overview-wm-num"].forEach(id => {
      const el = document.getElementById(id);
      if (el) el.textContent = String(sesNum);
    });
  }
  updateBannerTag();

  const totalStudents = state.active_students_count || 0;
  const comp = state.completed_count || 0;
  const inProg = state.in_progress_count || 0;
  const notStart = state.not_started_count !== undefined && state.not_started_count !== null
    ? state.not_started_count
    : Math.max(0, totalStudents - comp - inProg);
  const total = comp + inProg + notStart || 1;

  document.getElementById("class-subtitle").textContent = `${state.class_rombel || "XI TKJ 1"} · ${totalStudents}`;
  renderSidebarNav();
  ["home-student-count", "stream-student-count"].forEach(id => {
    const el = document.getElementById(id);
    if (el) el.textContent = totalStudents;
  });

  document.getElementById("badge-completed").textContent = comp;
  const totalEl = document.getElementById("badge-total-students");
  if (totalEl) totalEl.textContent = totalStudents;
  document.getElementById("badge-in-progress").textContent = inProg;
  document.getElementById("badge-not-started").textContent = notStart;

  const siswaBadge = document.getElementById("tab-badge-siswa");
  if (siswaBadge) siswaBadge.textContent = totalStudents;

  const pComp = (comp / total) * 100;
  const pInProg = (inProg / total) * 100;
  document.getElementById("progbar-completed").style.width = `${pComp}%`;
  document.getElementById("progbar-in-progress").style.width = `${pInProg}%`;
  document.getElementById("progbar-not-started").style.width = `${Math.max(0, 100 - pComp - pInProg)}%`;

  // Sync Stasiun Formatif preview card inside /teacher/class/session/{id}
  const prevBarDone = document.getElementById("prev-bar-done");
  const prevBarProg = document.getElementById("prev-bar-prog");
  if (prevBarDone) prevBarDone.style.width = `${pComp}%`;
  if (prevBarProg) prevBarProg.style.width = `${pInProg}%`;
  const prevDoneChip = document.getElementById("prev-done-chip");
  if (prevDoneChip) prevDoneChip.textContent = `${comp}/${totalStudents}`;

  const stuck = state.top_stuck_students || [];
  const rapidList = state.rapid_guess_students || [];
  const cells = state.heatmap || [];
  const allowedSet = (Array.isArray(state.allowed_kc_ids) && state.allowed_kc_ids.length)
    ? new Set(state.allowed_kc_ids)
    : null;
  const tested = cells.filter(c => c.confidence !== "low" && (!allowedSet || allowedSet.has(c.kc_id)));
  const topikBadge = document.getElementById("tab-badge-topik");
  if (topikBadge) topikBadge.textContent = allowedSet ? allowedSet.size : KC_META.length;

  const stuckEl = document.getElementById("stat-stuck-count");
  stuckEl.textContent = stuck.length;
  stuckEl.className = `lt-kpi-num ${stuck.length > 0 ? "text-cardinal-shade" : "text-eel"}`;

  const prevStuckChip = document.getElementById("prev-stuck-chip");
  if (prevStuckChip) {
    prevStuckChip.textContent = `${stuck.length} bantu`;
    prevStuckChip.className = `lt-stat-chip ${stuck.length > 0 ? "is-danger" : ""}`;
  }

  const bantuBadge = document.getElementById("tab-badge-bantu");
  if (bantuBadge) {
    bantuBadge.textContent = stuck.length;
    bantuBadge.className = stuck.length > 0 ? "lt-tab-badge lt-tab-badge-red" : "lt-tab-badge";
  }

  const avgEl = document.getElementById("stat-avg-mastery");
  const avgSub = document.getElementById("stat-avg-mastery-sub");
  const prevMasteryChip = document.getElementById("prev-mastery-chip");
  if (tested.length === 0) {
    avgEl.textContent = "—";
    avgEl.className = "lt-kpi-num text-wolf";
    avgSub.textContent = "Kelas";
    if (prevMasteryChip) prevMasteryChip.textContent = "—";
  } else {
    const avg = tested.reduce((a, c) => a + c.mastery, 0) / tested.length;
    const lvl = masteryLevel(avg);
    avgEl.textContent = pct(avg);
    avgEl.className = `lt-kpi-num ${lvl.text}`;
    avgSub.textContent = lvl.label;
    if (prevMasteryChip) {
      prevMasteryChip.textContent = `${pct(avg)} ${lvl.label}`;
      prevMasteryChip.className = `lt-stat-chip ${avg >= 0.55 ? "is-ok" : ""}`;
    }
  }

  document.getElementById("status-headline").textContent =
    buildHeadline({ totalStudents, comp, inProg, notStart, stuckCount: stuck.length });

  const rapidMap = Object.fromEntries(rapidList.map(r => [r.student_code, r]));
  renderTopStuck(stuck, rapidMap);
  renderRapidGuess(rapidList, state.class_rte);
  renderAppLeave(state.app_leave_students || []);
  renderKcSummary(cells);
  renderHeatmap(cells);
  if (activeTeacherView === "praktik" && activePraktikTab === "materi" && typeof renderMateriTab === "function") {
    renderMateriTab();
  }
}

function buildHeadline({ totalStudents, comp, inProg, notStart, stuckCount }) {
  if (comp + inProg === 0) return `0/${totalStudents} mulai.`;
  const parts = [];
  if (inProg > 0) parts.push(`${inProg} mengerjakan`);
  if (comp > 0) parts.push(`${comp} selesai`);
  if (notStart > 0) parts.push(`${notStart} belum`);
  let line = parts.join(" · ");
  if (stuckCount > 0) line += ` · ${stuckCount} perlu dibantu`;
  return line;
}

const STUCK_VECS = ["route", "chip", "signal"];

function renderTopStuck(stuckStudents, rapidMap = {}) {
  const container = document.getElementById("top-stuck-container");
  container.innerHTML = "";

  if (stuckStudents.length === 0) {
    openStuckCode = null;
    container.innerHTML = `
      <div class="lt-empty-banner lt-card lt-card-green">
        <div class="lt-banner lt-banner-green flex items-center gap-3 py-4 px-5" style="border-bottom:0">
          ${ltVec("check", "vec-banner-right vec-sz-md text-white")}
          <span class="relative z-10 w-8 h-8 rounded-full bg-white/25 flex items-center justify-center shrink-0">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 13l4 4L19 7" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/></svg>
          </span>
          <p class="relative z-10 text-sm font-extrabold text-white">Semua aman · tidak ada siswa tersendat</p>
        </div>
      </div>`;
    return;
  }

  stuckStudents.forEach((s, idx) => {
    const kc = KC_BY_ID[s.stuck_kc_id];
    const topic = kc ? kc.name : s.stuck_kc_name;
    const isUrgent = s.current_mastery < 0.35 || s.consecutive_errors >= 2;
    const tone = isUrgent ? "red" : "amber";
    const lvl = masteryLevel(s.current_mastery);
    const rapid = rapidMap[s.student_code];
    const isOpen = openStuckCode === s.student_code;
    const errBadge = rapid
      ? `<span class="text-fox">Cepat ${rapid.recent_rapid}/${rapid.recent_window}</span>`
      : `<span class="text-cardinal-shade">${s.consecutive_errors}&times; salah</span>`;
    const vecKind = STUCK_VECS[idx % STUCK_VECS.length];

    const card = document.createElement("article");
    card.className = `lt-card lt-card-${tone} acc-item`;
    card.dataset.open = isOpen ? "true" : "false";
    card.dataset.studentCode = s.student_code;
    card.innerHTML = `
      <div class="lt-banner lt-banner-${tone}">
        <span class="wm-num" aria-hidden="true">${idx + 1}</span>
        ${ltVec(vecKind, `vec-banner vec-sz-lg ${tone === "amber" ? "text-[#6E5100]" : "text-white"}`)}
        <div class="relative z-10 flex items-center justify-between gap-2">
          <span class="lt-student-code-hdr truncate">${escapeHtml(s.student_code)}</span>
          <button type="button" class="acc-trigger hdr-acc-btn" aria-expanded="${isOpen ? "true" : "false"}">
            <span>Aksi</span>
            <span class="acc-chev">&#9662;</span>
          </button>
        </div>
        <div class="relative z-10 text-xs font-extrabold mt-2 truncate" style="opacity:0.92" title="${escapeHtml(topic)}">${escapeHtml(topic)}</div>
      </div>

      <div class="acc-panel">
        <div class="acc-inner">
          <div class="lt-dropdown-surface lt-dropdown-${tone} space-y-3">
            ${ltVec("bulb", `vec-body vec-sz-bulb ${tone === "amber" ? "text-fox" : "text-cardinal"}`)}
            <p class="relative z-10 text-xs font-extrabold text-eel leading-relaxed">${escapeHtml(s.recommended_action)}</p>
            <div class="lt-card-reset-row">
              <span class="text-xs font-bold text-wolf">Mulai ulang?</span>
              <button type="button" class="btn-quick-reset duo-btn duo-btn-red px-3 py-1.5 text-xs">&#8634; Reset</button>
            </div>
          </div>
        </div>
      </div>

      <div class="relative lt-p-card space-y-2 bg-polar">
        <div class="flex items-center justify-between text-xs font-extrabold lt-tabular">
          ${errBadge}
          <span class="text-eel">${pct(s.current_mastery)}</span>
        </div>
        <div class="lt-progress-track">
          <div class="lt-progress-fill spring-bar" style="width:${Math.max(4, s.current_mastery * 100)}%;background:${lvl.hex}"></div>
        </div>
      </div>
    `;
    card.querySelector(".btn-quick-reset").onclick = () => quickResetStudent(s.student_code);
    container.appendChild(card);
  });
}

function renderRapidGuess(students, classRte) {
  const box = document.getElementById("rapid-guess-container");
  const list = document.getElementById("rapid-guess-list");
  const rteEl = document.getElementById("rapid-guess-rte");
  const cntEl = document.getElementById("rapid-guess-count");
  if (!box || !list) return;

  rteEl.textContent = (classRte === null || classRte === undefined) ? "RTE" : `RTE ${pct(classRte)}`;
  if (cntEl) cntEl.textContent = `${students.length} siswa`;
  list.innerHTML = "";
  if (students.length === 0) { box.classList.add("hidden"); return; }
  box.classList.remove("hidden");
  students.forEach(s => {
    const chip = document.createElement("span");
    chip.className = "px-3 py-1 rounded-full bg-bee-soft text-eel text-xs font-extrabold lt-tabular";
    chip.title = `${s.rapid_total} dari ${s.answered_total} jawaban terlalu cepat`;
    chip.textContent = `${s.student_code} · ${s.recent_rapid}/${s.recent_window}`;
    list.appendChild(chip);
  });
}

function renderAppLeave(students) {
  const box = document.getElementById("app-leave-container");
  const list = document.getElementById("app-leave-list");
  const cntEl = document.getElementById("app-leave-count");
  if (!box || !list) return;
  if (cntEl) cntEl.textContent = String(students.length);
  list.innerHTML = "";
  if (students.length === 0) { box.classList.add("hidden"); return; }
  box.classList.remove("hidden");
  students.forEach(s => {
    const chip = document.createElement("span");
    chip.className = s.is_away_now
      ? "px-3 py-1 rounded-full bg-macaw text-white text-xs font-extrabold lt-tabular"
      : "px-3 py-1 rounded-full bg-macaw-soft text-eel text-xs font-extrabold lt-tabular";
    const parts = [];
    if (s.is_away_now) parts.push("away");
    if (s.leave_count > 0) parts.push(`${s.leave_count}× · ${s.away_seconds_total}d`);
    chip.textContent = `${s.student_code} · ${parts.join(" · ")}`;
    chip.title = `${s.leave_count} kali keluar, total ${s.away_seconds_total} detik`;
    list.appendChild(chip);
  });
}

const KC_VECS = ["nodes", "chip", "trend", "signal", "route"];

function renderKcSummary(cells) {
  const list = document.getElementById("kc-summary-list");
  const toggle = document.getElementById("kc-toggle-btn");

  const allowedSet = (typeof lastState !== "undefined" && lastState && Array.isArray(lastState.allowed_kc_ids) && lastState.allowed_kc_ids.length)
    ? new Set(lastState.allowed_kc_ids)
    : null;
  const scopedMeta = allowedSet ? KC_META.filter(k => allowedSet.has(k.id)) : KC_META;

  const agg = scopedMeta.map(k => ({ ...k, n: 0, sum: 0, weak: 0 }));
  const byId = Object.fromEntries(agg.map(a => [a.id, a]));
  cells.forEach(c => {
    if (c.confidence === "low") return;
    if (allowedSet && !allowedSet.has(c.kc_id)) return;
    const a = byId[c.kc_id];
    if (!a) return;
    a.n++;
    a.sum += c.mastery;
    if (c.mastery < 0.35) a.weak++;
  });

  const answered = agg.filter(a => a.n > 0).map(a => ({ ...a, avg: a.sum / a.n }));
  if (answered.length === 0) {
    list.innerHTML = `<div class="lt-card p-5 text-center text-sm font-bold text-wolf">Belum ada jawaban.</div>`;
    toggle.classList.add("hidden");
    return;
  }

  answered.sort((x, y) => x.avg - y.avg);
  const LIMIT = 5;
  const shown = showAllKc ? answered : answered.slice(0, LIMIT);

  list.innerHTML = shown.map((a, idx) => {
    const lvl = masteryLevel(a.avg);
    const isOpen = openKcId === a.id;
    const vecKind = KC_VECS[idx % KC_VECS.length];
    return `
      <div class="lt-card ${lvl.card} acc-item" data-open="${isOpen ? "true" : "false"}" data-kc-id="${escapeHtml(a.id)}">
        <button type="button" class="acc-trigger relative w-full px-5 py-4 flex items-center justify-between gap-4 cursor-pointer overflow-hidden" aria-expanded="${isOpen ? "true" : "false"}">
          <span class="wm-num-light lt-tabular" aria-hidden="true">${idx + 1}</span>
          ${ltVec(vecKind, `vec-bar vec-sz-md ${lvl.text}`)}
          <div class="relative z-10 min-w-0 flex-1 text-left space-y-2">
            <p class="text-sm font-extrabold text-eel truncate" title="${escapeHtml(a.name)}">${escapeHtml(a.name)}</p>
            <div class="lt-progress-track max-w-md">
              <div class="lt-progress-fill spring-bar" style="width:${Math.max(4, a.avg * 100)}%;background:${lvl.hex}"></div>
            </div>
          </div>
          <div class="relative z-10 flex items-center gap-2.5 lt-tabular shrink-0">
            <span class="font-num font-bold text-lg ${lvl.text}">${pct(a.avg)}</span>
            <span class="acc-chev text-wolf">&#9662;</span>
          </div>
        </button>
        <div class="acc-panel">
          <div class="acc-inner">
            <div class="lt-dropdown-surface lt-dropdown-neutral flex flex-wrap items-center gap-x-4 gap-y-1 text-xs font-extrabold">
              <span class="${lvl.text}">${lvl.label}</span>
              <span class="text-eel">${a.weak}/${a.n} belum paham</span>
              <span class="text-wolf font-num">${escapeHtml(a.code || a.id)}</span>
            </div>
          </div>
        </div>
      </div>`;
  }).join("");

  if (answered.length > LIMIT) {
    toggle.classList.remove("hidden");
    toggle.textContent = showAllKc ? "5 terlemah saja" : `Semua ${answered.length} topik`;
  } else {
    toggle.classList.add("hidden");
  }
}

function toggleAllKc() {
  showAllKc = !showAllKc;
  if (lastState) renderKcSummary(lastState.heatmap || []);
}

let heatmapSortMode = "need";
let heatmapShowNum = false;

function syncHeatmapControls() {
  document.querySelectorAll("[data-hm-sort]").forEach(btn => {
    btn.setAttribute("aria-pressed", btn.dataset.hmSort === heatmapSortMode ? "true" : "false");
  });
  ["heatmap-show-num", "ses-heatmap-show-num"].forEach(id => {
    const cb = document.getElementById(id);
    if (cb) cb.checked = heatmapShowNum;
  });
}

function setHeatmapSort(mode) {
  if (mode !== "need" && mode !== "code") return;
  heatmapSortMode = mode;
  syncHeatmapControls();
  rerenderHeatmap();
}

function setHeatmapShowNum(checked) {
  heatmapShowNum = Boolean(checked);
  syncHeatmapControls();
  rerenderHeatmap();
}

function rerenderHeatmap() {
  if (lastState) renderHeatmap(lastState.heatmap || []);
}

function renderHeatmap(heatmapCells) {
  syncHeatmapControls();
  renderHeatmapInto("", heatmapCells);
  renderHeatmapInto("ses-", heatmapCells);
}

function renderHeatmapInto(prefix, heatmapCells) {
  const thead = document.getElementById(`${prefix}heatmap-head`);
  const tbody = document.getElementById(`${prefix}heatmap-body`);
  if (!thead || !tbody) return;
  const showNum = heatmapShowNum;
  const sortMode = heatmapSortMode;

  const allowedIds = (typeof lastState !== "undefined" && lastState && Array.isArray(lastState.allowed_kc_ids) && lastState.allowed_kc_ids.length)
    ? new Set(lastState.allowed_kc_ids)
    : null;

  thead.innerHTML = `
    <tr class="border-b-2 border-swan text-[11px] font-bold text-wolf bg-snow">
      <th class="w-24 p-2.5 text-left sticky left-0 bg-snow z-10 border-r-2 border-swan text-eel font-extrabold">Siswa</th>
      ${KC_META.map(k => {
        const outOfScope = allowedIds && !allowedIds.has(k.id);
        return `
        <th class="px-1 py-2 font-sans ${outOfScope ? "opacity-45" : ""}" title="${escapeHtml(k.name)}${outOfScope ? " (belum diajarkan di sesi ini)" : ""}">
          <span class="block font-num text-[10px] text-hare">${k.code}</span>
          <span class="block text-eel truncate">${k.short}</span>
        </th>`;
      }).join("")}
      <th class="w-20 p-2.5 border-l-2 border-swan text-eel font-extrabold">Rerata</th>
      <th class="w-12 p-2.5 border-l-2 border-swan"><span class="sr-only">Aksi</span></th>
    </tr>`;

  const studentMap = {};
  heatmapCells.forEach(cell => { (studentMap[cell.student_code] ||= {})[cell.kc_id] = cell; });

  const scopedKeys = allowedIds ? KC_KEYS.filter(k => allowedIds.has(k)) : KC_KEYS;
  const rows = Object.keys(studentMap).map(code => {
    const tested = scopedKeys.map(k => studentMap[code][k]).filter(c => c && c.confidence !== "low");
    const avg = tested.length ? tested.reduce((a, c) => a + c.mastery, 0) / tested.length : null;
    return { code, avg };
  });

  if (sortMode === "need") {
    rows.sort((a, b) => {
      if (a.avg === null && b.avg === null) return a.code.localeCompare(b.code);
      if (a.avg === null) return 1;
      if (b.avg === null) return -1;
      return a.avg - b.avg;
    });
  } else {
    rows.sort((a, b) => a.code.localeCompare(b.code));
  }

  if (!prefix) {
    const hmSub = document.getElementById("heatmap-subtitle");
    if (hmSub) {
      const scopeHint = allowedIds ? ` (${allowedIds.size} topik aktif sesi ini)` : "";
      hmSub.textContent = `${rows.length} siswa × ${KC_META.length} topik${scopeHint}.`;
    }
  }

  tbody.innerHTML = "";
  rows.forEach(({ code, avg }) => {
    const safeCode = escapeHtml(code);
    const tr = document.createElement("tr");
    tr.className = "hover:bg-snow/70 transition";

    let html = `<td class="p-2.5 text-left font-bold text-eel text-xs font-num sticky left-0 bg-polar border-r-2 border-swan z-10">${safeCode}</td>`;

    KC_META.forEach(k => {
      const outOfScope = allowedIds && !allowedIds.has(k.id);
      const cell = studentMap[code][k.id];
      if (outOfScope) {
        html += `<td class="p-1 opacity-35"><div class="h-7 rounded-lg bg-snow border border-dashed border-swan" title="${safeCode} · ${escapeHtml(k.name)}: belum diajarkan di sesi ini"></div></td>`;
        return;
      }
      if (!cell || cell.confidence === "low") {
        html += `<td class="p-1"><div class="h-7 rounded-lg cell-untested" title="${safeCode} · ${escapeHtml(k.name)}: belum dijawab"></div></td>`;
        return;
      }
      const lvl = masteryLevel(cell.mastery);
      html += `
        <td class="p-1">
          <div class="h-7 rounded-lg flex items-center justify-center text-[11px] font-num font-extrabold ${lvl.cell}"
               title="${safeCode} · ${escapeHtml(k.name)}: ${lvl.label} (${pct(cell.mastery)})">${showNum ? pct(cell.mastery) : ""}</div>
        </td>`;
    });

    const avgHtml = avg === null
      ? `<span class="text-hare">—</span>`
      : `<span class="${masteryLevel(avg).text}">${pct(avg)}</span>`;
    html += `
      <td class="p-2.5 font-num font-bold lt-tabular text-xs border-l-2 border-swan">${avgHtml}</td>
      <td class="p-1 border-l-2 border-swan">
        <button type="button" class="btn-quick-reset p-1.5 text-hare hover:text-cardinal transition font-extrabold" title="Reset ${safeCode}" aria-label="Reset siswa ${safeCode}">&#8634;</button>
      </td>`;

    tr.innerHTML = html;
    tr.querySelector(".btn-quick-reset").onclick = () => quickResetStudent(code);
    tbody.appendChild(tr);
  });
}

// Startup lives in auth.js (bootTeacher).
