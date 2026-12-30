(function () {
  var N = (window.NEWS || []).slice().sort(function (a, b) { return a.date < b.date ? 1 : a.date > b.date ? -1 : 0; });
  var mode = document.body.dataset.news || '';
  var IG = 'https://www.instagram.com/limitersimracing/', TT = 'https://www.tiktok.com/@limitersimracing';

  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function fmt(d) { return new Date(d + 'T00:00:00Z').toLocaleDateString('en-US', { timeZone: 'UTC', year: 'numeric', month: 'long', day: 'numeric' }); }
  function href(a) { return a.url; }
  function anchor(a, cls) { var l = el('a', cls); l.href = href(a); return l; }
  function ext(l) { if (/^https?:/.test(l.href)) { l.target = '_blank'; l.rel = 'noopener'; } return l; }
  function picture(a, cls) {
    var box = el('div', cls || 'thumb');
    if (a.image) { var i = el('img'); i.src = a.image; i.alt = a.imageAlt || ''; i.loading = 'lazy'; box.appendChild(i); }
    else box.classList.add('noimg');
    return box;
  }

  /* Slim "latest headline" bar on every page except the home page */
  if (document.body.dataset.bar === '1' && N.length) {
    var bar = document.getElementById('newsbar');
    if (bar) {
      var w = el('div', 'wrap');
      w.appendChild(el('strong', null, 'Latest'));
      var l = anchor(N[0]); l.textContent = N[0].title; w.appendChild(l);
      bar.appendChild(w); bar.hidden = false;
    }
  }

  /* HOME: headlines first */
  if (mode === 'home') {
    var host = document.querySelector('#headlines .wrap');
    if (host && N.length) {
      var grid = el('div', 'hl-grid');
      var lead = N[0], a = anchor(lead, 'lead-story');
      a.appendChild(picture(lead, 'lead-img'));
      var copy = el('div', 'lead-copy');
      copy.appendChild(el('span', 'tag', lead.category || 'News'));
      copy.appendChild(el('h2', null, lead.title));
      copy.appendChild(el('p', null, fmt(lead.date)));
      a.appendChild(copy); grid.appendChild(a);

      var side = el('div', 'hl-side');
      side.appendChild(el('h2', null, 'More headlines'));
      var rest = N.slice(1, 5);
      if (rest.length) {
        rest.forEach(function (n) {
          var it = anchor(n, 'hl-item');
          it.appendChild(el('time', null, fmt(n.date)));
          it.appendChild(el('span', null, n.title));
          side.appendChild(it);
        });
      } else {
        side.appendChild(el('p', null, 'New stories land here first. Follow the team to catch them.'));
        var sb = el('div', 'btn-row');
        [['Instagram', IG], ['TikTok', TT]].forEach(function (s) { var b = el('a', 'btn ghost', s[0]); b.href = s[1]; ext(b); sb.appendChild(b); });
        side.appendChild(sb);
      }
      var all = el('a', 'hl-all', 'All news'); all.href = 'news.html'; side.appendChild(all);
      grid.appendChild(side); host.appendChild(grid);
    }
  }

})();
