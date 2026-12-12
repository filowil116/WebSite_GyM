/* G&M Consultores Jurídicos — interacciones del sitio */
(function () {
  'use strict';

  var WHATSAPP = '573233097429';
  var EMAIL = 'info@gymconsultoresjuridicos.com';

  // ---- Menú móvil ----
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('menu');
  function setMenu(open) {
    nav.classList.toggle('open', open);
    document.body.classList.toggle('menu-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
  }
  if (toggle && nav) {
    toggle.addEventListener('click', function () { setMenu(toggle.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape') setMenu(false); });
  }

  // ---- Sombra de la cabecera ----
  var header = document.querySelector('.site-header');
  function onScroll() { header.classList.toggle('scrolled', window.scrollY > 8); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // ---- Aparición al desplazarse ----
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('visible'); io.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('visible'); });
  }

  // ---- Carruseles (abogados y reseñas): scroll-snap nativo + flechas, puntos y teclado. Sin reproducción automática ----
  var reduceMotion = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function arrowBtn(dir) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'carousel-arrow';
    b.setAttribute('aria-label', dir < 0 ? 'Anterior' : 'Siguiente');
    b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + (dir < 0 ? 'M15 5l-7 7 7 7' : 'M9 5l7 7-7 7') + '"/></svg>';
    return b;
  }
  document.querySelectorAll('.carousel').forEach(function (car) {
    var track = car.querySelector('.carousel-track');
    var slides = track.querySelectorAll('.slide');
    var nav = document.createElement('div');
    var prev = arrowBtn(-1), next = arrowBtn(1);
    var dots = document.createElement('div');
    nav.className = 'carousel-nav';
    dots.className = 'carousel-dots';
    nav.appendChild(prev); nav.appendChild(dots); nav.appendChild(next);
    car.appendChild(nav);
    var perView = 1, pages = 1;

    function stepWidth() { return slides.length > 1 ? slides[1].offsetLeft - slides[0].offsetLeft : track.clientWidth; }
    function maxScroll() { return track.scrollWidth - track.clientWidth; }
    function current() {
      if (track.scrollLeft >= maxScroll() - 2) return pages - 1;
      return Math.round(track.scrollLeft / (perView * stepWidth()));
    }
    function goTo(page) {
      page = Math.max(0, Math.min(pages - 1, page));
      track.scrollTo({ left: Math.min(page * perView * stepWidth(), maxScroll()), behavior: reduceMotion.matches ? 'auto' : 'smooth' });
    }
    function update() {
      var c = current();
      Array.prototype.forEach.call(dots.children, function (d, i) { d.setAttribute('aria-current', i === c ? 'true' : 'false'); });
      prev.disabled = track.scrollLeft <= 2;
      next.disabled = track.scrollLeft >= maxScroll() - 2;
    }
    function layout() {
      var step = stepWidth();
      var gap = step - slides[0].getBoundingClientRect().width;
      perView = Math.max(1, Math.floor((track.clientWidth + gap + 2) / step));
      pages = slides.length > perView ? Math.ceil((slides.length - perView) / perView) + 1 : 1;
      car.classList.toggle('static', maxScroll() <= 2);
      dots.innerHTML = '';
      for (var i = 0; i < pages; i++) {
        var d = document.createElement('button');
        d.type = 'button';
        d.setAttribute('aria-label', 'Ir al grupo ' + (i + 1) + ' de ' + pages);
        d.addEventListener('click', goTo.bind(null, i));
        dots.appendChild(d);
      }
      // Reseñas: "Leer más en Google" solo si el texto se recorta a 5 líneas
      car.querySelectorAll('.review').forEach(function (r) {
        var p = r.querySelector('blockquote p');
        r.classList.toggle('clamped', p.scrollHeight > p.clientHeight + 1);
      });
      update();
    }
    prev.addEventListener('click', function () { goTo(current() - 1); });
    next.addEventListener('click', function () { goTo(current() + 1); });
    var ticking = false;
    track.addEventListener('scroll', function () {
      if (ticking) return;
      ticking = true;
      window.requestAnimationFrame(function () { update(); ticking = false; });
    }, { passive: true });
    car.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      e.preventDefault();
      goTo(current() + (e.key === 'ArrowLeft' ? -1 : 1));
    });
    var resizeTimer;
    window.addEventListener('resize', function () { clearTimeout(resizeTimer); resizeTimer = setTimeout(layout, 150); });
    layout();
  });

  // ---- Año del pie ----
  var year = document.getElementById('year');
  if (year) year.textContent = new Date().getFullYear();

  // ---- Mapa: se carga solo cuando el visitante lo pide (más rápido y sin cookies de terceros) ----
  document.querySelectorAll('[data-map-src]').forEach(function (btn) {
    btn.addEventListener('click', function () {
      var box = btn.closest('.map-box');
      var iframe = document.createElement('iframe');
      iframe.src = btn.getAttribute('data-map-src');
      iframe.title = 'Ubicación de la oficina de G&M Consultores Jurídicos en Bogotá';
      iframe.loading = 'lazy';
      iframe.referrerPolicy = 'no-referrer-when-downgrade';
      iframe.allowFullscreen = true;
      box.innerHTML = '';
      box.appendChild(iframe);
      box.classList.add('loaded');
    });
  });

  // ---- Formularios: redactan el mensaje y lo abren en WhatsApp o en el correo ----
  document.querySelectorAll('form.js-contact').forEach(function (form) {
    var error = form.querySelector('.form-error');
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var firstInvalid = null;
      form.querySelectorAll('[required]').forEach(function (field) {
        var ok = field.type === 'checkbox' ? field.checked : field.value.trim() !== '';
        if (field.type === 'email' && ok) ok = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(field.value.trim());
        field.setAttribute('aria-invalid', ok ? 'false' : 'true');
        if (!ok && !firstInvalid) firstInvalid = field;
      });
      if (firstInvalid) {
        error.hidden = false;
        firstInvalid.focus();
        return;
      }
      error.hidden = true;

      var lines = [];
      var nombre = '';
      var area = form.getAttribute('data-area') || 'Consulta';
      form.querySelectorAll('input, select, textarea').forEach(function (field) {
        if (field.type === 'checkbox' || !field.name) return;
        var value = field.value.trim();
        if (!value) return;
        var label = form.querySelector('label[for="' + field.id + '"]');
        var name = label ? label.textContent.replace('*', '').trim() : field.name;
        if (field.name === 'nombre') nombre = value;
        if (field.name === 'area' || field.name === 'situacion') area = value;
        lines.push(name + ': ' + value);
      });
      var text = 'Hola, quiero información sobre ' + area + '.\n\n' + lines.join('\n');

      var channel = (e.submitter && e.submitter.getAttribute('data-channel')) || 'whatsapp';
      if (channel === 'email') {
        window.location.href = 'mailto:' + EMAIL +
          '?subject=' + encodeURIComponent('Consulta: ' + area + (nombre ? ' (' + nombre + ')' : '')) +
          '&body=' + encodeURIComponent(text);
      } else {
        window.open('https://wa.me/' + WHATSAPP + '?text=' + encodeURIComponent(text), '_blank', 'noopener');
      }
    });
  });
})();
