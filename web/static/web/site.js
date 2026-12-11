/* Comportements communs : en-tête, menu mobile, apparition progressive, repérage des ancres,
   bande de molécules et formulaire de contact (ouvre la messagerie de l'utilisateur). */
(function () {
  var header = document.getElementById('site-header');
  var btn = document.getElementById('menu-btn');
  var nav = document.getElementById('main-nav');

  /* En-tête : fond plein dès que l'on quitte le haut de page */
  function onScroll() { if (header) header.classList.toggle('scrolled', window.scrollY > 24); }
  onScroll();
  window.addEventListener('scroll', onScroll, { passive: true });

  /* Menu mobile */
  if (btn && header && nav) {
    btn.addEventListener('click', function () {
      var open = header.classList.toggle('open');
      btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    });
    nav.addEventListener('click', function (e) {
      if (e.target.closest('a')) { header.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { header.classList.remove('open'); btn.setAttribute('aria-expanded', 'false'); }
    });
  }

  /* Apparition progressive des sections */
  var items = document.querySelectorAll('.reveal');
  if (!('IntersectionObserver' in window)) {
    items.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { threshold: 0.12, rootMargin: '0px 0px -40px 0px' });
    items.forEach(function (el) { io.observe(el); });
  }

  /* Page d'accueil : le menu suit la section affichée (Home, À propos, Contactez-nous) */
  if (document.body.dataset.page === 'home' && 'IntersectionObserver' in window && nav) {
    var links = {
      home: nav.querySelector('[data-nav="home"]'),
      about: nav.querySelector('[data-nav="about"]'),
      contact: nav.querySelector('[data-nav="contact"]')
    };
    var set = function (key) {
      Object.keys(links).forEach(function (k) { if (links[k]) links[k].classList.toggle('on', k === key); });
    };
    var seen = { 'a-propos': false, 'contact': false };
    var spy = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { seen[en.target.id] = en.isIntersecting; });
      set(seen.contact ? 'contact' : seen['a-propos'] ? 'about' : 'home');
    }, { rootMargin: '-45% 0px -45% 0px' });
    ['a-propos', 'contact'].forEach(function (id) { var s = document.getElementById(id); if (s) spy.observe(s); });
  }

  /* Bande de molécules : flèches de défilement */
  var strip = document.querySelector('.mol-strip');
  document.querySelectorAll('[data-strip]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!strip) return;
      var dir = b.dataset.strip === 'next' ? 1 : -1;
      strip.scrollBy({ left: dir * strip.clientWidth * 0.8, behavior: 'smooth' });
    });
  });

  /* Contact : prépare un message dans la messagerie de l'utilisateur (aucun envoi côté serveur) */
  var form = document.getElementById('contact-form');
  if (form) {
    var status = document.getElementById('contact-status');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var name = form.elements.cname.value.trim(), mail = form.elements.cmail.value.trim(), msg = form.elements.cmsg.value.trim();
      if (!name || !mail || !msg) { status.textContent = 'Merci de renseigner votre nom, votre adresse e-mail et votre message.'; status.dataset.state = 'error'; return; }
      var subject = 'Retrosyn — message de ' + name;
      var body = msg + '\n\n— ' + name + ' (' + mail + ')';
      status.textContent = 'Votre application de messagerie va s\'ouvrir avec le message prêt à être envoyé.';
      status.dataset.state = 'ok';
      window.location.href = 'mailto:' + form.dataset.mail + '?subject=' + encodeURIComponent(subject) + '&body=' + encodeURIComponent(body);
    });
  }
})();
