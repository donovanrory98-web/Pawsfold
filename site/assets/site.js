// Listing filter: All / Cats / Dogs ("both" shows under either)
document.querySelectorAll('.filter').forEach(function (f) {
  var cards = document.querySelectorAll('.card[data-kind]');
  f.addEventListener('click', function (ev) {
    var b = ev.target.closest('button'); if (!b) return;
    f.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
    var want = b.getAttribute('data-f');
    cards.forEach(function (c) { var k = c.getAttribute('data-kind'); c.hidden = !!want && k !== want && k !== 'both'; });
  });
});
