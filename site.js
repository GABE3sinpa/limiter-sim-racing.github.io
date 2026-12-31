/* Site-wide behaviour: settings from config.js, race-day banner, next-race countdown, forms, timeline. */
(function () {
  var C = window.SITE || {}, DAY = 864e5, MAIL = 'contactlimitersimracing@gmail.com';
  var me = document.currentScript, root = me ? me.getAttribute('src').replace(/site\.js.*$/, '') : '';
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function safe(u) { return /^https:\/\//i.test(u || ''); }
  function ymd(d) { return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  var utc = function (s) { return Date.parse(s + 'T00:00:00Z'); };
  var todayStr = ymd(new Date()), todayUtc = utc(todayStr);
  var diff = function (s) { return Math.round((utc(s) - todayUtc) / DAY); };
  var fmt = function (s) { return new Date(utc(s)).toLocaleDateString('en-US', { timeZone: 'UTC', month: 'long', day: 'numeric' }); };

  /* Watch live + extra social links */
  var nav = document.getElementById('nav');
  if (safe(C.liveUrl) && nav) { var live = el('a', 'nav-live', 'Watch live'); live.href = C.liveUrl; live.target = '_blank'; live.rel = 'noopener'; nav.appendChild(live); }
  var soc = document.querySelector('.social');
  if (soc) [['Discord', C.discordUrl], ['YouTube', C.youtubeUrl], ['Twitch', C.twitchUrl]].forEach(function (x) {
    if (!safe(x[1])) return; var a = el('a'); a.href = x[1]; a.target = '_blank'; a.rel = 'noopener'; a.appendChild(el('span', null, x[0])); soc.appendChild(a);
  });

  /* Visitor stats (GoatCounter) */
  if (C.goatcounter && /^[a-z0-9-]+$/i.test(C.goatcounter)) {
    var gc = el('script'); gc.async = true; gc.src = 'https://gc.zgo.at/count.js';
    gc.setAttribute('data-goatcounter', 'https://' + C.goatcounter + '.goatcounter.com/count'); document.head.appendChild(gc);
  }

  /* Timeline: mark upcoming items */
  document.querySelectorAll('.timeline li[data-date]').forEach(function (li) { if (utc(li.dataset.date) > todayUtc) li.classList.add('upcoming'); });

  /* Forms: send to Formspree if configured, otherwise open an email */
  document.querySelectorAll('form[data-form]').forEach(function (f) {
    var note = f.querySelector('.form-note'), st = f.querySelector('.form-status'), ok = safe(C.formEndpoint);
    if (note && !ok) note.textContent = 'This opens your email app with your answers filled in. Press send to finish.';
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var data = {}, lines = [];
      Array.prototype.forEach.call(f.elements, function (x) {
        if (!x.name || !x.value) return; data[x.name] = x.value; lines.push((x.getAttribute('data-label') || x.name) + ': ' + x.value);
      });
      var subject = f.dataset.subject || 'Message from the website';
      if (ok) {
        if (st) st.textContent = 'Sending...';
        fetch(C.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(Object.assign({ _subject: subject }, data)) })
          .then(function (r) { if (!r.ok) throw 0; f.reset(); if (st) st.textContent = 'Thanks, we got it.'; })
          .catch(function () { if (st) st.textContent = 'Something went wrong. Please email ' + MAIL + ' instead.'; });
      } else {
        window.location.href = 'mailto:' + MAIL + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(lines.join('\n'));
      }
    });
  });

  /* Race-day banner + next-race panel (needs season.js) */
  function withSeason(cb) {
    if (window.SEASON) return cb();
    var s = el('script'); s.src = root + 'season.js'; s.onload = cb; document.head.appendChild(s);
  }
  withSeason(function () {
    var S = window.SEASON || {}, items = [];
    (S.events || []).forEach(function (e) { if (!e.off) items.push({ kind: 'race', name: e.name, from: e.date, to: e.date, url: root + 'nascar.html#season' }); });
    (S.specials || []).forEach(function (e) { items.push({ kind: 'special', name: e.name, from: e.date, to: e.end || e.date, url: root + (e.url || 'events.html') }); });
    items.sort(function (a, b) { return a.from < b.from ? -1 : a.from > b.from ? 1 : 0; });

    var now = items.filter(function (i) { return i.from <= todayStr && todayStr <= i.to; })[0];
    if (now) {
      var bar = el('a', 'racebar', (now.kind === 'race' ? 'Race day: ' : 'Race week: ') + now.name); bar.href = now.url;
      var first = document.getElementById('newsbar') || document.querySelector('.site-header');
      first.parentNode.insertBefore(bar, first);
    }

    var box = document.querySelector('#nextrace .wrap'); if (!box) return;
    var upcoming = function (kind) { return items.filter(function (i) { return i.kind === kind && i.to >= todayStr; })[0]; };
    var cards = [['Next race', upcoming('race')], ['Next endurance event', upcoming('special')]].filter(function (c) { return c[1]; });
    if (!cards.length) return;
    var grid = el('div', 'nr-grid');
    cards.forEach(function (c) {
      var it = c[1], a = el('a', 'nr-card'); a.href = it.url;
      var left = el('div'); left.appendChild(el('small', null, c[0])); left.appendChild(el('h2', null, it.name));
      left.appendChild(el('p', null, it.from === it.to ? fmt(it.from) : fmt(it.from) + ' to ' + (it.from.slice(0, 7) === it.to.slice(0, 7) ? String(Number(it.to.slice(8))) : fmt(it.to))));
      var count = el('div', 'nr-count'), d = diff(it.from);
      if (it.from <= todayStr) count.appendChild(el('strong', null, 'Now'));
      else if (d === 0) count.appendChild(el('strong', null, 'Today'));
      else if (d === 1) count.appendChild(el('strong', null, 'Tomorrow'));
      else { count.appendChild(el('strong', null, String(d))); count.appendChild(el('span', null, 'days')); }
      a.appendChild(left); a.appendChild(count); grid.appendChild(a);
    });
    var act = el('div', 'nr-actions');
    var cal = el('a', 'btn ghost', 'Add to calendar'); cal.href = root + 'limiter-2027-schedule.ics'; cal.setAttribute('download', ''); act.appendChild(cal);
    var all = el('a', 'btn ghost', 'Full calendar'); all.href = root + 'nascar.html#season'; act.appendChild(all);
    grid.appendChild(act); box.appendChild(grid); document.getElementById('nextrace').hidden = false;
  });
})();
