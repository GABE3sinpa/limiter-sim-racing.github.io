(function () {
  var S = window.SEASON; if (!S || !S.events) return;
  var E = S.events, DAY = 86400000;
  var todayStart = Math.floor(Date.now() / DAY) * DAY;
  var t = function (e) { return Date.parse(e.date + 'T00:00:00Z'); };
  var fmtDay = function (e) { return new Date(t(e)).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'short', day: 'numeric' }); };
  var fmtMonth = function (e) { return new Date(t(e)).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', year: 'numeric' }); };
  var el = function (tag, cls, text) { var x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  var set = function (k, v) { var x = document.querySelector('[data-k="' + k + '"]'); if (x) x.textContent = v; };

  var R = window.RESULTS || {};
  E.forEach(function (e) {
    var r = R[e.date + '|' + e.name]; if (!r) return;
    if (!e.grid && r.start) e.grid = r.start;
    if (!e.finish && r.finish) e.finish = r.finish;
    e._url = r.url;
  });

  var done = E.filter(function (e) { return !e.off && Number(e.finish) > 0; });
  var f = done.map(function (e) { return Number(e.finish); });
  set('races', done.length);
  set('wins', f.filter(function (n) { return n === 1; }).length);
  set('top5', f.filter(function (n) { return n <= 5; }).length);
  set('top10', f.filter(function (n) { return n <= 10; }).length);
  set('best', f.length ? 'P' + Math.min.apply(null, f) : '-');

  var next = null;
  for (var i = 0; i < E.length; i++) { if (!E[i].off && t(E[i]) >= todayStart) { next = E[i]; break; } }

  var tb = document.querySelector('#log tbody'), month = '';
  if (tb) {
  E.forEach(function (e) {
    var m = fmtMonth(e);
    if (m !== month) {
      month = m;
      var mr = el('tr', 'month'), mh = el('th', null, m); mh.colSpan = 4; mr.appendChild(mh); tb.appendChild(mr);
    }
    var tr = el('tr', (next === e ? 'now' : '') + (e.off ? ' off' : ''));
    tr.appendChild(el('td', null, fmtDay(e)));
    if (e.off) {
      var o = el('td', 'muted', 'Off week'); o.colSpan = 3; tr.appendChild(o);
    } else {
      var nm = el('td');
      if (e._url) { var lk = el('a', null, e.name); lk.href = e._url; nm.appendChild(lk); } else nm.textContent = e.name;
      if (e.chase) nm.appendChild(el('span', 'chase-tag', 'Chase'));
      if (next === e) nm.appendChild(el('span', 'now-tag', t(e) === todayStart ? 'Today' : 'Next'));
      tr.appendChild(nm);
      tr.appendChild(el('td', null, e.grid ? 'P' + e.grid : '-'));
      tr.appendChild(el('td', null, e.finish ? 'P' + e.finish : '-'));
    }
    tb.appendChild(tr);
  });

  }

  var cd = document.getElementById('countdown');
  if (!cd) return;
  var msg = '';
  if (next) {
    var d = Math.round((t(next) - todayStart) / DAY);
    var when = d === 0 ? 'today' : d === 1 ? 'tomorrow' : 'in ' + d + ' days';
    msg = (done.length ? 'Next race: ' : 'Season opens: ') + next.name + ', ' + fmtDay(next) + ' (' + when + ').';
  } else msg = 'Season complete.';
  cd.textContent = msg; cd.hidden = false;
})();
