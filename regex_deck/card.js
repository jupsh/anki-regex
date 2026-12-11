// Runtime for the deck's drill cards. The build inlines this file into the card templates; the
// build's check (check.mjs) loads it in Node too, so the logic that grades your typed pattern is
// the logic that verified the reference answers.
//
// Each drill's data (a JSON blob in a hidden field) holds a pool of variants that the build has
// already checked. The front picks one at random (never the one shown last time), samples the
// test strings, and remembers what it showed and what you typed. The back reads that back.
//
// Anki desktop keeps the page when it flips to the answer, so `window` carries the state;
// sessionStorage covers clients that load the back as a new page.
// Never write two curly braces in a row in this file: Anki's templates would read them as a field.

(function () {
  "use strict";
  var RX = (typeof window !== "undefined" ? window : globalThis).RX = {};
  var G = typeof window !== "undefined" ? window : globalThis;
  var mem = G.__rxMem = G.__rxMem || {};

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return c === "&" ? "&amp;" : c === "<" ? "&lt;" : c === ">" ? "&gt;" : "&quot;";
    });
  }

  // same output as render.visible() in Python
  function visible(s) {
    return esc(s).replace(/ /g, '<span class="sp"> </span>')
      .replace(/\t/g, '<span class="tab">\t</span>')
      .replace(/\n/g, '<span class="nl"></span>\n');
  }

  function subject(text, spans) {
    if (!text) return '<span class="subj nil">empty string</span>';
    var out = "", pos = 0;
    (spans || []).forEach(function (sp, k) {
      out += visible(text.slice(pos, sp[0]));
      out += sp[0] === sp[1] ? '<span class="empty"></span>'
        : '<mark class="m' + (k % 2) + '">' + visible(text.slice(sp[0], sp[1])) + "</mark>";
      pos = sp[1];
    });
    return '<span class="subj">' + out + visible(text.slice(pos)) + "</span>";
  }

  function chip(s) {
    return s ? '<span class="chip">' + visible(s) + "</span>" : '<span class="chip nil">empty</span>';
  }

  RX.visible = visible;
  RX.subject = subject;

  // ------------------------------------------------------------------ state

  function put(k, v) {
    mem[k] = v;
    try { G.sessionStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* no storage */ }
  }

  function get(k) {
    if (mem[k] !== undefined) return mem[k];
    try {
      var s = G.sessionStorage.getItem(k);
      return s === null ? undefined : JSON.parse(s);
    } catch (e) { return undefined; }
  }

  function lastVariant(id) {
    try {
      var s = G.localStorage.getItem("rxv:" + id);
      return s === null ? -1 : Number(s);
    } catch (e) { return -1; }
  }

  function rememberVariant(id, v) {
    try { G.localStorage.setItem("rxv:" + id, String(v)); } catch (e) { /* no storage */ }
  }

  function randInt(n) { return Math.floor(Math.random() * n); }

  function shuffle(a) {
    for (var i = a.length - 1; i > 0; i--) {
      var j = randInt(i + 1), t = a[i];
      a[i] = a[j];
      a[j] = t;
    }
    return a;
  }

  function range(n) {
    var a = [];
    for (var i = 0; i < n; i++) a.push(i);
    return a;
  }

  // a variant other than last time's, when there's a choice
  function chooseVariant(d) {
    var n = d.variants.length, last = lastVariant(d.id), v = randInt(n);
    if (n > 1 && v === last) v = (v + 1 + randInt(n - 1)) % n;
    rememberVariant(d.id, v);
    return v;
  }

  // index 0 (the key case) always, then a random sample of the rest, in random order
  function sample(n, k) {
    var rest = shuffle(range(n).slice(1)).slice(0, Math.max(0, k - 1));
    return shuffle([0].concat(rest));
  }

  // ------------------------------------------------------------------ grading a typed pattern

  RX.compile = function (pattern, mode, flags) {
    var src = mode === "full" ? "^(?:" + pattern + ")$" : pattern;
    return new RegExp(src, (flags || "") + (mode === "find" ? "g" : ""));
  };

  // v: a write variant; cases: [[string, should match], ...] (find mode ignores them)
  RX.run = function (v, mode, flags, pattern, cases) {
    var re;
    try { re = RX.compile(pattern, mode, flags); } catch (e) { return { error: e.message }; }
    if (mode === "find") {
      var spans = [], got = [], m;
      re.lastIndex = 0;
      while ((m = re.exec(v.text)) !== null && got.length < 200) {
        spans.push([m.index, m.index + m[0].length]);
        got.push(m[0]);
        if (m[0] === "") re.lastIndex++;
      }
      var ok = got.length === v.find.length && got.every(function (g, i) { return g === v.find[i]; });
      return { spans: spans, got: got, ok: ok };
    }
    var rows = cases.map(function (c) {
      var m = re.exec(c[0]), hit = m !== null;
      return { s: c[0], want: c[1], hit: hit, span: hit ? [m.index, m.index + m[0].length] : null,
               ok: hit === c[1] };
    });
    return { rows: rows, ok: rows.every(function (r) { return r.ok; }) };
  };

  RX.cases = function (v, yes, no) {
    return yes.map(function (i) { return [v.yes[i], true]; })
      .concat(no.map(function (i) { return [v.no[i], false]; }));
  };

  function unshown(n, shown) {
    return range(n).filter(function (i) { return shown.indexOf(i) < 0; });
  }

  // the strings shown on the front, then every other one the variant has: all of them grade
  RX.allCases = function (v, st) {
    var shown = RX.cases(v, st.yes, st.no);
    return { shown: shown.length, cases: shown.concat(RX.cases(v, unshown(v.yes.length, st.yes),
                                                                 unshown(v.no.length, st.no))) };
  };

  function report(d, v, st, pattern) {
    if (!pattern) return '<div class="verdict none">You didn’t type a pattern.</div>';
    var all = d.mode === "find" ? { shown: 0, cases: [] } : RX.allCases(v, st);
    var res = RX.run(v, d.mode, d.flags, pattern, all.cases);
    if (res.error) return '<div class="verdict bad">Not a valid regex: ' + esc(res.error) + "</div>";
    var out = "";
    if (d.mode === "find") {
      out += '<div class="verdict ' + (res.ok ? "good" : "bad") + '">' +
        (res.ok ? "✓ Finds exactly the right matches" : "✗ Not the right matches") + "</div>";
      out += '<div class="textbox">' + subject(v.text, res.spans) + "</div>";
      out += '<div class="found"><span class="k">found</span> ' +
        (res.got.length ? res.got.map(chip).join(" ") : '<span class="muted">nothing</span>') + "</div>";
      out += '<div class="found"><span class="k">wanted</span> ' + v.find.map(chip).join(" ") + "</div>";
      return out;
    }
    // every string grades; the hidden ones are listed only when they fail
    var n = res.rows.length, hidden = n - all.shown;
    var bad = res.rows.filter(function (r) { return !r.ok; }).length;
    var badHidden = res.rows.slice(all.shown).filter(function (r) { return !r.ok; });
    out += '<div class="verdict ' + (bad ? "bad" : "good") + '">' +
      (bad ? "✗ " + bad + " of " + n + " wrong" : "✓ All " + n + " right") +
      (hidden ? ' <span class="muted">(' + hidden + " not shown on the front)</span>" : "") + "</div>";
    function row(r) {
      return '<tr class="' + (r.ok ? "ok" : "fail") + '"><td class="mark">' + (r.ok ? "✓" : "✗") +
        '</td><td class="s">' + subject(r.s, r.span ? [r.span] : []) + '</td><td class="want">' +
        (r.want ? "should match" : "shouldn’t match") + "</td></tr>";
    }
    out += '<table class="results">' + res.rows.slice(0, all.shown).map(row).join("") +
      (badHidden.length ? '<tr class="sep"><td colspan="3">Also tested (not on the front)</td></tr>' +
        badHidden.map(row).join("") : "") + "</table>";
    return out;
  }

  // ------------------------------------------------------------------ rendering

  function examples(d, v, st) {
    if (d.mode === "find") {
      return '<div class="textbox">' + subject(v.text, []) + "</div>" +
        '<div class="found"><span class="k">find</span> ' + v.find.map(chip).join(" ") + "</div>";
    }
    function col(title, list, idx) {
      return '<div class="col"><div class="k">' + title + "</div>" + idx.map(function (i) {
        return '<div class="ex">' + subject(list[i], []) + "</div>";
      }).join("") + "</div>";
    }
    return '<div class="cols">' + col(d.mode === "search" ? "Should find a match in" : "Should match", v.yes, st.yes) +
      col(d.mode === "search" ? "Should find nothing in" : "Shouldn’t match", v.no, st.no) + "</div>";
  }

  var HINT = {
    full: "The whole string must match (anchors are implied).",
    search: "A match anywhere in the string counts.",
    find: "Find every match, left to right."
  };

  function input(cls, value, placeholder) {
    return '<div class="inbox"><input class="' + cls + '" type="text" autocomplete="off" ' +
      'autocapitalize="off" autocorrect="off" spellcheck="false" placeholder="' + placeholder +
      '" value="' + esc(value || "") + '"></div>';
  }

  // Enter shows the answer, as Anki's own type-in box does
  function wireEnter(el, save) {
    el.addEventListener("input", save);
    el.addEventListener("keypress", function (e) {
      if (e.key !== "Enter") return;
      e.preventDefault();
      save();
      if (typeof G.pycmd === "function") G.pycmd("ans");
      else if (typeof G.showAnswer === "function") G.showAnswer();
    });
  }

  // G.__rxNoFocus: set by the HTML preview while it renders every card at once
  function focusSoon(el) {
    if (G.__rxNoFocus || document.documentElement.classList.contains("mobile")) return;
    setTimeout(function () { el.focus(); }, 0);
  }

  var FRONT = {
    write: function (box, d, key) {
      var v = chooseVariant(d), vv = d.variants[v];
      var st = { v: v, p: vv.given || "",
                 yes: sample((vv.yes || []).length, d.show), no: sample((vv.no || []).length, d.show) };
      put(key, st);
      box.innerHTML = '<div class="task">' + vv.task + "</div>" + examples(d, vv, st) +
        '<div class="hint">' + HINT[d.mode] + (d.flags ? " Flags: <b>" + d.flags + "</b>." : "") + "</div>" +
        input("rx-in", vv.given, vv.given ? "" : "type a regex, then Enter");
      var el = box.querySelector(".rx-in");
      wireEnter(el, function () { st.p = el.value; put(key, st); });
      focusSoon(el);
    },
    pick: function (box, d, key) {
      var yes = [], no = [];
      d.choices.forEach(function (c, i) { (c.y ? yes : no).push(i); });
      // the key yes and key no always appear, the rest at random
      var keep = [yes[0], no[0]].concat(shuffle(yes.slice(1).concat(no.slice(1))).slice(0, d.show - 2));
      var st = { order: shuffle(keep), picks: null };
      put(key, st);
      box.innerHTML = d.pattern + '<div class="prompt">' + d.prompt + "</div>" +
        '<div class="choices">' + st.order.map(function (i) {
          return '<button type="button" class="choice" data-i="' + i + '">' + d.choices[i].s + "</button>";
        }).join("") + "</div>";
      Array.prototype.forEach.call(box.querySelectorAll(".choice"), function (b) {
        b.addEventListener("click", function () {
          b.classList.toggle("on");
          st.picks = Array.prototype.map.call(box.querySelectorAll(".choice.on"),
            function (x) { return Number(x.getAttribute("data-i")); });
          put(key, st);
        });
      });
    },
    predict: function (box, d, key) {
      var v = chooseVariant(d), vv = d.variants[v];
      put(key, { v: v });
      box.innerHTML = vv.p + '<div class="textbox">' + vv.t + "</div>" +
        '<div class="prompt">' + d.prompt + "</div>";
    },
    replace: function (box, d, key) {
      var v = chooseVariant(d), vv = d.variants[v], st = { v: v, a: null };
      put(key, st);
      box.innerHTML = vv.p + '<div class="repl"><span class="k">replace with</span> <code class="rx">' +
        vv.r + "</code></div>" + '<div class="textbox">' + vv.t + "</div>" +
        '<div class="prompt">' + d.prompt + "</div>" + input("rx-out", "", "type the result, then Enter");
      var el = box.querySelector(".rx-out");
      wireEnter(el, function () { st.a = el.value; put(key, st); });
      focusSoon(el);
    }
  };

  var BACK = {
    write: function (box, d, st) {
      var vv = d.variants[st.v], first = st.p;
      box.innerHTML = '<div class="task">' + vv.task + "</div>" +
        '<div class="k yours">Your pattern <span class="muted">(edit it to experiment)</span></div>' +
        input("rx-in", first, "type a regex") + '<div class="rx-report"></div>' +
        '<hr id="answer"><div class="k">A reference answer</div><div class="pattern"><code class="rx">' +
        vv.a + "</code></div>" + (vv.alts ? '<div class="alts">' + vv.alts + "</div>" : "") +
        (vv.note ? '<div class="note">' + vv.note + "</div>" : "");
      var el = box.querySelector(".rx-in"), rep = box.querySelector(".rx-report");
      function show() { rep.innerHTML = report(d, vv, st, el.value); }
      el.addEventListener("input", show);
      show();
    },
    pick: function (box, d, st) {
      var picks = st.picks, right = 0;
      var rows = st.order.map(function (i) {
        var c = d.choices[i], picked = picks ? picks.indexOf(i) >= 0 : null;
        var ok = picks ? picked === c.y : null;
        if (ok) right++;
        var you = !picks ? "" : picked ? " \u00b7 you picked it"
          : (c.y ? " \u00b7 you missed it" : "");
        return '<tr class="' + (ok === null ? "" : ok ? "ok" : "fail") + '"><td class="mark">' +
          (ok === null ? "" : ok ? "\u2713" : "\u2717") + '</td><td class="s">' + c.r + '</td><td class="want">' +
          (c.y ? "matches" : "no match") + you + "</td></tr>";
      }).join("");
      box.innerHTML = d.pattern + '<div class="prompt">' + d.prompt + "</div>" +
        (picks ? '<div class="verdict ' + (right === st.order.length ? "good" : "bad") + '">' +
          right + " of " + st.order.length + " right</div>"
          : '<div class="verdict none">No picks recorded.</div>') +
        '<hr id="answer"><table class="results pick">' + rows + "</table>";
    },
    predict: function (box, d, st) {
      var vv = d.variants[st.v];
      box.innerHTML = vv.p + '<div class="textbox">' + vv.t + "</div>" +
        '<hr id="answer"><div class="textbox">' + vv.r + "</div>" + '<div class="found">' + vv.m + "</div>";
    },
    replace: function (box, d, st) {
      var vv = d.variants[st.v], a = st.a;
      var verdict = a === null || a === undefined || a === ""
        ? '<div class="verdict none">You didn’t type a result.</div>'
        : a.trim() === vv.out.trim()
          ? '<div class="verdict good">✓ Right</div>'
          : '<div class="verdict bad">✗ You typed ' + chip(a) + "</div>";
      box.innerHTML = vv.p + '<div class="repl"><span class="k">replace with</span> <code class="rx">' +
        vv.r + "</code></div>" + '<div class="textbox">' + vv.t + "</div>" + verdict +
        '<hr id="answer"><div class="textbox result">' + subject(vv.out, []) + "</div>";
    }
  };

  function setup(script, side) {
    var wrap = (script && script.closest && script.closest(".wrap")) || document.querySelector(".wrap");
    var box = wrap.querySelector(".rx-card");
    try {
      var d = JSON.parse(wrap.querySelector(".rx-data").textContent), key = "rx:" + d.id;
      if (side === "front") return FRONT[d.kind](box, d, key);
      var st = get(key);
      if (!st) {  // e.g. the browser's preview of the back: show the first variant
        st = { v: 0, p: "", a: null, picks: null, order: range((d.choices || []).length),
               yes: range(((d.variants || [])[0] || {}).yes ? d.variants[0].yes.length : 0),
               no: range(((d.variants || [])[0] || {}).no ? d.variants[0].no.length : 0) };
      }
      BACK[d.kind](box, d, st);
    } catch (e) {
      box.innerHTML = '<div class="verdict bad">This card couldn’t run: ' + esc(e.message) + "</div>";
    }
  }

  RX.front = function (script) { setup(script, "front"); };
  RX.back = function (script) { setup(script, "back"); };
})();
