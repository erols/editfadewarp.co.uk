/* EditFadeWarp — behaviour
   1. Nav state
   2. Card expansion
   3. Scroll reveals
   4. Parallax
   All motion is behind prefers-reduced-motion and width guards.
*/

/* ---------- 1. Nav state ---------- */
(function nav() {
  var bar = document.getElementById("nav");
  var toggle = document.getElementById("nav-toggle");
  var menu = document.getElementById("nav-menu");
  if (!bar || !toggle || !menu) return;

  var ticking = false;
  function onScroll() {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(function () {
      bar.classList.toggle("is-stuck", window.scrollY > 12);
      ticking = false;
    });
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  toggle.addEventListener("click", function () {
    var open = menu.classList.toggle("is-open");
    toggle.setAttribute("aria-expanded", open ? "true" : "false");
  });

  menu.addEventListener("click", function (event) {
    if (event.target.closest("a")) {
      menu.classList.remove("is-open");
      toggle.setAttribute("aria-expanded", "false");
    }
  });
})();

/* ---------- 2. Card expansion ---------- */
(function expanders() {
  document.addEventListener("click", function (event) {
    var toggle = event.target.closest(".svc-toggle");
    if (!toggle) return;
    var body = document.getElementById(toggle.getAttribute("aria-controls"));
    if (!body) return;
    var open = toggle.getAttribute("aria-expanded") === "true";
    toggle.setAttribute("aria-expanded", open ? "false" : "true");
    body.hidden = open;
  });
})();
