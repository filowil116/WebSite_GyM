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
