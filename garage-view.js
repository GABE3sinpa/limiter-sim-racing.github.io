(function () {
  var G = window.GARAGE || {};
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; return e; }
  function safe(u) { return /^https:\/\//i.test(u || ''); }
  function render(list, gridId, emptyId, kind) {
    var grid = document.getElementById(gridId), empty = document.getElementById(emptyId);
    var items = (list || []).filter(function (x) { return safe(kind === 'setup' ? x.buyUrl : x.downloadUrl); });
    if (!items.length) { empty.hidden = false; return; }
    items.forEach(function (x) {
      var c = el('article', 'g-card');
      var th = el('div', 'thumb' + (x.image ? '' : ' noimg'));
      if (x.image) { var i = el('img'); i.src = x.image; i.alt = ''; i.loading = 'lazy'; th.appendChild(i); }
      c.appendChild(th);
      var b = el('div', 'news-body');
      var chips = el('p', 'news-meta');
      [x.car, x.series].forEach(function (t) { if (t) chips.appendChild(el('span', 'cat', t)); });
      b.appendChild(chips);
      b.appendChild(el('h3', null, x.title));
      if (x.detail) b.appendChild(el('p', 'ex', x.detail));
      if (x.description) b.appendChild(el('p', 'ex', x.description));
      var row = el('div', 'g-buy');
      row.appendChild(el('strong', null, kind === 'setup' ? (x.price || '') : 'Free'));
      var a = el('a', 'btn', kind === 'setup' ? 'Buy setup' : 'Download'); a.href = kind === 'setup' ? x.buyUrl : x.downloadUrl; a.target = '_blank'; a.rel = 'noopener';
      row.appendChild(a); b.appendChild(row); c.appendChild(b); grid.appendChild(c);
    });
  }
  render(G.setups, 'setups-grid', 'setups-empty', 'setup');
  render(G.paints, 'paints-grid', 'paints-empty', 'paint');
})();
