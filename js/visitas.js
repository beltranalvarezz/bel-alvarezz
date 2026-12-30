// Aviso de cookies y estadística. El contador de Cloudflare solo se carga si la persona acepta.
(() => {
  const FICHA = 'aebf20ebd5f24ff49991605413bd21d6', raiz = new URL('..', document.currentScript.src).href;
  const lee = () => { try { return localStorage.getItem('visitas'); } catch { return null; } };
  const guarda = v => { try { localStorage.setItem('visitas', v); } catch {} };
  const cuenta = () => { if (document.querySelector('[data-cf-beacon]')) return; const s = document.createElement('script'); s.type = 'module'; s.src = 'https://static.cloudflareinsights.com/beacon.min.js'; s.dataset.cfBeacon = JSON.stringify({ token: FICHA }); document.head.append(s); };
  let caja;
  const abre = foco => {
    if (caja) return;
    caja = document.createElement('section'); caja.className = 'aviso'; caja.setAttribute('aria-label', 'Aviso de cookies');
    caja.innerHTML = `<p><b>¿Puedo contar tu visita?</b> Uso una estadística sin cookies ni publicidad. Si dices que no, todo funciona igual. <a href="${raiz}legal/privacidad.html#cookies">Más información</a></p><div><button type="button" class="boton claro" data-v="no">Rechazar</button><button type="button" class="boton claro" data-v="si">Aceptar</button></div>`;
    document.body.append(caja);
    caja.onclick = e => { const v = e.target.dataset?.v; if (!v) return; const antes = lee(); guarda(v); caja.remove(); caja = null; if (v === 'si') cuenta(); else if (antes === 'si') location.reload(); };
    if (foco) caja.querySelector('button').focus();
  };
  document.querySelectorAll('[data-cookies]').forEach(b => b.onclick = () => abre(true));
  if (lee() === 'si') return cuenta();
  if (lee() === 'no') return;
  // en la portada espera al primer movimiento, para no tapar el botón
  if (!document.querySelector('.portada')) return abre();
  const mira = () => { if (scrollY > 120) { removeEventListener('scroll', mira); abre(); } }; addEventListener('scroll', mira, { passive: true }); mira();
})();
