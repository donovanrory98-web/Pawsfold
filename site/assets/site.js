// Register filter: species buttons ("both" shows under either) and area select
document.querySelectorAll('.reg-tools').forEach(function (tools) {
  var wrap = tools.parentElement, rows = wrap.querySelectorAll('.reg-row'), count = tools.querySelector('.reg-count');
  var kind = '', area = '', open = false, more = wrap.querySelector('.reg-more'), LIMIT = 12;
  if (more) { more.hidden = false; more.querySelector('button').addEventListener('click', function () { open = true; apply(); }); }
  function apply() {
    var n = 0;
    rows.forEach(function (r) {
      var k = r.getAttribute('data-kind'), a = r.getAttribute('data-area');
      var show = (!kind || k === kind || k === 'both') && (!area || a === area);
      if (show) n++;
      r.hidden = !show || (!open && !kind && !area && more && n > LIMIT);
    });
    if (more) { more.hidden = open || !!kind || !!area || n <= LIMIT; more.querySelector('button').textContent = 'Show all ' + n; }
    if (count) count.textContent = n + (n === 1 ? ' licensed business' : ' licensed businesses');
  }
  var f = tools.querySelector('.filter');
  if (f) f.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return;
    f.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    kind = b.getAttribute('data-f'); apply();
  });
  var s = tools.querySelector('[data-area-filter]');
  if (s) s.addEventListener('change', function () { area = s.value; apply(); });
  apply();
});

/* a link to a region opens its price list */
(function(){function o(){var d=location.hash&&document.getElementById(location.hash.slice(1));if(d&&d.tagName==="DETAILS"&&!d.open){d.open=true;d.scrollIntoView()}}
addEventListener("hashchange",o);o();
document.addEventListener("click",function(v){var a=v.target.closest&&v.target.closest('a[href^="#"]');if(a&&a.getAttribute("href")===location.hash)setTimeout(o,0)})})();
