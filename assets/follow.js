/* Dunong follow strip: the band under the Dunong bar that invites visitors to follow Dunong.
   THIS IS THE ONE PLACE TO CHANGE THE CHANNELS. Paste a link into `url` to turn a channel on;
   leave it "" to keep it hidden. Every Dunong site reads this file, so no rebuild is needed.
   `only` limits a channel to some sites (agapay, laro, basa, bantay, asenso, presyo, damayan, dunong). */
(function () {
  var CHANNELS = [
    { k: 'fb', url: 'https://www.facebook.com/profile.php?id=61597358663423',
      tl: ['Sundan ang Dunong sa Facebook: bagong libreng tools at tips araw-araw', 'Sundan kami sa Facebook', 'I-follow'],
      en: ['Follow Dunong on Facebook for new free tools and tips every day', 'Follow us on Facebook', 'Follow'] },
    { k: 'yt', url: 'https://www.youtube.com/@dunong-ph',
      tl: ['Panoorin sa YouTube kung paano gamitin ang bawat libreng Dunong tool', 'Panoorin kami sa YouTube', 'Subscribe'],
      en: ['Watch short how-to videos for every free Dunong tool on YouTube', 'Watch us on YouTube', 'Subscribe'] },
    { k: 'tt', url: 'https://www.tiktok.com/@dunong.org',
      tl: ['Nasa TikTok na rin ang Dunong: mabilis na tips, libre, walang sign-up', 'Sundan kami sa TikTok', 'I-follow'],
      en: ['Dunong is on TikTok: quick tips, free, no sign-up', 'Follow us on TikTok', 'Follow'] },
    { k: 'ig', url: 'https://www.instagram.com/dunong.org86/',
      tl: ['Sundan ang Dunong sa Instagram para sa bagong tools at guides', 'Sundan kami sa Instagram', 'I-follow'],
      en: ['Follow Dunong on Instagram for new tools and guides', 'Follow us on Instagram', 'Follow'] },
    { k: 'grp', url: 'https://www.facebook.com/share/g/1FM2r8eKaG/', only: ['agapay', 'dunong'],
      tl: ['Pastor o church worker? Sumali sa Dunong Agapay group sa Facebook', 'Sumali sa group ng pastors', 'Sumali'],
      en: ['Pastor or church worker? Join the Dunong Agapay group on Facebook', 'Join the pastors\u2019 group', 'Join'] }
  ];
  var EVERY = 7000;          // ms each invite stays up
  var REST_AFTER_TOUCH = 15000;

  var ICON = {
    fb: '<rect width="26" height="26" rx="7" fill="#1877f2"/><path d="M14.3 21v-6.6h2.2l.4-2.6h-2.6v-1.6c0-.8.3-1.3 1.4-1.3h1.3V6.6a17 17 0 0 0-2-.1c-2 0-3.3 1.2-3.3 3.4v1.9H9.5v2.6h2.2V21z" fill="#fff"/>',
    yt: '<rect width="26" height="26" rx="7" fill="#ff0000"/><path d="M10.5 8.5v9l7.5-4.5z" fill="#fff"/>',
    tt: '<rect width="26" height="26" rx="7" fill="#111"/><path d="M15.6 6h-2.4v9.6a2.1 2.1 0 1 1-1.6-2.05v-2.5a4.6 4.6 0 1 0 4 4.55V10.6a5.6 5.6 0 0 0 3.2 1V9.2A3.3 3.3 0 0 1 15.6 6z" fill="#fff"/>',
    ig: '<defs><linearGradient id="dfol-ig" x1="0" y1="1" x2="1" y2="0"><stop offset="0" stop-color="#f9a23b"/><stop offset=".5" stop-color="#e1306c"/><stop offset="1" stop-color="#833ab4"/></linearGradient></defs><rect width="26" height="26" rx="7" fill="url(#dfol-ig)"/><rect x="7" y="7" width="12" height="12" rx="3.6" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="13" cy="13" r="2.9" fill="none" stroke="#fff" stroke-width="1.7"/><circle cx="16.4" cy="9.6" r=".9" fill="#fff"/>',
    grp: '<rect width="26" height="26" rx="7" fill="#1877f2"/><circle cx="10" cy="10.5" r="2.6" fill="#fff"/><circle cx="16.6" cy="11" r="2.1" fill="#fff" opacity=".8"/><path d="M5.5 19c0-2.8 2-4.6 4.5-4.6s4.5 1.8 4.5 4.6z" fill="#fff"/><path d="M15.4 19c0-1.6-.5-2.9-1.3-3.8.8-.5 1.6-.7 2.5-.7 2 0 3.6 1.5 3.6 4.5z" fill="#fff" opacity=".8"/>'
  };

  var root = document.getElementById('dfol');
  if (!root || root.hidden) return;
  var site = root.getAttribute('data-site') || '';
  var view = root.querySelector('.dfol-v');
  var next = root.querySelector('.dfol-n');
  var list = CHANNELS.filter(function (c) { return c.url && (!c.only || c.only.indexOf(site) >= 0); });
  if (!list.length) { root.hidden = true; return; }

  function lang() { return /^en/i.test(document.documentElement.lang || '') ? 'en' : 'tl'; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  var cur = 0, slides = [];
  function render() {
    var L = lang();
    root.setAttribute('aria-label', L === 'en' ? 'Follow Dunong' : 'Sundan ang Dunong');
    next.setAttribute('aria-label', L === 'en' ? 'Next' : 'Susunod');
    root.querySelector('.dfol-x').setAttribute('aria-label', L === 'en' ? 'Close' : 'Isara');
    view.innerHTML = list.map(function (c, i) {
      var t = c[L];
      return '<a class="dfol-a" href="' + esc(c.url) + '" target="_blank" rel="noopener" data-k="' + c.k + '"' +
        (i === cur ? '' : ' aria-hidden="true" tabindex="-1"') + '>' +
        '<svg class="dfol-ic" viewBox="0 0 26 26" aria-hidden="true">' + ICON[c.k] + '</svg>' +
        '<span class="dfol-t">' + esc(t[0]) + '</span><span class="dfol-s">' + esc(t[1]) + '</span>' +
        '<span class="dfol-b">' + esc(t[2]) + '</span></a>';
    }).join('');
    slides = view.querySelectorAll('.dfol-a');
  }
  function show(i) {
    cur = (i + slides.length) % slides.length;
    for (var j = 0; j < slides.length; j++) {
      if (j === cur) { slides[j].removeAttribute('aria-hidden'); slides[j].removeAttribute('tabindex'); }
      else { slides[j].setAttribute('aria-hidden', 'true'); slides[j].setAttribute('tabindex', '-1'); }
    }
  }

  // Start on a different channel each visit, so every channel gets seen.
  cur = Math.floor(Math.random() * list.length);
  render();
  if (list.length < 2) return;

  next.hidden = false;
  var still = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var paused = false, restUntil = 0;
  function tick() {
    if (!still && !paused && !document.hidden && Date.now() > restUntil) show(cur + 1);
  }
  setInterval(tick, EVERY);
  next.addEventListener('click', function () { show(cur + 1); restUntil = Date.now() + REST_AFTER_TOUCH; });
  root.addEventListener('mouseenter', function () { paused = true; });
  root.addEventListener('mouseleave', function () { paused = false; });
  root.addEventListener('focusin', function () { paused = true; });
  root.addEventListener('focusout', function () { paused = false; });

  // Swipe left or right on phones.
  var x0 = null;
  view.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; restUntil = Date.now() + REST_AFTER_TOUCH; }, { passive: true });
  view.addEventListener('touchend', function (e) {
    if (x0 === null) return;
    var dx = e.changedTouches[0].clientX - x0; x0 = null;
    if (Math.abs(dx) > 40) show(cur + (dx < 0 ? 1 : -1));
  }, { passive: true });

  // Agapay switches language in the page; follow it.
  if (window.MutationObserver) new MutationObserver(function () { render(); show(cur); })
    .observe(document.documentElement, { attributes: true, attributeFilter: ['lang'] });
})();
