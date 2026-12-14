/* haveyoumethash.in — interactions */
(function () {
  "use strict";
  var root = document.documentElement;
  var $ = function (s, c) { return (c || document).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || document).querySelectorAll(s)); };
  var home = root.getAttribute("data-pg") === "home";
  var base = home ? "" : "../";

  /* ---------- theme ---------- */
  function currentScheme() {
    var s = root.getAttribute("data-scheme");
    if (s) return s;
    return matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark";
  }
  function toggleTheme() {
    var next = currentScheme() === "dark" ? "light" : "dark";
    root.setAttribute("data-scheme", next);
    try { localStorage.setItem("scheme", next); } catch (e) {}
    toast(next === "dark" ? "Dark mode" : "Light mode");
  }
  $$("[data-theme-toggle]").forEach(function (b) { b.addEventListener("click", toggleTheme); });

  /* ---------- toast ---------- */
  var toastEl = $("#toast"), toastT;
  function toast(msg) {
    if (!toastEl) return;
    toastEl.textContent = msg;
    toastEl.classList.add("show");
    clearTimeout(toastT);
    toastT = setTimeout(function () { toastEl.classList.remove("show"); }, 1800);
  }

  /* ---------- nav dropdown & mobile menu ---------- */
  var cta = $(".nav-cta");
  if (cta) {
    var ctaBtn = $(".btn", cta);
    ctaBtn.addEventListener("click", function (e) {
      e.stopPropagation();
      var open = cta.classList.toggle("open");
      ctaBtn.setAttribute("aria-expanded", open);
    });
    document.addEventListener("click", function () { cta.classList.remove("open"); ctaBtn.setAttribute("aria-expanded", "false"); });
  }
  var burger = $(".nav-burger");
  if (burger) burger.addEventListener("click", function () {
    var o = document.body.classList.toggle("menu-open");
    burger.setAttribute("aria-expanded", o);
  });
  $$(".nav-panel a").forEach(function (a) { a.addEventListener("click", function () { document.body.classList.remove("menu-open"); }); });

  /* ---------- reveal on scroll ---------- */
  if ("IntersectionObserver" in window) {
    var ro = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add("in"); ro.unobserve(e.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    $$(".reveal").forEach(function (el) { ro.observe(el); });
  } else { $$(".reveal").forEach(function (el) { el.classList.add("in"); }); }

  /* ---------- copy helper ---------- */
  function copy(text, msg) {
    var done = function () { toast(msg); };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done, fallback);
    else fallback();
    function fallback() {
      var t = document.createElement("textarea"); t.value = text; t.style.position = "fixed"; t.style.opacity = "0";
      document.body.appendChild(t); t.select(); try { document.execCommand("copy"); } catch (e) {} t.remove(); done();
    }
  }

  /* ==================== HOME ==================== */
  if (home) {
    /* typing intro, once per session */
    var title = $(".hero-title"), typed = $(".hero-title .typed");
    var full = typed ? typed.getAttribute("data-text") : "";
    var seen = false; try { seen = sessionStorage.getItem("intro") === "1"; } catch (e) {}
    var reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (typed && !seen && !reduce) {
      root.classList.add("intro");
      typed.textContent = "";
      var i = 0;
      (function step() {
        typed.textContent = full.slice(0, ++i);
        if (i < full.length) setTimeout(step, 55 + Math.random() * 45);
        else title.classList.add("done");
      })();
      try { sessionStorage.setItem("intro", "1"); } catch (e) {}
    } else if (typed) { typed.textContent = full; title.classList.add("done"); }

    /* filter: tabs + search */
    var posts = $$(".post"), activeCat = "all", q = "";
    var search = $("#q"), empty = $(".empty"), count = $(".feed-count");
    function apply() {
      var n = 0;
      posts.forEach(function (p) {
        var ok = (activeCat === "all" || p.dataset.cat === activeCat) && (!q || p.dataset.search.indexOf(q) > -1);
        p.hidden = !ok; if (ok) n++;
      });
      if (empty) empty.style.display = n ? "none" : "block";
      if (count) count.textContent = n + (n === 1 ? " essay" : " essays");
      setKbd(-1);
    }
    $$(".tabs button").forEach(function (b) {
      b.addEventListener("click", function () {
        $$(".tabs button").forEach(function (x) { x.setAttribute("aria-selected", "false"); });
        b.setAttribute("aria-selected", "true"); activeCat = b.dataset.cat; apply();
      });
    });
    if (search) search.addEventListener("input", function () { q = search.value.trim().toLowerCase(); apply(); });

    /* j/k row navigation */
    var kbdIdx = -1;
    function visible() { return posts.filter(function (p) { return !p.hidden; }); }
    function setKbd(i) {
      posts.forEach(function (p) { p.classList.remove("kbd"); });
      kbdIdx = i; var v = visible();
      if (i >= 0 && v[i]) { v[i].classList.add("kbd"); v[i].scrollIntoView({ block: "nearest", behavior: "smooth" }); }
    }
    window.__homeKeys = function (k, e) {
      var v = visible();
      if (k === "j" || k === "arrowdown") { e.preventDefault(); setKbd(Math.min(kbdIdx + 1, v.length - 1)); return true; }
      if (k === "k" || k === "arrowup") { if (kbdIdx < 0) return false; e.preventDefault(); setKbd(Math.max(kbdIdx - 1, 0)); return true; }
      if (k === "enter" && kbdIdx >= 0 && v[kbdIdx]) { location.href = $("a", v[kbdIdx]).href; return true; }
      if (k === "s") { e.preventDefault(); search.focus(); return true; }
      return false;
    };
  }

  /* ==================== ARTICLE ==================== */
  var prose = $(".prose");
  if (prose) {
    /* figures: turn source notes into numbered captions */
    var figs = $$("figure", prose), n = 0;
    figs.forEach(function (f) {
      var note = $(".marginnote", f);
      var iframe = $("iframe", f);
      if (iframe && !$(".frame", f)) { var fr = document.createElement("div"); fr.className = "frame"; f.insertBefore(fr, iframe); fr.appendChild(iframe); }
      if ($("figcaption", f)) return;
      n++;
      f.id = f.id || "fig-" + n;
      var cap = document.createElement("figcaption");
      var text = note ? note.innerHTML : (iframe ? "Video" : ($("img", f) && $("img", f).alt) || "");
      cap.innerHTML = '<span class="fig-n">Fig ' + n + "</span><span>" + text + "</span>";
      f.appendChild(cap);
    });

    /* tree: figures + closing section, scroll-spy */
    var tree = $(".tree");
    var marks = [];
    if (tree) {
      var first = $("p", prose); if (first) { first.id = first.id || "start"; marks.push({ el: first, label: "Opening" }); }
      figs.forEach(function (f, i) {
        var cap = $("figcaption span:last-child", f);
        var lbl = cap ? cap.textContent.replace(/\s+/g, " ").trim() : "Figure";
        if (lbl.length > 42) lbl = lbl.slice(0, 40) + "…";
        marks.push({ el: f, label: "Fig " + (i + 1) + " · " + lbl, sub: true });
      });
      var end = $(".a-end"); if (end) marks.push({ el: end, label: "Comments & next" });
      marks.forEach(function (m) {
        var li = document.createElement("li"), a = document.createElement("a");
        a.href = "#" + (m.el.id || (m.el.id = "s-" + Math.random().toString(36).slice(2, 7)));
        a.innerHTML = "<span></span>"; a.firstChild.textContent = m.label;
        if (m.sub) li.style.paddingLeft = "18px";
        li.appendChild(a); tree.appendChild(li); m.a = a;
      });
    }

    /* progress */
    var bar = $(".meter i"), pct = $(".meter-pct"), top = $(".topbar"), rail = $(".a-rail"), head = $(".a-head");
    var ticking = false;
    function update() {
      ticking = false;
      var r = prose.getBoundingClientRect();
      var total = prose.offsetHeight - innerHeight * 0.6;
      var p = Math.max(0, Math.min(1, (-r.top + innerHeight * 0.25) / Math.max(1, total)));
      var v = Math.round(p * 100);
      if (bar) bar.style.width = v + "%";
      if (pct) pct.textContent = (v < 10 ? "0" : "") + v + "%";
      if (top) top.style.transform = "scaleX(" + p + ")";
      if (rail && head) rail.classList.toggle("stuck", head.getBoundingClientRect().bottom < 40);
      var cur = null;
      marks.forEach(function (m) { if (m.el.getBoundingClientRect().top < innerHeight * 0.45) cur = m; });
      marks.forEach(function (m) { m.a && m.a.classList.toggle("on", m === cur); });
    }
    addEventListener("scroll", function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    addEventListener("resize", update);
    update();

    /* share */
    var url = location.href.split("#")[0];
    $$("[data-copy-url]").forEach(function (b) { b.addEventListener("click", function () { copy(url, "Link copied"); }); });
    $$("[data-copy-text]").forEach(function (b) {
      b.addEventListener("click", function () {
        var t = $(".a-title").textContent.trim() + "\n\n" + $$("p", prose).map(function (p) { return p.textContent.trim(); }).filter(Boolean).join("\n\n");
        copy(t, "Essay text copied");
      });
    });
  }

  /* ---------- keyboard ---------- */
  var keys = $(".keys");
  function toggleKeys(force) { if (keys) keys.classList.toggle("open", force); }
  $$("[data-keys]").forEach(function (b) { b.addEventListener("click", function () { toggleKeys(); }); });
  document.addEventListener("keydown", function (e) {
    var t = e.target;
    if (e.key === "Escape") {
      toggleKeys(false); document.body.classList.remove("menu-open");
      if (t && t.blur && t.id === "q") t.blur();
      return;
    }
    if (e.metaKey || e.ctrlKey || e.altKey) return;
    if (t && (t.tagName === "INPUT" || t.tagName === "TEXTAREA" || t.isContentEditable)) return;
    var k = e.key.toLowerCase();
    if (home && window.__homeKeys && window.__homeKeys(k, e)) return;
    var go = function (h) { location.href = h; };
    switch (k) {
      case "h": go(base + "index.html"); break;
      case "e": go(base + "index.html#essays"); break;
      case "p": go(base + "index.html#epilogue"); break;
      case "b": window.open("https://blog.hashin.me", "_blank"); break;
      case "m": go("mailto:mail@hashin.me?subject=From%20Have%20You%20Met%20Hashin?"); break;
      case "l": toggleTheme(); break;
      case "?": toggleKeys(); break;
      case "[": var pv = $(".pn a.prev"); if (pv) go(pv.href); break;
      case "]": var nx = $(".pn a.next"); if (nx) go(nx.href); break;
      case "t": scrollTo({ top: 0, behavior: "smooth" }); break;
    }
  });

  /* ---------- footer starfield ---------- */
  var cv = $(".space canvas");
  if (cv && cv.getContext) {
    var ctx = cv.getContext("2d"), stars = [], W = 0, H = 0, dpr = Math.min(2, devicePixelRatio || 1), mx = 0, my = 0, run = false;
    function size() {
      W = cv.clientWidth; H = cv.clientHeight; cv.width = W * dpr; cv.height = H * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      stars = [];
      var count = Math.round(W * H / 2600);
      for (var i = 0; i < count; i++) stars.push({ x: Math.random() * W, y: Math.random() * H, r: Math.random() < .12 ? 1.6 : .9, z: .2 + Math.random() * .8, tw: Math.random() * 6.28 });
      /* two dotted "planets" built from a halftone grid */
      [[W * .12, H * .45, 70, 1], [W * .82, H * .9, 140, 0]].forEach(function (pl) {
        for (var gx = -pl[2]; gx <= pl[2]; gx += 7) for (var gy = -pl[2]; gy <= pl[2]; gy += 7) {
          var d = Math.sqrt(gx * gx + gy * gy) / pl[2]; if (d > 1) continue;
          if (pl[3]) { var dx = gx + pl[2] * .45, dd = Math.sqrt(dx * dx + gy * gy) / pl[2]; if (dd < .85) continue; }
          if (Math.random() > (1 - d * .55)) continue;
          stars.push({ x: pl[0] + gx, y: pl[1] + gy, r: 1.3 * (1 - d * .5), z: .15, tw: 0, fixed: true });
        }
      });
    }
    function draw(t) {
      if (!run) return;
      ctx.clearRect(0, 0, W, H);
      var col = getComputedStyle(root).getPropertyValue("--dot").trim() || "#87867f";
      ctx.fillStyle = col;
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i];
        var ox = (mx - W / 2) * .02 * s.z, oy = (my - H / 2) * .02 * s.z;
        var x = s.fixed ? s.x + ox : (s.x + t * .004 * s.z + ox) % W;
        ctx.globalAlpha = s.fixed ? .55 : (.35 + .4 * Math.abs(Math.sin(t / 1400 + s.tw))) * s.z + .1;
        ctx.beginPath(); ctx.arc(x, s.y + oy, s.r, 0, 6.283); ctx.fill();
      }
      ctx.globalAlpha = 1;
      requestAnimationFrame(draw);
    }
    size(); addEventListener("resize", size);
    cv.parentNode.addEventListener("mousemove", function (e) { var r = cv.getBoundingClientRect(); mx = e.clientX - r.left; my = e.clientY - r.top; });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(function (es) { var was = run; run = es[0].isIntersecting; if (run && !was) requestAnimationFrame(draw); }).observe(cv);
    } else { run = true; requestAnimationFrame(draw); }
  }
})();
