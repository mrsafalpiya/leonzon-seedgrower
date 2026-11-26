/* Contact page: pre-fill varieties from ?variety=<slug>, validate, and show the thank-you
   message. If the form has data-endpoint (set site.form_endpoint in _build/content.json),
   the enquiry is POSTed there first; otherwise nothing is sent (see README). */
(function () {
  var form = document.getElementById('enquiry');
  if (!form) return;

  /* pre-fill from the query string */
  var params = new URLSearchParams(window.location.search);
  params.getAll('variety').forEach(function (v) {
    v.split(',').forEach(function (slug) {
      var box = form.querySelector('input[name="variety"][value="' + CSS.escape(slug.trim().toLowerCase()) + '"]');
      if (box) box.checked = true;
    });
  });

  function field(name) { return form.querySelector('[name="' + name + '"]'); }
  function setInvalid(input, bad) { input.closest('.field').classList.toggle('is-invalid', bad); input.setAttribute('aria-invalid', String(bad)); }
  function validPhone(v) { var d = v.replace(/[\s\-().]/g, ''); return /^(\+?63|0)9\d{9}$/.test(d); }

  ['name', 'mobile'].forEach(function (n) {
    field(n).addEventListener('input', function () { if (this.closest('.field').classList.contains('is-invalid')) check(); });
  });

  function check() {
    var name = field('name'), mobile = field('mobile');
    var badName = name.value.trim().length < 2;
    var badMobile = !validPhone(mobile.value);
    setInvalid(name, badName); setInvalid(mobile, badMobile);
    return badName ? name : badMobile ? mobile : null;
  }

  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var bad = check();
    if (bad) { bad.focus(); return; }

    var endpoint = form.dataset.endpoint;
    var sendErr = form.querySelector('.err-send');
    if (!endpoint) { showThanks(); return; }
    var submit = form.querySelector('[type="submit"]');
    submit.disabled = true;
    sendErr.hidden = true;
    fetch(endpoint, { method: 'POST', body: new FormData(form), headers: { Accept: 'application/json' } })
      .then(function (res) { if (!res.ok) throw new Error(res.status); showThanks(); })
      .catch(function () { sendErr.hidden = false; })
      .then(function () { submit.disabled = false; });
  });

  function showThanks() {
    var picked = Array.prototype.slice.call(form.querySelectorAll('input[name="variety"]:checked'))
      .map(function (b) { return b.dataset.label; });
    var about = picked.length ? picked.join(', ') : 'our seed varieties';
    var mobile = field('mobile').value.trim();

    var box = document.getElementById('form-box');
    var thanks = document.getElementById('thanks');
    thanks.querySelector('[data-varieties]').textContent = about;
    thanks.querySelector('[data-mobile]').textContent = mobile;
    form.hidden = true;
    box.querySelector('.form-intro').hidden = true;
    thanks.hidden = false;
    thanks.focus();
    thanks.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
})();
