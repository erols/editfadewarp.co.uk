/* EditFadeWarp — behaviour
   1. Nav state
   2. Card expansion
   3. Carousel
   4. Scroll reveals
   5. Parallax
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

/* ---------- 2b. Copy contact details ---------- */
(function copyContact() {
  var status = document.getElementById("copy-status");
  document.addEventListener("click", function (event) {
    var link = event.target.closest("[data-copy]");
    if (!link || !navigator.clipboard) return;
    // Never hijack tel: — tapping a number should place the call.
    if ((link.getAttribute("href") || "").indexOf("tel:") === 0) return;
    event.preventDefault();
    navigator.clipboard.writeText(link.getAttribute("data-copy")).then(function () {
      if (!status) return;
      status.textContent = "";
      window.setTimeout(function () { status.textContent = "Copied to clipboard"; }, 30);
      window.setTimeout(function () { status.textContent = ""; }, 4000);
    }, function () {
      window.location.href = link.getAttribute("href");
    });
  });
})();

/* ---------- 2c. Showcase carousel ---------- */
(function carousel() {
  document.querySelectorAll(".carousel").forEach(function (root) {
    var track = root.querySelector(".showcase-track");
    var prev = root.querySelector("[data-carousel-prev]");
    var next = root.querySelector("[data-carousel-next]");
    if (!track || !prev || !next) return;

    function step() {
      var item = track.querySelector("li");
      if (!item) return track.clientWidth;
      var gap = parseFloat(getComputedStyle(track).columnGap) || 0;
      var unit = item.getBoundingClientRect().width + gap;
      // Scroll close to a full page, snapped to whole covers, always at least one.
      return Math.max(1, Math.floor(track.clientWidth / unit)) * unit;
    }

    function sync() {
      var max = track.scrollWidth - track.clientWidth;
      prev.disabled = track.scrollLeft <= 1;
      next.disabled = track.scrollLeft >= max - 1;
    }

    prev.addEventListener("click", function () {
      track.scrollBy({ left: -step(), behavior: "smooth" });
    });
    next.addEventListener("click", function () {
      track.scrollBy({ left: step(), behavior: "smooth" });
    });

    track.addEventListener("scroll", function () {
      window.requestAnimationFrame(sync);
    }, { passive: true });
    window.addEventListener("resize", sync, { passive: true });
    sync();
  });
})();

/* ---------- 4. Scroll reveals ---------- */
var REDUCED = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
var NARROW_QUERY = window.matchMedia("(max-width: 860px)");
var MOTION_OK = !REDUCED && "IntersectionObserver" in window;

(function reveals() {
  if (!MOTION_OK) return;
  document.documentElement.classList.add("js-motion");

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry, index) {
      if (!entry.isIntersecting) return;
      var el = entry.target;
      setTimeout(function () { el.classList.add("is-visible"); }, index * 70);
      observer.unobserve(el);
    });
  }, { rootMargin: "0px 0px -10% 0px", threshold: 0.1 });

  document.querySelectorAll(".reveal").forEach(function (el) {
    observer.observe(el);
  });
})();

/* ---------- 5. Parallax ---------- */
(function parallax() {
  if (!MOTION_OK) return;

  var vertical = Array.prototype.slice.call(document.querySelectorAll("[data-parallax]"));
  var horizontal = Array.prototype.slice.call(document.querySelectorAll("[data-parallax-x]"));
  if (!vertical.length && !horizontal.length) return;

  var ticking = false;

  function frame() {
    if (NARROW_QUERY.matches) {
      vertical.concat(horizontal).forEach(function (el) { el.style.transform = ""; });
      ticking = false;
      return;
    }
    var viewport = window.innerHeight;

    vertical.forEach(function (el) {
      var rect = el.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > viewport) return;
      var progress = (rect.top + rect.height / 2 - viewport / 2) / viewport;
      var strength = parseFloat(el.getAttribute("data-parallax")) || 0;
      el.style.transform = "translate3d(0," + (-progress * strength * 100).toFixed(2) + "px,0)";
    });

    horizontal.forEach(function (el) {
      var rect = el.getBoundingClientRect();
      if (rect.bottom < 0 || rect.top > viewport) return;
      var progress = (rect.top + rect.height / 2 - viewport / 2) / viewport;
      var strength = parseFloat(el.getAttribute("data-parallax-x")) || 0;
      el.style.transform = "translate3d(" + (-progress * strength * 300).toFixed(2) + "px,0,0)";
    });

    ticking = false;
  }

  window.addEventListener("scroll", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(frame);
  }, { passive: true });

  window.addEventListener("resize", function () {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(frame);
  }, { passive: true });

  frame();
})();
