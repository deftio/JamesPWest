// Makes the Journeys map interactive. Without JavaScript the page shows
// the same places as a plain list, so nothing is lost.
(function () {
  if (typeof bw === 'undefined') return;

  function show(place) {
    PLACES.forEach(function (p) {
      var on = p.id === place.id;
      bw.toggleClass('#pin-' + p.id, 'active', on);
      bw.patch('place-' + p.id, { 'aria-pressed': on });
    });
    bw.patch('place-note', note(place));
  }

  function note(p) {
    return { t: 'div', c: [
      { t: 'h3', c: p.name },
      { t: 'p', a: { class: 'byline' }, c: p.country },
      { t: 'p', c: p.note }
    ] };
  }

  bw.mount('#pins', { t: 'div', c: PLACES.map(function (p) {
    return {
      t: 'span',
      a: {
        id: 'pin-' + p.id,
        class: 'pin live ' + p.label,
        style: 'left:' + p.x + '%;top:' + p.y + '%',
        onclick: function () { show(p); }
      },
      c: { t: 'span', c: p.name }
    };
  }) });

  bw.mount('#places', { t: 'div', c: [
    { t: 'div', a: { class: 'place-buttons', role: 'group', 'aria-label': 'Choose a place' },
      c: PLACES.map(function (p) {
        return {
          t: 'button',
          a: { id: 'place-' + p.id, type: 'button', 'aria-pressed': false, onclick: function () { show(p); } },
          c: p.name
        };
      }) },
    { t: 'div', a: { id: 'place-note', class: 'place-note', 'aria-live': 'polite' } }
  ] });

  show(PLACES.filter(function (p) { return p.id === 'pune'; })[0] || PLACES[0]);
})();
