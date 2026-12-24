/* LogiTrace UI Overhaul Helpers (Gaya C — Bold Tactile Duo-Clean)
 * 1) Exclusive single-open accordion controller ([data-acc-group] / .acc-item / .acc-trigger)
 * 2) Exclusive <details data-acc-group="..."> safeguard
 * 3) Subtle offline inline SVG vector illustrations (ltVec)
 * 4) Slow-out panel animation re-trigger helper (ltReplayPanel)
 */

(function () {
  "use strict";

  const VEC_PATHS = {
    network:
      '<circle cx="28" cy="54" r="13" stroke="currentColor" stroke-width="5"/>' +
      '<circle cx="72" cy="24" r="15" stroke="currentColor" stroke-width="5"/>' +
      '<circle cx="106" cy="56" r="11" stroke="currentColor" stroke-width="5"/>' +
      '<path d="M40 46 L59 32 M85 32 L98 48" stroke="currentColor" stroke-width="4" stroke-dasharray="6 5"/>',
    nodes:
      '<circle cx="24" cy="38" r="10" stroke="currentColor" stroke-width="4.5"/>' +
      '<circle cx="84" cy="30" r="12" stroke="currentColor" stroke-width="4.5"/>' +
      '<path d="M34 37 L72 31" stroke="currentColor" stroke-width="4.5" stroke-dasharray="6 4"/>',
    route:
      '<circle cx="30" cy="46" r="16" stroke="currentColor" stroke-width="5"/>' +
      '<path d="M46 46 h36 M66 30 l16 16 -16 16" stroke="currentColor" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>',
    chip:
      '<rect x="16" y="18" width="44" height="44" rx="10" stroke="currentColor" stroke-width="5" transform="rotate(-10 38 40)"/>' +
      '<circle cx="80" cy="40" r="14" stroke="currentColor" stroke-width="5"/>',
    signal:
      '<path d="M16 60 a28 28 0 0 1 56 0" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>' +
      '<path d="M30 60 a14 14 0 0 1 28 0" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>' +
      '<circle cx="44" cy="60" r="5" fill="currentColor"/>',
    headset:
      '<path d="M24 52 C24 22 88 22 88 52" stroke="currentColor" stroke-width="6" stroke-linecap="round"/>' +
      '<rect x="18" y="46" width="14" height="22" rx="6" fill="currentColor"/>' +
      '<rect x="80" y="46" width="14" height="22" rx="6" fill="currentColor"/>',
    bulb:
      '<circle cx="32" cy="22" r="13" stroke="currentColor" stroke-width="4"/>' +
      '<path d="M24 42 h16 M27 50 h10 M32 7 v-4" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>',
    bolt:
      '<path d="M12 48 L30 16 L46 36 L64 12 L84 48" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
    exit:
      '<rect x="14" y="14" width="58" height="40" rx="8" stroke="currentColor" stroke-width="4.5"/>' +
      '<path d="M28 34 h30 M48 26 l10 8 -10 8" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>',
    clipboard:
      '<rect x="20" y="10" width="46" height="60" rx="8" stroke="currentColor" stroke-width="5"/>' +
      '<path d="M32 30 h22 M32 44 h16 M32 56 h12" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>',
    check:
      '<path d="M18 44 l16 16 36 -36" stroke="currentColor" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/>',
    gear:
      '<circle cx="64" cy="40" r="20" stroke="currentColor" stroke-width="6"/>' +
      '<path d="M64 12 v8 M64 60 v8 M36 40 h8 M84 40 h8 M44 20 l6 6 M78 54 l6 6 M84 20 l-6 6 M50 54 l-6 6" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>',
    chart:
      '<rect x="16" y="38" width="16" height="30" rx="4" fill="currentColor"/>' +
      '<rect x="42" y="24" width="16" height="44" rx="4" fill="currentColor"/>' +
      '<rect x="68" y="12" width="16" height="56" rx="4" fill="currentColor"/>',
    trend:
      '<path d="M16 52 L38 24 L56 38 L86 14" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>' +
      '<circle cx="86" cy="14" r="5" fill="currentColor"/>',
    shield:
      '<path d="M56 10 L86 22 v20 c0 18 -14 28 -30 32 C40 70 26 60 26 42 V22 L56 10 Z" stroke="currentColor" stroke-width="5" stroke-linejoin="round"/>' +
      '<path d="M44 42 l8 8 16 -16" stroke="currentColor" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>',
    clock:
      '<circle cx="52" cy="40" r="24" stroke="currentColor" stroke-width="5"/>' +
      '<path d="M52 26 v14 l10 6" stroke="currentColor" stroke-width="5" stroke-linecap="round"/>',
    book:
      '<rect x="18" y="14" width="54" height="48" rx="8" stroke="currentColor" stroke-width="5"/>' +
      '<path d="M45 14 v48 M28 30 h10 M54 30 h10" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>',
    card:
      '<rect x="14" y="18" width="76" height="46" rx="8" stroke="currentColor" stroke-width="5"/>' +
      '<circle cx="34" cy="41" r="8" stroke="currentColor" stroke-width="4"/>' +
      '<path d="M50 35 h26 M50 47 h18" stroke="currentColor" stroke-width="4" stroke-linecap="round"/>'
  };

  function ltVec(kind, className) {
    const viewBox = kind === "bulb" ? "0 0 64 60" : "0 0 116 76";
    const body = VEC_PATHS[kind] || VEC_PATHS.network;
    return `<svg class="vec-bg ${className || "vec-banner vec-sz-lg"}" viewBox="${viewBox}" fill="none" aria-hidden="true">${body}</svg>`;
  }

  function closeAccItem(item) {
    if (!item) return;
    item.dataset.open = "false";
    item.querySelectorAll(":scope > .acc-trigger, :scope > .lt-banner .acc-trigger, :scope > button.acc-trigger").forEach(btn => {
      btn.setAttribute("aria-expanded", "false");
    });
  }

  function setAccOpen(item, open) {
    if (!item) return;
    const group = item.closest("[data-acc-group]");
    if (open && group) {
      const groupName = group.dataset.accGroup;
      group.querySelectorAll(".acc-item").forEach(other => {
        if (other !== item && other.closest("[data-acc-group]")?.dataset.accGroup === groupName) {
          closeAccItem(other);
        }
      });
    }
    item.dataset.open = open ? "true" : "false";
    item.querySelectorAll(":scope > .acc-trigger, :scope > .lt-banner .acc-trigger, :scope > button.acc-trigger").forEach(btn => {
      btn.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  function closeGroup(groupName) {
    if (!groupName) return;
    document.querySelectorAll(`[data-acc-group="${groupName}"] .acc-item[data-open="true"]`).forEach(closeAccItem);
  }

  function ltReplayPanel(el, direction) {
    if (!el) return;
    el.classList.remove("lt-panel-enter", "lt-panel-from-right", "lt-panel-from-left");
    void el.offsetWidth;
    if (direction === "right") el.classList.add("lt-panel-from-right");
    else if (direction === "left") el.classList.add("lt-panel-from-left");
    else el.classList.add("lt-panel-enter");
  }

  function ltUpdateTabIndicator(tablist) {
    if (!tablist) return;
    const active = tablist.querySelector('.lt-tab[aria-selected="true"], .lt-tab[data-active="true"]');
    let indicator = tablist.querySelector(":scope > .lt-tab-indicator");
    if (!indicator) {
      indicator = document.createElement("span");
      indicator.className = "lt-tab-indicator";
      if (tablist.dataset.indicatorTone === "blue") indicator.classList.add("is-blue");
      indicator.setAttribute("aria-hidden", "true");
      tablist.appendChild(indicator);
      tablist.classList.add("has-indicator");
    }
    if (!active || tablist.offsetParent === null) {
      indicator.style.opacity = "0";
      return;
    }
    indicator.style.opacity = "1";
    indicator.style.width = `${active.offsetWidth}px`;
    indicator.style.transform = `translateX(${active.offsetLeft}px)`;
  }

  function ltRefreshAllTabIndicators() {
    document.querySelectorAll(".lt-tabs").forEach(ltUpdateTabIndicator);
  }

  window.addEventListener("resize", () => {
    window.requestAnimationFrame(ltRefreshAllTabIndicators);
  });
  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => {
      window.requestAnimationFrame(ltRefreshAllTabIndicators);
    });
  } else {
    window.requestAnimationFrame(ltRefreshAllTabIndicators);
  }

  // Delegated click handler for all .acc-trigger buttons across dynamic DOM renders
  document.addEventListener("click", (e) => {
    const trigger = e.target.closest(".acc-trigger");
    if (!trigger) return;
    const item = trigger.closest(".acc-item");
    if (!item) return;
    const wasOpen = item.dataset.open === "true";
    // Allow callers to intercept via data-acc-manual="true"
    if (trigger.dataset.accManual === "true") return;
    setAccOpen(item, !wasOpen);
  });

  // Delegated exclusive <details> behavior when placed inside [data-acc-group]
  document.addEventListener("toggle", (e) => {
    const det = e.target;
    if (!(det instanceof HTMLDetailsElement) || !det.open) return;
    const group = det.closest("[data-acc-group]");
    if (!group) return;
    const groupName = group.dataset.accGroup;
    group.querySelectorAll("details").forEach(other => {
      if (other !== det && other.open && other.closest("[data-acc-group]")?.dataset.accGroup === groupName) {
        other.open = false;
      }
    });
  }, true);

  window.ltVec = ltVec;
  window.ltSetAccOpen = setAccOpen;
  window.ltCloseAccGroup = closeGroup;
  window.ltReplayPanel = ltReplayPanel;
  window.ltUpdateTabIndicator = ltUpdateTabIndicator;
  window.ltRefreshAllTabIndicators = ltRefreshAllTabIndicators;
})();
