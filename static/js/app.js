/* PlacementPrep behaviour. Every page works without this file; it adds enhancements. */
(function () {
  "use strict";

  var USER_KEY = (document.body && document.body.dataset.userKey) || "guest";
  var KEY = "pp.ratings." + USER_KEY;
  var CATS = ["aptitude", "coding", "technical", "hr"];
  var LABEL = { aptitude: "Aptitude", coding: "Coding", technical: "Technical", hr: "HR" };
  var LEVEL = { 1: "Beginner", 2: "Basic", 3: "Comfortable", 4: "Strong", 5: "Expert" };
  var TARGET = 4;
  var reduceMotion = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  function parseSavedRatings(el) {
    if (!el || !el.dataset.savedRatings) return null;
    try {
      var data = JSON.parse(el.dataset.savedRatings);
      var ok = CATS.every(function (c) { return Number.isInteger(data[c]) && data[c] >= 1 && data[c] <= 5; });
      return ok ? data : null;
    } catch (e) { return null; }
  }

  /* ---------- stored ratings (per account / device) ---------- */
  function loadRatings() {
    try {
      var raw = window.localStorage.getItem(KEY);
      if (!raw) return null;
      var data = JSON.parse(raw);
      var ok = CATS.every(function (c) { return Number.isInteger(data[c]) && data[c] >= 1 && data[c] <= 5; });
      return ok ? data : null;
    } catch (e) { return null; }
  }
  function saveRatings(ratings) {
    try { window.localStorage.setItem(KEY, JSON.stringify(ratings)); } catch (e) { /* storage unavailable */ }
  }

  function fillGapList(list, ratings) {
    list.textContent = "";
    CATS.map(function (c) { return { c: c, gap: Math.max(0, TARGET - ratings[c]) }; })
      .sort(function (a, b) { return b.gap - a.gap; })
      .forEach(function (row) {
        var li = document.createElement("li");
        var name = document.createElement("span");
        name.textContent = LABEL[row.c];
        var chip = document.createElement("span");
        var tone = row.gap === 0 ? "ok" : row.gap === 1 ? "warn" : "danger";
        chip.className = "chip chip--" + tone;
        chip.textContent = row.gap === 0 ? "On target" : row.gap + " below target";
        li.appendChild(name);
        li.appendChild(chip);
        list.appendChild(li);
      });
  }

  /* ---------- mobile menu ---------- */
  function initNav() {
    var button = document.querySelector("[data-nav-toggle]");
    var scrim = document.querySelector("[data-scrim]");
    var sidebar = document.getElementById("sidebar");
    if (!button || !scrim || !sidebar) return;

    function setOpen(open, returnFocus) {
      document.body.classList.toggle("nav-open", open);
      button.setAttribute("aria-expanded", String(open));
      button.setAttribute("aria-label", open ? "Close menu" : "Open menu");
      scrim.hidden = !open;
      if (open) {
        var first = sidebar.querySelector("a");
        if (first) first.focus();
      } else if (returnFocus) {
        button.focus();
      }
    }
    button.addEventListener("click", function () { setOpen(!document.body.classList.contains("nav-open"), false); });
    scrim.addEventListener("click", function () { setOpen(false, true); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && document.body.classList.contains("nav-open")) setOpen(false, true);
    });
    var wide = window.matchMedia("(min-width: 900px)");
    var onChange = function (e) { if (e.matches) setOpen(false, false); };
    if (wide.addEventListener) wide.addEventListener("change", onChange);
  }

  /* ---------- dashboard radar ---------- */
  function initHome() {
    var svg = document.querySelector("[data-radar-home]");
    if (!svg) return;
    var serverRatings = parseSavedRatings(svg);
    if (serverRatings) saveRatings(serverRatings);
    var ratings = serverRatings || loadRatings();
    window.PPRadar.render(svg, ratings);
    var empty = document.querySelector("[data-profile-empty]");
    var gaps = document.querySelector("[data-profile-gaps]");
    if (ratings) {
      if (empty) empty.hidden = true;
      if (gaps) { gaps.hidden = false; fillGapList(gaps, ratings); }
    }
  }

  /* ---------- skills form with live chart ---------- */
  function initAssess() {
    var form = document.querySelector("[data-ratings-form]");
    if (!form) return;
    var svg = document.querySelector("[data-radar-live]");
    var gaps = document.querySelector("[data-live-gaps]");

    function read() {
      var r = {};
      CATS.forEach(function (c) { r[c] = Number(form.elements[c].value); });
      return r;
    }
    function sync() {
      var r = read();
      CATS.forEach(function (c) {
        var slider = form.elements[c];
        slider.style.setProperty("--fill", ((r[c] - 1) * 25) + "%");
        var out = form.querySelector('[data-out="' + c + '"]');
        if (out) out.textContent = r[c] + " of 5, " + LEVEL[r[c]];
      });
      if (svg) window.PPRadar.render(svg, r);
      if (gaps) fillGapList(gaps, r);
    }

    if (form.dataset.restore === "true") {
      var saved = parseSavedRatings(form) || loadRatings();
      if (saved) CATS.forEach(function (c) { form.elements[c].value = saved[c]; });
    }
    form.addEventListener("input", sync);
    form.addEventListener("submit", function () { saveRatings(read()); });
    sync();

    var results = document.querySelector("[data-has-results]");
    if (results) {
      results.scrollIntoView({ behavior: reduceMotion ? "auto" : "smooth", block: "start" });
      results.focus({ preventScroll: true });
    }
  }

  /* ---------- one-question-at-a-time quiz ---------- */
  function initQuiz() {
    var form = document.querySelector("[data-quiz]");
    if (!form) return;
    var qs = Array.prototype.slice.call(form.querySelectorAll("[data-question]"));
    if (!qs.length) return;
    var prev = form.querySelector("[data-quiz-prev]");
    var next = form.querySelector("[data-quiz-next]");
    var submit = form.querySelector("[data-quiz-submit]");
    var count = form.querySelector("[data-quiz-count]");
    var bar = form.querySelector("[data-quiz-progress]");
    var dotsBox = form.querySelector("[data-quiz-dots]");
    var note = form.querySelector("[data-quiz-unanswered]");
    var hint = form.querySelector("[data-quiz-hint]");
    var index = 0;
    var dots = [];

    form.classList.add("is-stepper");
    if (hint) hint.hidden = false;

    function answered(q) { return !!q.querySelector("input[type=radio]:checked"); }

    qs.forEach(function (q, n) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "dot";
      b.textContent = String(n + 1);
      b.addEventListener("click", function () { show(n, true); });
      dotsBox.appendChild(b);
      dots.push(b);
    });

    function refresh() {
      var done = qs.filter(answered).length;
      bar.value = done;
      dots.forEach(function (d, n) {
        var isDone = answered(qs[n]);
        d.classList.toggle("is-answered", isDone);
        if (n === index) d.setAttribute("aria-current", "step"); else d.removeAttribute("aria-current");
        d.setAttribute("aria-label", "Question " + (n + 1) + (isDone ? ", answered" : ", not answered"));
      });
      var left = qs.length - done;
      note.textContent = left ? left + (left === 1 ? " question unanswered" : " questions unanswered") : "All questions answered";
    }

    function show(i, moveFocus) {
      index = Math.max(0, Math.min(qs.length - 1, i));
      qs.forEach(function (q, n) { q.hidden = n !== index; });
      count.textContent = "Question " + (index + 1) + " of " + qs.length;
      var last = index === qs.length - 1;
      prev.hidden = index === 0;
      next.hidden = last;
      submit.hidden = !last;
      note.hidden = !last;
      refresh();
      if (moveFocus) qs[index].focus();
    }

    prev.addEventListener("click", function () { show(index - 1, true); });
    next.addEventListener("click", function () { show(index + 1, true); });
    form.addEventListener("change", refresh);

    document.addEventListener("keydown", function (e) {
      if (e.altKey || e.ctrlKey || e.metaKey) return;
      var t = e.target;
      if (t && t.closest && t.closest("textarea, select, input:not([type=radio])")) return;
      if (e.key === "Enter" && t && (t.type === "radio" || (t.hasAttribute && t.hasAttribute("data-question")))) {
        e.preventDefault();
        if (index < qs.length - 1) show(index + 1, true);
        return;
      }
      if (/^[1-9]$/.test(e.key)) {
        var options = qs[index].querySelectorAll("input[type=radio]");
        var chosen = options[Number(e.key) - 1];
        if (chosen) {
          chosen.checked = true;
          chosen.dispatchEvent(new Event("change", { bubbles: true }));
          chosen.focus();
        }
      }
    });

    show(0, false);
  }

  /* ---------- interview timers ---------- */
  function initTimers() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-timer]"), function (card) {
      var total = Number(card.dataset.timer) || 120;
      var button = card.querySelector("[data-timer-btn]");
      var out = card.querySelector("[data-timer-out]");
      var status = card.querySelector("[data-timer-status]");
      var handle = null;
      var left = total;

      function fmt(s) { return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); }
      function stop() { if (handle) { clearInterval(handle); handle = null; } }

      button.addEventListener("click", function () {
        card.classList.remove("is-done");
        status.textContent = "";
        if (handle) {
          stop();
          left = total;
          out.textContent = fmt(total);
          button.textContent = "Start timer";
          return;
        }
        left = total;
        out.textContent = fmt(left);
        button.textContent = "Reset timer";
        handle = setInterval(function () {
          left -= 1;
          out.textContent = fmt(Math.max(left, 0));
          if (left <= 0) {
            stop();
            button.textContent = "Start timer";
            status.textContent = "Time is up.";
            card.classList.add("is-done");
          }
        }, 1000);
      });
    });
  }

  /* ---------- copy to clipboard ---------- */
  function initCopy() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-copy]"), function (button) {
      var target = document.querySelector(button.dataset.copyTarget);
      var status = button.parentElement.querySelector("[data-copy-status]");
      if (!target) return;
      button.addEventListener("click", function () {
        var message;
        var done = function (text) {
          if (status) {
            status.textContent = text;
            setTimeout(function () { status.textContent = ""; }, 3500);
          }
        };
        try {
          navigator.clipboard.writeText(target.textContent).then(
            function () { done("Copied to the clipboard."); },
            function () { selectText(target); done("Text selected. Press Ctrl+C to copy."); }
          );
        } catch (e) {
          selectText(target);
          message = "Text selected. Press Ctrl+C to copy.";
          done(message);
        }
      });
    });
  }
  function selectText(node) {
    var range = document.createRange();
    range.selectNodeContents(node);
    var sel = window.getSelection();
    sel.removeAllRanges();
    sel.addRange(range);
  }

  /* ---------- sparklines ---------- */
  function initSparks() {
    var NS = "http://www.w3.org/2000/svg";
    Array.prototype.forEach.call(document.querySelectorAll("[data-spark]"), function (el) {
      var values = el.dataset.spark.split(",").map(Number).filter(function (n) { return isFinite(n) && el.dataset.spark !== ""; }).slice(-10);
      if (values.length < 2) { el.textContent = values.length ? "Needs one more attempt" : "No attempts"; return; }
      var W = 120, H = 32, pad = 4;
      var svg = document.createElementNS(NS, "svg");
      svg.setAttribute("width", W);
      svg.setAttribute("height", H);
      svg.setAttribute("viewBox", "0 0 " + W + " " + H);
      svg.setAttribute("role", "img");
      svg.setAttribute("aria-label", (el.dataset.sparkName || "Area") + " scores over time: " + values.join(", ") + " percent");
      var pts = values.map(function (v, i) {
        return [pad + (i * (W - 2 * pad)) / (values.length - 1), H - pad - (Math.max(0, Math.min(100, v)) / 100) * (H - 2 * pad)];
      });
      var line = document.createElementNS(NS, "polyline");
      line.setAttribute("class", "spark-line");
      line.setAttribute("points", pts.map(function (p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }).join(" "));
      var last = pts[pts.length - 1];
      var dot = document.createElementNS(NS, "circle");
      dot.setAttribute("class", "spark-dot");
      dot.setAttribute("r", 3);
      dot.setAttribute("cx", last[0].toFixed(1));
      dot.setAttribute("cy", last[1].toFixed(1));
      svg.appendChild(line);
      svg.appendChild(dot);
      el.textContent = "";
      el.appendChild(svg);
    });
  }

  function initBack() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-back]"), function (b) {
      b.addEventListener("click", function () { window.history.back(); });
    });
  }

  function initPasswordToggles() {
    Array.prototype.forEach.call(document.querySelectorAll("[data-pw-toggle]"), function (btn) {
      var input = document.getElementById(btn.dataset.pwToggle);
      if (!input) return;
      btn.hidden = false;
      btn.addEventListener("click", function () {
        var show = input.type === "password";
        input.type = show ? "text" : "password";
        btn.setAttribute("aria-label", show ? "Hide password" : "Show password");
        var use = btn.querySelector("use");
        if (use) use.setAttribute("href", show ? "#i-eye-off" : "#i-eye");
      });
    });
  }

  initNav();
  initHome();
  initAssess();
  initQuiz();
  initTimers();
  initCopy();
  initSparks();
  initBack();
  initPasswordToggles();
})();
