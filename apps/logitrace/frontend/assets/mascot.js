/* LogiTrace Interactive Vector Mascot Controller (offline-safe, zero-dependency)
 * Mounts /assets/maskot.svg inline with unique IDs per instance, cycles through
 * random ambient animations automatically, and exposes reactive helpers:
 *   LtMascot.react(target, "happy", ms?)    // senang saat benar
 *   LtMascot.react(target, "thinking", ms?) // thinking saat salah
 *   LtMascot.resume(target)                 // kembali ke rotasi acak otomatis
 */
(function () {
  "use strict";

  const SVG_URL = "/assets/maskot.svg?v=2";

  // Weighted random pools so variations feel lively yet natural
  const POOLS = {
    auto: ["idle", "inspect", "peek", "wave", "bounce", "idle", "inspect"],
    calm: ["idle", "peek", "inspect", "idle", "bounce", "wave"],
  };

  const INTERVALS = {
    auto: [3600, 6200],
    calm: [4600, 7800],
  };

  let svgTemplatePromise = null;
  let instanceCounter = 0;
  const instances = new WeakMap();
  const activeList = new Set();

  const prefersReducedMotion = () =>
    typeof window !== "undefined" &&
    window.matchMedia &&
    window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function loadSvgTemplate() {
    if (!svgTemplatePromise) {
      svgTemplatePromise = fetch(SVG_URL)
        .then((res) => {
          if (!res.ok) throw new Error("Failed to load maskot.svg");
          return res.text();
        })
        .catch((err) => {
          svgTemplatePromise = null;
          throw err;
        });
    }
    return svgTemplatePromise;
  }

  function createScopedSvg(rawSvg) {
    const uid = ++instanceCounter;
    // Namespace every id="..." and url(#...) so multiple inline mascots never collide
    const scoped = rawSvg
      .replace(/\bid="(ltm-[^"]+)"/g, (_, id) => `id="${id}-${uid}"`)
      .replace(/url\(#(ltm-[^)]+)\)/g, (_, id) => `url(#${id}-${uid})`);

    const holder = document.createElement("div");
    holder.innerHTML = scoped.trim();
    const svg = holder.querySelector("svg");
    if (!svg) return null;
    svg.removeAttribute("width");
    svg.removeAttribute("height");
    svg.style.width = "100%";
    svg.style.height = "100%";
    svg.style.display = "block";
    svg.setAttribute("draggable", "false");
    return svg;
  }

  function pickRandomNext(pool, previous) {
    const candidates = pool.filter((s) => s !== previous);
    const list = candidates.length ? candidates : pool;
    return list[Math.floor(Math.random() * list.length)];
  }

  function randBetween(min, max) {
    return Math.round(min + Math.random() * (max - min));
  }

  function clearTimers(inst) {
    if (inst.autoTimer) {
      clearTimeout(inst.autoTimer);
      inst.autoTimer = null;
    }
    if (inst.reactTimer) {
      clearTimeout(inst.reactTimer);
      inst.reactTimer = null;
    }
  }

  function applyState(inst, state) {
    inst.currentState = state || "";
    if (!inst.svg) return;
    if (state) {
      inst.svg.setAttribute("data-anim", state);
    } else {
      inst.svg.removeAttribute("data-anim");
    }
  }

  function scheduleRandomCycle(inst, immediate) {
    if (prefersReducedMotion()) {
      applyState(inst, "");
      return;
    }
    if (inst.mode !== "auto" && inst.mode !== "calm") return;
    if (inst.isLocked) return;

    if (inst.autoTimer) {
      clearTimeout(inst.autoTimer);
      inst.autoTimer = null;
    }

    const pool = POOLS[inst.mode] || POOLS.auto;
    const [minMs, maxMs] = INTERVALS[inst.mode] || INTERVALS.auto;

    if (immediate) {
      const next = pickRandomNext(pool, inst.currentState);
      applyState(inst, next);
    }

    inst.autoTimer = setTimeout(() => {
      inst.autoTimer = null;
      if (inst.isLocked || document.hidden || !inst.el.isConnected) {
        if (inst.el.isConnected && !inst.isLocked) {
          scheduleRandomCycle(inst, false);
        }
        return;
      }
      // Skip ticking when inside a hidden screen/modal, retry lightly later
      if (inst.el.offsetParent === null) {
        scheduleRandomCycle(inst, false);
        return;
      }
      const next = pickRandomNext(pool, inst.currentState);
      applyState(inst, next);
      scheduleRandomCycle(inst, false);
    }, randBetween(minMs, maxMs));
  }

  function attachGaze(inst) {
    if (prefersReducedMotion()) return;
    const scopeSelector = inst.el.dataset.ltGazeScope;
    const scopeEl = scopeSelector ? inst.el.closest(scopeSelector) || document : document;
    const onMove = (e) => {
      if (!inst.svg || !inst.el.isConnected || inst.el.offsetParent === null) return;
      if (e.pointerType === "touch") return;
      const rect = inst.svg.getBoundingClientRect();
      if (!rect.width || !rect.height) return;
      const cx = rect.left + rect.width * 0.4;
      const cy = rect.top + rect.height * 0.56;
      const dx = Math.max(-1, Math.min(1, (e.clientX - cx) / 220));
      const dy = Math.max(-1, Math.min(1, (e.clientY - cy) / 180));
      inst.svg.style.setProperty("--ltm-gaze-x", `${(dx * 3.8).toFixed(2)}px`);
      inst.svg.style.setProperty("--ltm-gaze-y", `${(dy * 2.6).toFixed(2)}px`);
    };
    const onLeave = () => {
      if (!inst.svg) return;
      inst.svg.style.setProperty("--ltm-gaze-x", "0px");
      inst.svg.style.setProperty("--ltm-gaze-y", "0px");
    };
    scopeEl.addEventListener("pointermove", onMove, { passive: true });
    if (scopeEl !== document) {
      scopeEl.addEventListener("pointerleave", onLeave, { passive: true });
    }
  }

  function attachClickDelight(inst) {
    inst.el.style.cursor = "pointer";
    inst.el.addEventListener("click", () => {
      const choice = Math.random() < 0.65 ? "happy" : "wave";
      reactInstance(inst, choice, 1800);
    });
  }

  function reactInstance(inst, state, durationMs) {
    if (!inst) return;
    clearTimers(inst);
    inst.isLocked = true;
    applyState(inst, state);

    if (typeof durationMs === "number" && durationMs > 0) {
      inst.reactTimer = setTimeout(() => {
        inst.reactTimer = null;
        inst.isLocked = false;
        if (inst.mode === "auto" || inst.mode === "calm") {
          scheduleRandomCycle(inst, true);
        } else {
          applyState(inst, inst.mode === "static" ? "" : inst.mode);
        }
      }, durationMs);
    }
  }

  function resumeInstance(inst) {
    if (!inst) return;
    clearTimers(inst);
    inst.isLocked = false;
    if (inst.mode === "auto" || inst.mode === "calm") {
      scheduleRandomCycle(inst, true);
    } else {
      applyState(inst, inst.mode === "static" ? "" : inst.mode);
    }
  }

  function mountOne(el) {
    if (!el) return null;
    if (instances.has(el)) return instances.get(el);

    const mode = (el.dataset.ltMascot || "auto").trim();
    const inst = {
      el,
      mode,
      svg: null,
      currentState: "",
      isLocked: false,
      autoTimer: null,
      reactTimer: null,
    };
    instances.set(el, inst);
    activeList.add(inst);

    if (el.dataset.ltClick === "true") {
      attachClickDelight(inst);
    }

    loadSvgTemplate()
      .then((rawSvg) => {
        if (!el.isConnected) return;
        const svg = createScopedSvg(rawSvg);
        if (!svg) return;
        inst.svg = svg;
        el.innerHTML = "";
        el.appendChild(svg);

        if (el.dataset.ltGaze === "true") {
          attachGaze(inst);
        }

        // If a reaction was queued before SVG loaded, honor it immediately
        if (inst.isLocked) {
          applyState(inst, inst.currentState);
        } else if (mode === "auto" || mode === "calm") {
          // Pick an organic random starting state so pages feel immediately alive
          const startState = el.dataset.ltStart || pickRandomNext(POOLS[mode] || POOLS.auto, "");
          applyState(inst, prefersReducedMotion() ? "" : startState);
          scheduleRandomCycle(inst, false);
        } else if (mode !== "static") {
          applyState(inst, prefersReducedMotion() ? "" : mode);
        }
      })
      .catch(() => {
        // Keep static <img> fallback cleanly intact if fetch fails
      });

    return inst;
  }

  function resolveTargets(target) {
    if (!target) return [];
    if (typeof target === "string") {
      return Array.from(document.querySelectorAll(target));
    }
    if (target instanceof Element) {
      return [target];
    }
    if (typeof target.length === "number") {
      return Array.from(target);
    }
    return [];
  }

  function mountAll(root) {
    const scope = root || document;
    scope.querySelectorAll("[data-lt-mascot]").forEach(mountOne);
  }

  document.addEventListener("visibilitychange", () => {
    if (document.hidden) return;
    activeList.forEach((inst) => {
      if (!inst.el.isConnected) {
        clearTimers(inst);
        activeList.delete(inst);
        return;
      }
      if (!inst.isLocked && (inst.mode === "auto" || inst.mode === "calm") && !inst.autoTimer) {
        scheduleRandomCycle(inst, false);
      }
    });
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", () => mountAll(document));
  } else {
    mountAll(document);
  }

  window.LtMascot = {
    mount: mountOne,
    mountAll,
    react(target, state, durationMs) {
      resolveTargets(target).forEach((el) => {
        const inst = mountOne(el);
        reactInstance(inst, state, durationMs);
      });
    },
    resume(target) {
      resolveTargets(target).forEach((el) => {
        const inst = mountOne(el);
        resumeInstance(inst);
      });
    },
  };
})();
