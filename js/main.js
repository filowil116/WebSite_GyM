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

  // ---- Carruseles: scroll-snap nativo + flechas, puntos y teclado ----
  // Abogados: sin reproducción automática. Sectores y "Por qué G&M" (data-autoplay): avanza solo, sin flechas, puntos ni botón de pausa;
  // se detiene con el cursor encima, con el foco dentro y con la pestaña oculta; con movimiento reducido queda como lista.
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
    var auto = parseInt(car.getAttribute('data-autoplay'), 10) || 0;
    if (auto && reduceMotion.matches) { car.classList.add('as-list'); return; }
    var nav = document.createElement('div');
    var prev = arrowBtn(-1), next = arrowBtn(1);
    var dots = document.createElement('div');
    nav.className = 'carousel-nav';
    dots.className = 'carousel-dots';
    if (!auto) {
      nav.appendChild(prev); nav.appendChild(dots); nav.appendChild(next);
      car.appendChild(nav);
    }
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

    if (auto) {
      var hover = false, focused = false, timer = null;
      // Ola 3: línea fina que se llena durante el tiempo de cada diapositiva; vuelve a cero en pausa.
      // Solo en los carruseles con data-progress (sectores); "Por qué G&M" no la lleva.
      var bar = null;
      if (car.hasAttribute('data-progress')) {
        bar = document.createElement('span');
        bar.className = 'carousel-progress';
        bar.setAttribute('aria-hidden', 'true');
        car.appendChild(bar);
        car.style.setProperty('--auto', auto + 'ms');
      }
      var restartBar = function () { if (!bar) return; car.classList.remove('running'); void bar.offsetWidth; car.classList.add('running'); };
      var sync = function () {
        clearInterval(timer);
        timer = null;
        car.classList.remove('running');
        if (hover || focused || document.hidden) return;
        restartBar();
        timer = setInterval(function () { var c = current(); goTo(c >= pages - 1 ? 0 : c + 1); restartBar(); }, auto);
      };
      car.addEventListener('mouseenter', function () { hover = true; sync(); });
      car.addEventListener('mouseleave', function () { hover = false; sync(); });
      track.addEventListener('focusin', function () { focused = true; sync(); });
      track.addEventListener('focusout', function () { focused = false; sync(); });
      track.addEventListener('touchstart', sync, { passive: true });   // a swipe restarts the count
      document.addEventListener('visibilitychange', sync);
      sync();
    }
  });

  // ---- Parallax en la foto del primer bloque: la imagen avanza más lento que la página ----
  // Solo mientras el héroe está en pantalla; sin efecto con movimiento reducido.
  var heroPhoto = document.querySelector('.hero-image > img');
  if (heroPhoto && !reduceMotion.matches) {
    var heroBox = heroPhoto.parentElement, parTick = false;
    var parallax = function () {
      parTick = false;
      var r = heroBox.getBoundingClientRect();
      if (r.bottom <= 0) return;
      heroPhoto.style.transform = 'translate3d(0,' + (Math.max(0, window.scrollY) * 0.35).toFixed(1) + 'px,0)';
    };
    window.addEventListener('scroll', function () {
      if (!parTick) { parTick = true; window.requestAnimationFrame(parallax); }
    }, { passive: true });
    parallax();
  }

  // ---- Parallax en las fotos de fondo de sección: solo en escritorio y sin movimiento reducido ----
  // The photo is 240px taller than the section (style.css), so it can move up to 120px each way.
  var bgPhotos = document.querySelectorAll('.section-photo > .section-bg');
  var desktop = window.matchMedia ? window.matchMedia('(min-width: 901px)') : { matches: true };
  if (bgPhotos.length && !reduceMotion.matches) {
    var bgTick = false;
    var bgParallax = function () {
      bgTick = false;
      var vh = window.innerHeight;
      bgPhotos.forEach(function (img) {
        if (!desktop.matches) { img.style.transform = ''; return; }
        var r = img.parentElement.getBoundingClientRect();
        if (r.bottom < 0 || r.top > vh) return;
        var shift = (r.top + r.height / 2 - vh / 2) * -0.15;
        shift = Math.max(-120, Math.min(120, shift));
        img.style.transform = 'translate3d(0,' + shift.toFixed(1) + 'px,0)';
      });
    };
    var bgRequest = function () {
      if (!bgTick) { bgTick = true; window.requestAnimationFrame(bgParallax); }
    };
    window.addEventListener('scroll', bgRequest, { passive: true });
    window.addEventListener('resize', bgRequest);
    bgParallax();
  }

  // ---- Barra de acciones en móvil: aparece cuando el héroe sale de la pantalla ----
  var bar = document.querySelector('.action-bar');
  var heroEl = document.querySelector('main .hero');
  if (bar) {
    if (heroEl && 'IntersectionObserver' in window) {
      new IntersectionObserver(function (entries) {
        bar.classList.toggle('show', !entries[0].isIntersecting);
      }, { rootMargin: '-72px 0px 0px 0px' }).observe(heroEl);
    } else {
      bar.classList.add('show');
    }
  }

  // ---- Reseñas de Google (SociableKIT): el script externo se carga solo al acercarse a la sección ----
  var sk = document.querySelector('.sk-ww-google-reviews');
  if (sk) {
    var skLoaded = false;
    var loadSk = function () {
      if (skLoaded) return;
      skLoaded = true;
      var s = document.createElement('script');
      s.src = 'https://widgets.sociablekit.com/google-reviews/widget.js';
      s.defer = true;
      document.body.appendChild(s);
    };
    if ('IntersectionObserver' in window) {
      var skObserver = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) { loadSk(); skObserver.disconnect(); }
      }, { rootMargin: '600px 0px' });
      skObserver.observe(sk);
    } else {
      loadSk();
    }
    // Quita el fondo de espera cuando el widget dibuja su contenido
    if ('MutationObserver' in window) {
      var skMo = new MutationObserver(function () {
        if (sk.children.length) { sk.parentNode.classList.add('loaded'); skMo.disconnect(); }
      });
      skMo.observe(sk, { childList: true });
    }
  }

  // ---- Preguntas frecuentes: un enlace a una pregunta (#id) la abre ----
  function openFaq(id) {
    var el = id && document.getElementById(id);
    if (el && el.tagName === 'DETAILS') el.open = true;
  }
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('a[href^="#"]');
    if (a) openFaq(decodeURIComponent(a.getAttribute('href').slice(1)));
  });
  openFaq(decodeURIComponent(location.hash.slice(1)));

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

  // ---- Blog: índice del artículo abierto en escritorio (cerrado en el móvil para no empujar el texto) ----
  var toc = document.querySelector('.toc');
  if (toc && window.matchMedia('(min-width: 768px)').matches) toc.open = true;

  // ---- Blog: botón "Copiar enlace" ----
  document.querySelectorAll('.copy-link').forEach(function (b) {
    b.addEventListener('click', function () {
      var url = b.getAttribute('data-copy');
      var done = function () {
        var old = b.textContent;
        b.textContent = 'Enlace copiado';
        setTimeout(function () { b.textContent = old; }, 2000);
      };
      if (navigator.clipboard) navigator.clipboard.writeText(url).then(done, function () { window.prompt('Copie el enlace:', url); });
      else window.prompt('Copie el enlace:', url);
    });
  });
})();
