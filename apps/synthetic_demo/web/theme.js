(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root && root.document) api.attachTheme(root);
})(typeof window !== "undefined" ? window : null, function () {
  "use strict";

  function resolvedTheme(mode, systemDark) {
    return mode === "light" || mode === "dark" ? mode : (systemDark ? "dark" : "light");
  }

  const controllers = new WeakMap();

  function attachTheme(window) {
    if (!window || (typeof window !== "object" && typeof window !== "function")) return null;
    if (controllers.has(window)) return controllers.get(window);
    const document = window.document;
    if (!document || !document.documentElement) return null;
    const select = document.getElementById("theme-select");
    let media = null;
    try { media = typeof window.matchMedia === "function" ? window.matchMedia("(prefers-color-scheme: dark)") : null; } catch (_) { /* System preference is unavailable. */ }
    let mode = "system";
    let current = null;
    if (select) select.value = mode;
    function apply() {
      const next = resolvedTheme(mode, !!(media && media.matches));
      document.documentElement.dataset.theme = next;
      if (next !== current) {
        current = next;
        if (typeof window.CustomEvent === "function" && typeof window.dispatchEvent === "function") {
          window.dispatchEvent(new window.CustomEvent("trama-theme-change", { detail: { theme: next } }));
        }
      }
    }
    if (select && typeof select.addEventListener === "function") {
      select.addEventListener("change", function () {
        mode = ["system", "light", "dark"].includes(select.value) ? select.value : "system";
        apply();
      });
    }
    if (media) {
      const onSystemChange = function () { if (mode === "system") apply(); };
      if (typeof media.addEventListener === "function") media.addEventListener("change", onSystemChange);
      else if (typeof media.addListener === "function") media.addListener(onSystemChange);
    }
    apply();
    const controller = { getMode: function () { return mode; } };
    controllers.set(window, controller);
    return controller;
  }
  return { resolvedTheme, attachTheme };
});
