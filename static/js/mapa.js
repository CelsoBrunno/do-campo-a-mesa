(function () {
  var dados = document.getElementById('marcadores');
  var caixa = document.getElementById('mapa');
  if (!dados || !caixa || typeof L === 'undefined') return;

  function escapar(texto) {
    return String(texto)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;');
  }

  var pontos = JSON.parse(dados.textContent);
  delete L.Icon.Default.prototype._getIconUrl;
  L.Icon.Default.mergeOptions({
    iconRetinaUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png',
    iconUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png',
    shadowUrl: 'https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png',
  });

  var mapa = L.map(caixa);
  var ruas = L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 18,
    attribution: '&copy; OpenStreetMap',
  }).addTo(mapa);
  var falhou = 0;
  ruas.on('tileerror', function () {
    falhou += 1;
    if (falhou === 1) {
      caixa.insertAdjacentHTML('beforebegin', '<p class="ajuda">O desenho das ruas não carregou. Ele vem da internet (OpenStreetMap). Os pontos das propriedades continuam na lista abaixo.</p>');
    }
  });
  window.setTimeout(function () { mapa.invalidateSize(); }, 100);

  if (!pontos.length) {
    mapa.setView([-22.9, -47.06], 9);
    return;
  }

  var limites = [];
  pontos.forEach(function (ponto) {
    var marca = L.marker([ponto.lat, ponto.lng]).addTo(mapa);
    marca.bindPopup(
      '<strong>' + escapar(ponto.nome) + '</strong><br>' +
      escapar(ponto.cidade) + '<br><a href="' + escapar(ponto.url) + '">Ver a banca</a>'
    );
    limites.push([ponto.lat, ponto.lng]);
  });
  mapa.fitBounds(limites, { padding: [32, 32] });
})();
