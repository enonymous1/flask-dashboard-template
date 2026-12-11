// Shell behavior: sidebar rail/drawer, user menu, modals,
// delete confirmations.
(function () {
  "use strict";

  var toggle = document.getElementById("sidebar-toggle");
  var sidebar = document.getElementById("sidebar");
  var mobileQuery = window.matchMedia("(max-width: 860px)");

  function syncToggle() {
    if (!toggle) { return; }
    if (mobileQuery.matches) {
      var open = sidebar && sidebar.classList.contains("open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    } else {
      var collapsed =
        document.documentElement.getAttribute("data-sidebar") ===
        "collapsed";
      toggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
    }
  }

  if (toggle && sidebar) {
    syncToggle();
    if (mobileQuery.addEventListener) {
      mobileQuery.addEventListener("change", syncToggle);
    }
    toggle.addEventListener("click", function () {
      if (mobileQuery.matches) {
        // Mobile: off-canvas drawer; rail state is untouched, so
        // returning to desktop restores the persisted rail choice.
        sidebar.classList.toggle("open");
      } else {
        // Desktop: collapse to / expand from the icon rail.
        var collapsed =
          document.documentElement.getAttribute("data-sidebar") ===
          "collapsed";
        document.documentElement.setAttribute(
          "data-sidebar", collapsed ? "expanded" : "collapsed");
        try {
          localStorage.setItem(
            "dashboard-sidebar-collapsed", collapsed ? "0" : "1");
        } catch (e) { /* storage unavailable: session-only rail */ }
      }
      syncToggle();
    });
    sidebar.addEventListener("click", function (event) {
      if (event.target.closest("a")) {
        sidebar.classList.remove("open");
        syncToggle();
      }
    });
  }

  // Header user menu: Settings link + CSRF sign-out form.
  var userButton = document.getElementById("user-menu-button");
  var userMenu = document.getElementById("user-menu-dropdown");
  function closeUserMenu(refocus) {
    if (!userMenu || userMenu.hidden) { return; }
    userMenu.hidden = true;
    userButton.setAttribute("aria-expanded", "false");
    if (refocus) { userButton.focus(); }
  }
  if (userButton && userMenu) {
    var items = Array.prototype.slice.call(
      userMenu.querySelectorAll('[role="menuitem"]'));
    userButton.addEventListener("click", function () {
      var opening = userMenu.hidden;
      userMenu.hidden = !opening;
      userButton.setAttribute("aria-expanded", opening ? "true" : "false");
      if (opening && items.length) { items[0].focus(); }
    });
    userButton.addEventListener("keydown", function (event) {
      if (event.key === "ArrowDown" && userMenu.hidden) {
        event.preventDefault();
        userButton.click();
      }
    });
    userMenu.addEventListener("keydown", function (event) {
      var index = items.indexOf(document.activeElement);
      if (event.key === "Escape") {
        event.preventDefault();
        closeUserMenu(true);
      } else if (event.key === "ArrowDown") {
        event.preventDefault();
        items[(index + 1) % items.length].focus();
      } else if (event.key === "ArrowUp") {
        event.preventDefault();
        items[(index - 1 + items.length) % items.length].focus();
      } else if (event.key === "Home") {
        event.preventDefault();
        items[0].focus();
      } else if (event.key === "End") {
        event.preventDefault();
        items[items.length - 1].focus();
      } else if (event.key === "Tab") {
        closeUserMenu(false);
      }
    });
    document.addEventListener("click", function (event) {
      if (!event.target.closest(".user-menu")) { closeUserMenu(false); }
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
      if (sidebar) {
        sidebar.classList.remove("open");
        syncToggle();
      }
      closeUserMenu(false);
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
