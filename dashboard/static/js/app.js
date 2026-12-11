// Shell behavior: mobile sidebar, modals, delete confirmations.
(function () {
  "use strict";

  var toggle = document.getElementById("sidebar-toggle");
  var sidebar = document.getElementById("sidebar");
  if (toggle && sidebar) {
    toggle.addEventListener("click", function () {
      var open = sidebar.classList.toggle("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
    sidebar.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        sidebar.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  document.querySelectorAll("[data-modal-open]").forEach(function (opener) {
    opener.addEventListener("click", function () {
      var modal = document.getElementById(
        opener.getAttribute("data-modal-open")
      );
      if (!modal) { return; }
      modal.hidden = false;
      var first = modal.querySelector("input, select, button");
      if (first) { first.focus(); }
    });
  });
  document.querySelectorAll(".modal-backdrop").forEach(function (backdrop) {
    backdrop.addEventListener("click", function (event) {
      if (event.target === backdrop ||
          event.target.closest("[data-modal-close]")) {
        backdrop.hidden = true;
      }
    });
  });
  document.addEventListener("keydown", function (event) {
    if (event.key === "Escape") {
      document.querySelectorAll(".modal-backdrop").forEach(
        function (backdrop) { backdrop.hidden = true; }
      );
      if (sidebar) { sidebar.classList.remove("open"); }
    }
  });

  document.querySelectorAll("form[data-confirm]").forEach(function (form) {
    form.addEventListener("submit", function (event) {
      if (!window.confirm(form.getAttribute("data-confirm"))) {
        event.preventDefault();
      }
    });
  });
})();
