(function () {
  var d = document, w = window;
  w.dataLayer = w.dataLayer || [];
  var btn = d.querySelector('.tk-menu'), nav = d.getElementById('tk-nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var a = nav.classList.toggle('acik');
    btn.setAttribute('aria-expanded', a ? 'true' : 'false');
  });
  d.addEventListener('click', function (e) {
    var el = e.target.closest && e.target.closest('[data-olay]');
    if (el) {
      var ev = el.getAttribute('data-olay');
      w.dataLayer.push({ event: ev, olay_yeri: el.getAttribute('data-yer') || '', sayfa_yolu: location.pathname });
      if (w.gtag && w.TK_DON && w.TK_DON[ev]) w.gtag('event', 'conversion', { send_to: w.TK_DON[ev], transport_type: 'beacon' });
    }
    var hb = e.target.closest && e.target.closest('.tk-harita button');
    if (hb) {
      var k = hb.parentNode, f = d.createElement('iframe');
      f.src = k.getAttribute('data-src'); f.loading = 'lazy'; f.title = 'Tekbir Hurdacılık konumu';
      f.referrerPolicy = 'no-referrer-when-downgrade';
      k.innerHTML = ''; k.appendChild(f); k.classList.add('acik');
    }
  });
})();
