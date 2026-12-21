(function () {
  var form = document.getElementById('survey'), done = document.getElementById('s-done'), msg = document.getElementById('s-msg'), start = Date.now();
  function finish() { form.hidden = true; done.hidden = false; done.focus(); }
  try { if (localStorage.getItem('peo-survey-2026')) finish(); } catch (e) {}
  function sync() {
    var s = (form.querySelector('[name=status]:checked') || {}).value || '';
    form.querySelectorAll('fieldset').forEach(function (f) {
      var show = f.dataset.show;
      f.hidden = !(!show || show === s || (show === 'user' && (s === 'current' || s === 'former')));
    });
  }
  function value(f) { var x = f.querySelector('input:checked, select'); return x ? x.value : ''; }
  form.addEventListener('change', function (e) { sync(); var f = e.target.closest('fieldset'); if (f) f.classList.remove('miss'); });
  sync();
  form.addEventListener('submit', async function (e) {
    e.preventDefault();
    var a = {}, first = null;
    form.querySelectorAll('fieldset').forEach(function (f) {
      if (f.hidden) return;
      var v = value(f); f.classList.toggle('miss', !v);
      if (!v) { first = first || f; return; }
      a[f.querySelector('input, select').name] = v;
    });
    if (first) { msg.textContent = 'Some questions still need an answer. They’re marked in red.'; first.scrollIntoView({ block: 'center' }); first.querySelector('input, select').focus({ preventScroll: true }); return; }
    var b = form.querySelector('button'); b.disabled = true; msg.textContent = '';
    try {
      var r = await fetch('/api/survey', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ answers: a, website: form.website.value, ms: Date.now() - start }) });
      if (r.status === 201) { try { localStorage.setItem('peo-survey-2026', '1'); } catch (x) {} finish(); return; }
      msg.textContent = r.status === 429 ? 'Too many responses from this network. Please try again later.' : 'Your answers weren’t saved. Please try again in a minute.';
    } catch (x) { msg.textContent = 'You seem to be offline. Your answers are still here, so try again when you’re connected.'; }
    b.disabled = false;
  });
})();
