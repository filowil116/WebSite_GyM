/* G&M Consultores Jurídicos — interacciones básicas */
(function () {
  'use strict';

  // TODO: reemplazar por el número real de WhatsApp (solo dígitos, con código de país)
  var WHATSAPP_NUMBER = '00000000000';
  var EMAIL = 'info@gymconsultoresjuridicos.com';

  // Menú móvil
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('menu');
  function setMenu(open) {
    nav.classList.toggle('open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Cerrar menú' : 'Abrir menú');
  }
  toggle.addEventListener('click', function () {
    setMenu(toggle.getAttribute('aria-expanded') !== 'true');
  });
  nav.addEventListener('click', function (e) {
    if (e.target.closest('a')) setMenu(false);
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') setMenu(false);
  });

  // Sombra de la cabecera al desplazarse
  var header = document.querySelector('.site-header');
  function onScroll() { header.classList.toggle('scrolled', window.scrollY > 10); }
  window.addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  // Animación de aparición
  var items = document.querySelectorAll('.reveal');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add('visible');
          io.unobserve(entry.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add('visible'); });
  }

  // Año del pie
  document.getElementById('year').textContent = new Date().getFullYear();

  // Formulario: abre WhatsApp o el cliente de correo con el mensaje redactado
  var form = document.getElementById('contact-form');
  var error = document.getElementById('form-error');
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var data = new FormData(form);
    var nombre = (data.get('nombre') || '').trim();
    var mensaje = (data.get('mensaje') || '').trim();
    if (!nombre || !mensaje) {
      error.hidden = false;
      (nombre ? form.mensaje : form.nombre).focus();
      return;
    }
    error.hidden = true;

    var telefono = (data.get('telefono') || '').trim();
    var area = data.get('area');
    var texto = 'Hola, soy ' + nombre + '.\n' +
      'Área: ' + area + '\n' +
      (telefono ? 'Teléfono: ' + telefono + '\n' : '') +
      '\n' + mensaje;

    var channel = (e.submitter && e.submitter.dataset.channel) || 'whatsapp';
    if (channel === 'email') {
      window.location.href = 'mailto:' + EMAIL +
        '?subject=' + encodeURIComponent('Consulta: ' + area + ' — ' + nombre) +
        '&body=' + encodeURIComponent(texto);
    } else {
      window.open('https://wa.me/' + WHATSAPP_NUMBER + '?text=' + encodeURIComponent(texto), '_blank', 'noopener');
    }
  });
})();
