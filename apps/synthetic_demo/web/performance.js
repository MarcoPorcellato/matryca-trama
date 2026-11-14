(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.TramaPerformance = api;
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";
  function createPerformance(options = {}) {
    const { clock, raf, cancelRaf, setTimeout: later, clearTimeout: clear, document: doc, window: win, onStartup = function () {} } = options;
    let network = null, uiReady = false, startupDone = false, startupFrame = null, active = null, generation = 0;
    const validClock = () => { const value = clock(); if (!Number.isFinite(value) || value < 0) throw new Error("invalid-clock"); return value; };
    const startup = (status, reason, elapsedMs) => {
      if (startupDone) return;
      startupDone = true;
      if (startupFrame !== null && typeof cancelRaf === "function") cancelRaf(startupFrame);
      if (doc && doc.removeEventListener) doc.removeEventListener("visibilitychange", startupVisibility);
      onStartup(status === "available" ? { status, elapsedMs } : { status, reason });
    };
    const startupVisibility = () => { if (doc.hidden) startup("unavailable", "hidden"); };
    const afterDrawing = () => {
      if (active) active.drawings++;
      if (!startupDone && uiReady && startupFrame === null) {
        if (doc.hidden) return startup("unavailable", "hidden");
        startupFrame = raf(() => {
          startupFrame = null;
          if (doc.hidden) return startup("unavailable", "hidden");
          try { startup("available", null, validClock()); } catch (_) { startup("unavailable", "invalid-clock"); }
        });
      }
    };
    function bindRenderer(value) {
      if (network) return;
      if (!value || typeof value.on !== "function" || typeof value.off !== "function" || typeof value.redraw !== "function" || typeof raf !== "function" || typeof clock !== "function" || !doc) { startup("unavailable", "missing-capability"); return; }
      network = value;
      if (doc.hidden) startup("unavailable", "hidden");
      else if (doc.addEventListener) doc.addEventListener("visibilitychange", startupVisibility);
      try { network.on("afterDrawing", afterDrawing); } catch (_) { network = null; startup("unavailable", "renderer-error"); }
    }
    function markUIReady() {
      uiReady = true;
      if (!network) return startup("unavailable", "missing-renderer");
      if (doc.hidden) return startup("unavailable", "hidden");
      try { network.redraw(); } catch (_) { startup("unavailable", "renderer-error"); }
    }
    function startMeasurement() {
      if (active) return Promise.resolve({ status: "unavailable", reason: "already-running" });
      if (!network || !doc || !win || [clock, raf, cancelRaf, later, clear, network.getScale, network.getViewPosition, network.moveTo, network.redraw].some(x => typeof x !== "function") || !doc.addEventListener || !doc.removeEventListener || !win.addEventListener || !win.removeEventListener) return Promise.resolve({ status: "unavailable", reason: "missing-capability" });
      if (doc.hidden) return Promise.resolve({ status: "unavailable", reason: "hidden" });
      try { if (typeof win.matchMedia !== "function") return Promise.resolve({ status: "unavailable", reason: "missing-capability" }); if (win.matchMedia("(prefers-reduced-motion: reduce)").matches) return Promise.resolve({ status: "unavailable", reason: "reduced-motion" }); } catch (_) { return Promise.resolve({ status: "unavailable", reason: "missing-capability" }); }
      let position, scale, started;
      try { position = network.getViewPosition(); scale = network.getScale(); started = validClock(); if (!position || !Number.isFinite(position.x) || !Number.isFinite(position.y) || !Number.isFinite(scale) || scale <= 0) throw new Error(); } catch (_) { return Promise.resolve({ status: "unavailable", reason: "invalid-camera-or-clock" }); }
      const camera = { x: position.x, y: position.y, scale }, dpr = win.devicePixelRatio, token = ++generation;
      return new Promise(resolve => {
        const run = { drawings: 0, frame: null, timer: null, intervals: [], last: null, done: false }; active = run;
        const listeners = [];
        function listen(target, event, fn) { target.addEventListener(event, fn, true); listeners.push([target,event,fn]); }
        function finish(status, reason) {
          if (run.done) return; run.done = true; ++generation; active = null;
          let duration = null, cleanupOk = true;
          if (status === "completed") { try { duration = validClock() - started; } catch (_) { status = "unavailable"; reason = "invalid-clock"; } }
          try { if (run.frame !== null) cancelRaf(run.frame); } catch (_) { cleanupOk = false; }
          try { if (run.timer !== null) clear(run.timer); } catch (_) { cleanupOk = false; }
          for (const [target,event,fn] of listeners) { try { target.removeEventListener(event, fn, true); } catch (_) { cleanupOk = false; } }
          let restored = true;
          try { network.moveTo({ position: { x: camera.x, y: camera.y }, scale: camera.scale, animation: false }); } catch (_) { restored = false; }
          if (!restored) return resolve({ status: "unavailable", reason: "restore-failed" });
          if (!cleanupOk) return resolve({ status: "unavailable", reason: "cleanup-error" });
          if (status !== "completed") return resolve({ status, reason });
          if (!(duration > 0) || run.intervals.length < 2 || run.drawings < 1 || run.intervals.some(x => !Number.isFinite(x) || x <= 0)) return resolve({ status:"unavailable", reason:"no-samples" });
          const sorted = [...run.intervals].sort((a,b) => a-b), percentile = p => sorted[Math.ceil(p * sorted.length)-1];
          resolve({ status, durationMs: duration, rafCount: run.intervals.length + 1, rafCadenceHz: run.intervals.length * 1000 / run.intervals.reduce((a,b) => a+b,0), rafIntervalP50Ms: percentile(.5), rafIntervalP95Ms: percentile(.95), rafIntervalMaxMs: sorted[sorted.length-1], drawingCount: run.drawings, drawingCadenceHz: run.drawings * 1000 / duration });
        }
        run.finish = finish;
        try {
          listen(doc, "visibilitychange", () => { if (doc.hidden) finish("interrupted", "hidden"); });
          listen(win, "pagehide", () => finish("interrupted", "pagehide"));
          listen(win, "resize", () => finish("interrupted", "resize"));
          for (const event of ["pointerdown", "keydown", "wheel", "input"]) listen(doc, event, e => { if (e.isTrusted) finish("interrupted", "interaction"); });
          run.timer = later(() => finish("interrupted", "timeout"), 5000);
          function frame() {
            if (run.done || token !== generation) return;
            try {
              if (doc.hidden) return finish("interrupted", "hidden");
              if (win.devicePixelRatio !== dpr) return finish("interrupted", "dpr-change");
              const now = validClock(); if (now < started || (run.last !== null && now <= run.last)) return finish("unavailable", "invalid-clock");
              if (run.last !== null) run.intervals.push(now-run.last); run.last = now;
              const elapsed = now-started;
              if (elapsed >= 5000) return finish("interrupted", "timeout");
              if (elapsed >= 3000) return finish("completed");
              const phase = elapsed / 3000 * Math.PI * 2;
              network.moveTo({ position: { x: camera.x + Math.sin(phase)*20/scale, y: camera.y + Math.sin(phase)*10/scale }, scale: scale * (1 + .05 * Math.sin(phase)), animation: false });
              run.frame = raf(frame);
            } catch (_) { finish("unavailable", "renderer-or-clock-error"); }
          }
          run.frame = raf(frame);
        } catch (_) { finish("unavailable", "setup-error"); }
      });
    }
    function cancel() { if (active) active.finish("interrupted", "cancelled"); }
    return { bindRenderer, markUIReady, startMeasurement, cancel };
  }
  return { createPerformance };
});
