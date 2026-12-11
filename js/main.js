(function () {
  "use strict";

  var head = document.querySelector(".head");
  var nav = document.getElementById("nav");
  var burger = document.getElementById("burger");
  var map = document.getElementById("schoolMap");
  var label = document.getElementById("zoneLabel");
  var hots = Array.prototype.slice.call(document.querySelectorAll(".hot"));
  var tiles = Array.prototype.slice.call(document.querySelectorAll(".tile[data-slug]"));

  /* ---------- sticky header ---------- */
  function onScroll() {
    if (head) head.classList.toggle("is-stuck", window.scrollY > 8);
  }
  window.addEventListener("scroll", onScroll, { passive: true });
  onScroll();

  /* ---------- mobile nav ---------- */
  if (burger && nav) {
    burger.addEventListener("click", function () {
      var open = nav.classList.toggle("open");
      burger.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* ---------- map <-> service tile sync ---------- */
  var DEFAULT_LABEL = "Thirteen services, one joined-up view of your site";

  function pairs() {
    var bySlug = {};
    hots.forEach(function (h) {
      var slug = h.getAttribute("data-slug");
      (bySlug[slug] = bySlug[slug] || {}).hot = h;
    });
    tiles.forEach(function (t) {
      var slug = t.getAttribute("data-slug");
      (bySlug[slug] = bySlug[slug] || {}).tile = t;
    });
    return bySlug;
  }

  var INDEX = pairs();

  function describe(slug) {
    var entry = INDEX[slug] || {};
    var name = entry.hot ? entry.hot.getAttribute("aria-label") : "";
    var one = entry.tile ? entry.tile.querySelector("p").textContent.trim() : "";
    return (name ? "<strong>" + name + "</strong> — " : "") + one;
  }

  function focus(slug) {
    Object.keys(INDEX).forEach(function (k) {
      var e = INDEX[k];
      if (e.hot) e.hot.classList.toggle("lit", k === slug);
      if (e.tile) e.tile.classList.toggle("lit", k === slug);
    });
    if (map) map.classList.toggle("has-focus", !!slug);
    if (label) label.innerHTML = slug ? describe(slug) : DEFAULT_LABEL;
  }

  function bind(el) {
    var slug = el.getAttribute("data-slug");
    ["mouseenter", "focus"].forEach(function (ev) {
      el.addEventListener(ev, function () { focus(slug); });
    });
    ["mouseleave", "blur"].forEach(function (ev) {
      el.addEventListener(ev, function () { focus(null); });
    });
  }

  hots.forEach(bind);
  tiles.forEach(bind);

  document.addEventListener("keydown", function (e) {
    if (e.key === "Escape") focus(null);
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
    }, { threshold: 0.1, rootMargin: "0px 0px -40px 0px" });
    Array.prototype.forEach.call(revealables, function (el) { io.observe(el); });
  } else {
    Array.prototype.forEach.call(revealables, function (el) { el.classList.add("in"); });
  }

  /* ---------- contact form (Formspree) ---------- */
  var form = document.getElementById("form");
  var status = document.getElementById("formStatus");

  if (form && status) {
    var action = form.getAttribute("action") || "";
    var configured = action.indexOf("REPLACE_WITH_FORMSPREE_ID") === -1 && action.indexOf("formspree.io") !== -1;

    var at = document.getElementById("submittedAt");
    if (at) at.value = new Date().toISOString();

    var need = document.getElementById("need");
    var subject = document.getElementById("subject");
    var labelFor = function (value) {
      var opt = need.querySelector('option[value="' + value + '"]');
      return opt ? opt.textContent : value;
    };
    var labelField = document.getElementById("serviceLabel");
    var syncSubject = function () {
      var text = labelFor(need.value);
      if (subject) subject.value = "School enquiry — " + text;
      if (labelField) labelField.value = text;
    };

    var wanted = new URLSearchParams(window.location.search).get("service");
    if (wanted && need) {
      var has = Array.prototype.some.call(need.options, function (o) { return o.value === wanted; });
      if (has) need.value = wanted;
    }
    syncSubject();
    if (need) need.addEventListener("change", syncSubject);

    var setError = function (msg) {
      status.classList.add("is-error");
      status.textContent = msg;
    };

    form.addEventListener("submit", function (e) {
      e.preventDefault();
      status.classList.remove("is-error");

      var pick = function (n) { var f = form.elements[n]; return f ? f.value.trim() : ""; };
      if (pick("_gotcha")) return;

      if (!configured) {
        setError("This form is not connected yet — add your Formspree ID in tools/build-pages.py and rebuild.");
        return;
      }
      if (!pick("school") || !pick("name") || !pick("email") || !pick("message")) {
        setError("Please complete school, your name, email and a short message.");
        return;
      }
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(pick("email"))) {
        setError("That email address doesn't look right.");
        return;
      }

      var first = pick("name").split(" ")[0];
      var btn = document.getElementById("formSubmit");
      if (btn) { btn.disabled = true; btn.textContent = "Sending…"; }
      if (at) at.value = new Date().toISOString();

      fetch(action, {
        method: "POST",
        headers: { Accept: "application/json" },
        body: new FormData(form)
      }).then(function (res) {
        if (res.ok) {
          form.classList.add("is-sent");
          form.reset();
          syncSubject();
          status.textContent = "Thanks " + first + " — your enquiry has been sent. An engineer will reply within one working day.";
        }
        return res.json().then(function (data) {
          if (!res.ok) {
            var fields = data && data.errors ? data.errors.map(function (x) { return x.message; }).join(" ") : "";
            setError("We couldn't send that. " + (fields || "Please email info@dcad.co.uk or call 03300 553 993."));
          }
        });
      }).catch(function () {
        setError("Network problem — the enquiry was not sent. Please email info@dcad.co.uk or call 03300 553 993.");
      }).finally(function () {
        if (btn) { btn.disabled = false; btn.textContent = "Send enquiry"; }
      });
    });
  }

  /* ---------- remote support device chooser ---------- */
  var rs = document.getElementById("rs");
  if (rs) {
    var rsOpen = false;
    var rsLast = null;

    function rsShow() {
      rsLast = document.activeElement;
      rs.hidden = false;
      rsOpen = true;
      document.body.classList.add("no-scroll");
      var first = rs.querySelector(".rs__card a, .rs__card button");
      if (first) first.focus();
    }
    function rsHide() {
      rs.hidden = true;
      rsOpen = false;
      document.body.classList.remove("no-scroll");
      if (rsLast && rsLast.focus) rsLast.focus();
    }

    Array.prototype.forEach.call(document.querySelectorAll("[data-rs-open]"), function (t) {
      t.addEventListener("click", function (e) {
        e.preventDefault();
        rsShow();
      });
    });
    Array.prototype.forEach.call(rs.querySelectorAll("[data-rs-close]"), function (t) {
      t.addEventListener("click", rsHide);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && rsOpen) rsHide();
    });
  }

  /* ---------- WhatsApp chat widget ---------- */
  var wa = document.getElementById("wa");
  if (wa) {
    var bubble = document.getElementById("waBubble");
    var card = document.getElementById("waCard");
    var closeBtn = document.getElementById("waClose");
    var start = document.getElementById("waStart");
    var BASE = "https://wa.me/447947192628";
    var open = false;

    function setLink(text) {
      if (!start) return;
      start.href = text ? BASE + "?text=" + encodeURIComponent(text) : BASE;
    }

    function show() {
      open = true;
      card.hidden = false;
      bubble.setAttribute("aria-expanded", "true");
      wa.classList.add("is-open");
    }
    function hide() {
      open = false;
      card.hidden = true;
      bubble.setAttribute("aria-expanded", "false");
      wa.classList.remove("is-open");
    }
    function toggle() { open ? hide() : show(); }

    if (bubble) bubble.addEventListener("click", function () {
      show();
      try { sessionStorage.setItem("dcadWaSeen", "1"); } catch (e) {}
    });
    if (closeBtn) closeBtn.addEventListener("click", hide);

    Array.prototype.forEach.call(wa.querySelectorAll(".wa__quick button"), function (b) {
      b.addEventListener("click", function () {
        setLink(b.getAttribute("data-wa"));
        Array.prototype.forEach.call(wa.querySelectorAll(".wa__quick button"), function (o) { o.classList.remove("is-on"); });
        b.classList.add("is-on");
      });
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && open) hide();
    });

    /* auto pop the panel after 30 seconds, once per browser session */
    var seen = false;
    try { seen = !!sessionStorage.getItem("dcadWaSeen"); } catch (e) {}
    if (!seen && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      setTimeout(function () {
        if (!open && !seen) {
          show();
          try { sessionStorage.setItem("dcadWaSeen", "1"); } catch (e) {}
        }
      }, 30000);
    }
  }

  /* ---------- footer year ---------- */
  var year = document.getElementById("year");
  if (year) year.textContent = new Date().getFullYear();
})();
