// Theme picker: stored value is the MODE (light/dark/auto).
// Auto follows the OS live via a matchMedia listener that only
// re-applies while the mode is Auto.
(function () {
  "use strict";
  var STORAGE_KEY = "dashboard-theme-mode";
  var media = window.matchMedia("(prefers-color-scheme: dark)");
  var button = document.getElementById("theme-button");
  var menu = document.getElementById("theme-menu");
  if (!button || !menu) { return; }
  var items = Array.prototype.slice.call(
    menu.querySelectorAll("[data-theme-choice]")
  );

  function normalizeMode(value) {
    return (value === "light" || value === "dark" || value === "auto")
      ? value : "auto";
  }
  function resolveTheme(mode) {
    if (mode === "dark") { return "dark"; }
    if (mode === "light") { return "light"; }
    return media.matches ? "dark" : "light";
  }
  function currentMode() {
    return normalizeMode(
      document.documentElement.getAttribute("data-theme-mode")
    );
  }
  function apply(mode) {
    mode = normalizeMode(mode);
    document.documentElement.setAttribute("data-theme-mode", mode);
    document.documentElement.setAttribute("data-theme", resolveTheme(mode));
    items.forEach(function (item) {
      item.setAttribute(
        "aria-checked",
        item.getAttribute("data-theme-choice") === mode ? "true" : "false"
      );
    });
  }
  function setMode(mode) {
    apply(mode);
    try { localStorage.setItem(STORAGE_KEY, normalizeMode(mode)); }
    catch (e) { /* storage unavailable */ }
  }

  function openMenu() {
    menu.hidden = false;
    button.setAttribute("aria-expanded", "true");
    var active = items.filter(function (item) {
      return item.getAttribute("aria-checked") === "true";
    })[0] || items[0];
    active.focus();
  }
  function closeMenu(refocus) {
    menu.hidden = true;
    button.setAttribute("aria-expanded", "false");
    if (refocus) { button.focus(); }
  }

  button.addEventListener("click", function () {
    if (menu.hidden) { openMenu(); } else { closeMenu(false); }
  });
  items.forEach(function (item) {
    item.addEventListener("click", function () {
      setMode(item.getAttribute("data-theme-choice"));
      closeMenu(true);
    });
  });
  menu.addEventListener("keydown", function (event) {
    var index = items.indexOf(document.activeElement);
    if (event.key === "Escape") {
      event.preventDefault(); closeMenu(true);
    } else if (event.key === "ArrowDown") {
      event.preventDefault();
      items[(index + 1) % items.length].focus();
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      items[(index - 1 + items.length) % items.length].focus();
    } else if (event.key === "Home") {
      event.preventDefault(); items[0].focus();
    } else if (event.key === "End") {
      event.preventDefault(); items[items.length - 1].focus();
    }
  });
  document.addEventListener("click", function (event) {
    if (!menu.hidden && !event.target.closest(".theme-picker")) {
      closeMenu(false);
    }
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape" && !menu.hidden) { closeMenu(true); }
  });
  media.addEventListener("change", function () {
    if (currentMode() === "auto") { apply("auto"); }
  });

  apply(currentMode());
})();
