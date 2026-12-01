/* Debbie O'Brien Casting — progressive enhancements (site works fully without JS) */
(function () {
  "use strict";

  // ----- Portfolio filters -----
  var filterBar = document.querySelector("[data-filters]");
  var grid = document.querySelector("[data-portfolio]");
  if (filterBar && grid) {
    filterBar.hidden = false;
    var items = Array.prototype.slice.call(grid.querySelectorAll("li[data-category]"));
    var status = document.querySelector("[data-filter-status]");
    filterBar.addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-filter]");
      if (!btn) return;
      var f = btn.getAttribute("data-filter");
      filterBar.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", b === btn ? "true" : "false");
      });
      var shown = 0;
      items.forEach(function (li) {
        var match = f === "all" || li.getAttribute("data-category") === f;
        li.hidden = !match;
        if (match) shown++;
      });
      if (status) status.textContent = "Showing " + shown + " productions";
    });
  }

  // ----- Lightbox -----
  var dialog = document.querySelector("[data-lightbox]");
  if (!dialog || typeof dialog.showModal !== "function") return;
  var img = dialog.querySelector("img");
  var title = dialog.querySelector("[data-lb-title]");
  var meta = dialog.querySelector("[data-lb-meta]");
  var links = [];
  var current = 0;

  function visibleLinks() {
    return Array.prototype.slice
      .call(document.querySelectorAll("a[data-lightbox-item]"))
      .filter(function (a) { return !a.closest("li[hidden]"); });
  }

  function show(i) {
    current = (i + links.length) % links.length;
    var a = links[current];
    var thumb = a.querySelector("img");
    img.src = a.getAttribute("href");
    img.alt = thumb ? thumb.alt : "";
    title.textContent = a.getAttribute("data-title") || "";
    meta.textContent = a.getAttribute("data-meta") || "";
  }

  document.addEventListener("click", function (e) {
    var a = e.target.closest("a[data-lightbox-item]");
    if (!a || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    links = visibleLinks();
    show(links.indexOf(a));
    dialog.showModal();
  });

  dialog.querySelector(".lb-close").addEventListener("click", function () { dialog.close(); });
  dialog.querySelector(".lb-prev").addEventListener("click", function () { show(current - 1); });
  dialog.querySelector(".lb-next").addEventListener("click", function () { show(current + 1); });
  dialog.addEventListener("keydown", function (e) {
    if (e.key === "ArrowLeft") show(current - 1);
    if (e.key === "ArrowRight") show(current + 1);
  });
  dialog.addEventListener("click", function (e) {
    if (e.target === dialog || e.target.classList.contains("lightbox-inner")) dialog.close();
  });
})();
