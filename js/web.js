// Contacto: el número de WhatsApp, con prefijo y sin espacios. Es lo único que hay que cambiar.
const WHATSAPP = '34674605241';
const $ = (s, d = document) => d.querySelector(s), $$ = (s, d = document) => [...d.querySelectorAll(s)];
const quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;

// contacto directo: WhatsApp con el mensaje empezado, y llamada
$$('[data-wa]').forEach(a => a.href = `https://wa.me/${WHATSAPP}?text=${encodeURIComponent('Hola, Beltrán. He visto tus cortos y quiero saber el precio de uno.')}`);
$$('[data-tel]').forEach(a => a.href = 'tel:+' + WHATSAPP);

// barra
const barra = $('.barra'); const mira = () => barra.classList.toggle('fija', scrollY > innerHeight * .7); addEventListener('scroll', mira, { passive: true }); mira();

// vídeos de fondo: solo se mueven cuando se ven
const portada = $('.portada video'), pausa = $('.pausa'); let parado = quieto || !!navigator.connection?.saveData;
const pinta = () => { pausa.textContent = parado ? 'Reproducir vídeo' : 'Pausar vídeo'; pausa.setAttribute('aria-pressed', parado); };
if (parado) portada.pause(); pinta();
pausa.onclick = () => { parado = !parado; parado ? portada.pause() : portada.play().catch(() => {}); pinta(); };
const ojo = new IntersectionObserver(es => es.forEach(({ target: v, isIntersecting: si }) => { if (v === portada ? parado : quieto) return; si ? v.play().catch(() => {}) : v.pause(); }), { threshold: .15 });
ojo.observe(portada); $$('[data-bucle]').forEach(v => ojo.observe(v));

// reproductor con sonido
const cine = $('#cine'), pelicula = $('video', cine); let vuelve;
$$('[data-video]').forEach(b => b.onclick = () => { vuelve = b; pelicula.src = b.dataset.video; cine.setAttribute('aria-label', b.dataset.titulo); cine.showModal(); pelicula.play().catch(() => {}); });
$('.cerrar').onclick = () => cine.close(); cine.onclick = e => { if (e.target === cine) cine.close(); };
cine.onclose = () => { pelicula.pause(); pelicula.removeAttribute('src'); pelicula.load(); vuelve?.focus(); };

// el tríptico se abre al llegar
const trip = $('.triptico');
if (!quieto) { const abre = () => { const r = trip.getBoundingClientRect(), k = Math.min(1, Math.max(0, (innerHeight * 1.02 - r.top) / (innerHeight * .72))); trip.style.setProperty('--giro', (8 + 58 * (1 - k) ** 2).toFixed(2) + 'deg'); }; addEventListener('scroll', abre, { passive: true }); addEventListener('resize', abre); abre(); }

// borrador contra Full HD
const comp = $('.compara'); $('input', comp).oninput = e => comp.style.setProperty('--x', e.target.value + '%');

// horas por día, del registro de sesiones
const H = [1.9,1.2,2.4,0,2.9,0,4.3,0,2.6,3.4,4.1,4.3,3.6,4,3.4,1.4,1.9,2.4,.1,1.1,8.7,8.3,3.5,11.4,6,3.2,4.3,2.4,5.8,4.3,7.6,3.2,0,0,0,.3,.3,1.5,2.5,2.4,5.6,1.2,0,0,0,0,0,5.9,5.8,12.4,10.3,6.5];
const caja = $('#barras'), lee = $('#lectura'), fecha = new Intl.DateTimeFormat('es-ES', { weekday: 'long', day: 'numeric', month: 'long' }), M = Math.max(...H);
H.forEach((h, i) => { const b = document.createElement('i'); b.style.cssText = `--h:${h / M * 100}%;--d:${i * 12}ms`; if (!h) b.className = 'cero'; caja.append(b); });
const marca = i => { [...caja.children].forEach((b, j) => b.classList.toggle('on', i === j)); const d = fecha.format(new Date(2026, 10, 9 + i)), n = H[i].toLocaleString('es-ES'); lee.textContent = `${d[0].toUpperCase() + d.slice(1)}: ${H[i] ? n + (H[i] === 1 ? ' hora' : ' horas') : 'sin sesiones'}`; };
const cual = e => { const r = caja.getBoundingClientRect(); marca(Math.min(H.length - 1, Math.max(0, Math.floor((e.clientX - r.left) / r.width * H.length)))); };
caja.onpointermove = cual; caja.onpointerdown = cual; marca(H.indexOf(M));
if (!quieto) { caja.style.setProperty('--sube', 0); new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { caja.style.setProperty('--sube', 1); o.disconnect(); } }, { threshold: .3 }).observe(caja); }

// lo que hay detrás
const foto = $('#saber-img'); $$('.saber details').forEach(d => d.addEventListener('toggle', () => { if (!d.open) return; const n = `media/img/${d.dataset.img}.webp`; if (foto.src.endsWith(n)) return; const p = new Image(); p.onload = () => { foto.style.opacity = 0; setTimeout(() => { foto.src = n; foto.alt = d.dataset.alt; foto.style.opacity = 1; }, quieto ? 0 : 160); }; p.src = n; }));

// contacto
const F = $('#formulario'), PREG = { aprender: '¿Qué te gustaría saber hacer?', marca: '¿Qué vendes y qué te imaginas?', pack: '¿Qué quieres crear con el pack?' }, QUI = { aprender: 'Quiero aprender a hacer estos vídeos.', marca: 'Quiero un vídeo para mi marca.', pack: 'Quiero el pack.' }, inicio = Date.now();
const camino = () => $('#l-idea').textContent = PREG[F.camino.value]; $$('[name=camino]').forEach(r => r.onchange = camino);
$$('[data-elige]').forEach(a => a.addEventListener('click', () => { F.camino.value = a.dataset.elige; camino(); setTimeout(() => F.nombre.focus({ preventScroll: true }), quieto ? 0 : 700); }));
const falla = (c, t) => { $('#e-' + c.id).textContent = t; c.setAttribute('aria-invalid', !!t); t ? c.setAttribute('aria-describedby', 'e-' + c.id) : c.removeAttribute('aria-describedby'); return !!t; };
[F.nombre, F.idea].forEach(c => c.addEventListener('input', () => c.getAttribute('aria-invalid') === 'true' && falla(c, '')));
F.onsubmit = e => {
  e.preventDefault(); const n = F.nombre.value.trim(), i = F.idea.value.trim(), a = falla(F.nombre, n.length < 2 ? 'Escribe tu nombre.' : ''), b = falla(F.idea, i.length < 10 ? 'Cuéntame un poco más, con una frase vale.' : '');
  if (a || b) return (a ? F.nombre : F.idea).focus(); if (F.web.value || Date.now() - inicio < 2500) return;
  const t = `Hola, Beltrán. Soy ${n}. ${QUI[F.camino.value]}\n\n${i}`; open(`https://wa.me/${WHATSAPP}?text=${encodeURIComponent(t)}`, '_blank', 'noopener'); $('.estado').textContent = 'WhatsApp se ha abierto con tu mensaje. Solo falta que lo envíes.';
};
