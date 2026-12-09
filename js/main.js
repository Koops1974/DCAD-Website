(function () {
  "use strict";

  var head = document.getElementById("head");
  var nav = document.getElementById("nav");
  var burger = document.getElementById("burger");
  var svg = document.querySelector(".school");
  var label = document.getElementById("zoneLabel");
  var cards = Array.prototype.slice.call(document.querySelectorAll(".svc"));
  var pinned = null;

  var ZONE_NAMES = {
    "z-class": "Classrooms &amp; interactive displays",
    "z-ict": "ICT suite &amp; device fleet",
    "z-hall": "Main hall &amp; performance space",
    "z-wifi": "Roof &amp; campus-wide Wi-Fi",
    "z-server": "Server &amp; network room",
    "z-office": "Staff / IT office &amp; support base",
    "z-cctv": "CCTV &amp; safeguarding monitoring",
    "z-doors": "Main entrance &amp; door access",
    "z-visitor": "Reception &amp; visitor sign-in",
    "z-gate": "School gate &amp; site boundary",
    "z-park": "Car park &amp; perimeter",
    "z-pitch": "Playing fields &amp; outdoor coverage",
    "z-sign": "Site signage &amp; approach"
  };

  /* sticky header shadow */
  function onScroll() {
    if (head) head.classList.toggle("is-stuck", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* mobile nav */
  if (burger && nav) {
    burger.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.tagName === "A") {
        nav.classList.remove("open");
        burger.setAttribute("aria-expanded", "false");
      }
    });
  }

  /* ---------- interactive school diagram ---------- */
  function litZone(zoneId) {
    if (!svg) return;
    var groups = svg.querySelectorAll(".zone");
    if (!zoneId) {
      svg.classList.remove("has-focus");
      Array.prototype.forEach.call(groups, function (g) { g.classList.remove("lit"); });
      if (label) label.innerHTML = "All zones active — pick a service to isolate it";
      return;
    }
    svg.classList.add("has-focus");
    Array.prototype.forEach.call(groups, function (g) {
      g.classList.toggle("lit", g.id === zoneId);
    });
    if (label) label.innerHTML = ZONE_NAMES[zoneId] || "Service zone highlighted";
  }

  cards.forEach(function (card) {
    var zone = card.getAttribute("data-zone");

    card.addEventListener("mouseenter", function () { if (!pinned) litZone(zone); });
    card.addEventListener("mouseleave", function () { if (!pinned) litZone(null); });
    card.addEventListener("focus", function () { if (!pinned) litZone(zone); });
    card.addEventListener("blur", function () { if (!pinned) litZone(null); });

    card.addEventListener("click", function () {
      if (pinned === card) {
        pinned = null;
        card.classList.remove("is-active");
        litZone(null);
      } else {
        cards.forEach(function (c) { c.classList.remove("is-active"); });
        pinned = card;
        card.classList.add("is-active");
        litZone(zone);
      }
    });

    card.addEventListener("keydown", function (e) {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); card.click(); }
      if (e.key === "Escape" && pinned) { pinned.classList.remove("is-active"); pinned = null; litZone(null); }
    });
  });

  /* ---------- scroll reveal ---------- */
  var revealables = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry, i) {
        if (entry.isIntersecting) {
          var el = entry.target;
          setTimeout(function () { el.classList.add("in"); }, Math.min(i * 60, 240));
          io.unobserve(el);
        }
      });
    }, { threshold: 0.12, rootMargin: "0px 0px -40px 0px" });
    Array.prototype.forEach.call(revealables, function (el) { io.observe(el); });
  } else {
    Array.prototype.forEach.call(revealables, function (el) { el.classList.add("in"); });
  }

  /* ---------- contact form ---------- */
  var form = document.getElementById("form");
  var status = document.getElementById("formStatus");
  if (form && status) {
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var name = form.name.value.trim();
      var email = form.email.value.trim();
      var message = form.message.value.trim();
      if (!name || !email || !message) {
        status.textContent = "Please add your name, email and a short message.";
        status.classList.add("is-error");
        return;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email)) {
        status.textContent = "That email address doesn't look right.";
        status.classList.add("is-error");
        return;
      }
      status.classList.remove("is-error");
      status.textContent = "Thanks " + name.split(" ")[0] + " — your enquiry is logged. An engineer will reply within one working day.";
      form.reset();
    });
  }

  /* ---------- footer year ---------- */
  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();
})();
