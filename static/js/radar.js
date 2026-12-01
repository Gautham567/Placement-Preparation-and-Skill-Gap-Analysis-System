/* Skill radar chart drawn as SVG. Exposes window.PPRadar.render(svg, ratings). */
(function () {
  "use strict";
  var NS = "http://www.w3.org/2000/svg";
  var AXES = [["aptitude", "Aptitude"], ["coding", "Coding"], ["technical", "Technical"], ["hr", "HR"]];
  var DIRS = [[0, -1], [1, 0], [0, 1], [-1, 0]];
  var CX = 220, CY = 180, R = 110, MAX = 5, TARGET = 4;

  function make(name, attrs, parent) {
    var node = document.createElementNS(NS, name);
    Object.keys(attrs || {}).forEach(function (k) { node.setAttribute(k, attrs[k]); });
    if (parent) parent.appendChild(node);
    return node;
  }

  function point(index, value) {
    var angle = -Math.PI / 2 + (index * 2 * Math.PI) / AXES.length;
    var radius = (R * value) / MAX;
    return [CX + radius * Math.cos(angle), CY + radius * Math.sin(angle)];
  }

  function fmt(p) { return p[0].toFixed(1) + "," + p[1].toFixed(1); }

  function ringPoints(level) {
    return AXES.map(function (_, i) { return fmt(point(i, level)); }).join(" ");
  }

  function valid(ratings) {
    if (!ratings) return false;
    return AXES.every(function (a) {
      var v = ratings[a[0]];
      return typeof v === "number" && isFinite(v) && v >= 1 && v <= MAX;
    });
  }

  function build(svg) {
    svg.textContent = "";
    svg.setAttribute("viewBox", "0 0 440 360");
    svg.setAttribute("focusable", "false");

    for (var level = MAX; level >= 1; level--) {
      make("polygon", { "class": "radar-ring" + (level === MAX ? " radar-ring--outer" : ""), points: ringPoints(level) }, svg);
    }
    AXES.forEach(function (_, i) {
      var end = point(i, MAX);
      make("line", { "class": "radar-axis", x1: CX, y1: CY, x2: end[0].toFixed(1), y2: end[1].toFixed(1) }, svg);
    });
    make("polygon", { "class": "radar-target", points: ringPoints(TARGET) }, svg);

    var data = make("g", { "class": "radar-data" }, svg);
    var shape = make("polygon", { "class": "radar-shape", points: "" }, data);
    var dots = AXES.map(function () {
      var dot = make("circle", { "class": "radar-dot", r: 5, cx: CX, cy: CY }, data);
      make("title", {}, dot);
      return dot;
    });

    AXES.forEach(function (a, i) {
      var dir = DIRS[i];
      var x = CX + dir[0] * (R + 16);
      var y = CY + dir[1] * (R + 16);
      var anchor = "middle";
      if (dir[0] === 1) { anchor = "start"; y += 6; }
      else if (dir[0] === -1) { anchor = "end"; y += 6; }
      else if (dir[1] === -1) { y -= 6; }
      else { y += 18; }
      var label = make("text", { "class": "radar-label", x: x, y: y, "text-anchor": anchor }, svg);
      label.textContent = a[1];
    });

    svg._pp = { data: data, shape: shape, dots: dots, shown: false };
  }

  function render(svg, ratings) {
    if (!svg) return;
    if (!svg._pp) build(svg);
    var state = svg._pp;
    if (!valid(ratings)) {
      state.data.setAttribute("hidden", "");
      state.shown = false;
      return;
    }
    state.data.removeAttribute("hidden");
    if (!state.shown) {
      state.data.classList.remove("is-entering");
      void state.data.getBoundingClientRect();
      state.data.classList.add("is-entering");
      state.shown = true;
    }
    state.shape.setAttribute("points", AXES.map(function (a, i) { return fmt(point(i, ratings[a[0]])); }).join(" "));
    AXES.forEach(function (a, i) {
      var p = point(i, ratings[a[0]]);
      state.dots[i].setAttribute("cx", p[0].toFixed(1));
      state.dots[i].setAttribute("cy", p[1].toFixed(1));
      state.dots[i].firstChild.textContent = a[1] + ": " + ratings[a[0]] + " of " + MAX;
    });
  }

  window.PPRadar = { render: render };
})();
