(() => {
  'use strict';

  const scenario = document.getElementById('scenario');
  const current = location.pathname.split('/')[1];
  if ([...scenario.options].some(option => option.value === current)) scenario.value = current;
  scenario.addEventListener('change', () => {
    location.href = new URL('../' + scenario.value + '/', location.href).href;
  });

  const stops = [
    {id:'fr', label:'Annecy · prufustaður', latitude:45.899, longitude:6.129, country_code:'FR'},
    {id:'at', label:'Innsbruck · prufustaður', latitude:47.2692, longitude:11.4041, country_code:'AT'},
  ];
  const points = document.getElementById('points');
  const panel = document.getElementById('panel');
  const updateMap = (rows, focus) => {
    points.value = rows.length
      ? (focus ? 'Valinn kortapunktur: ' : 'Kortapunktar: ') + rows.length + ' · ' + rows[0].name
      : 'Engir kortapunktar.';
  };
  window.NearbyDiscovery.mount({
    host:panel,
    button:document.getElementById('open'),
    context:() => ({owner:'device-fixture', tripId:'device-fixture', stopId:'fr', stops}),
    request:async () => ({error:'Hermt svar fyrri staðaleitar.'}),
    showPoints:updateMap,
    clearPoints:() => updateMap([], false),
  });
  // Test that an action appears without navigating off the isolated page.
  panel.addEventListener('click', event => {
    const link = event.target.closest('a');
    if (!link || link.origin === location.origin) return;
    event.preventDefault();
    points.value = 'Ytri aðgerð prófuð: ' + link.textContent.trim();
  });
})();
