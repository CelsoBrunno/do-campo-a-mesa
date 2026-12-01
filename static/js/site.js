(function () {
  document.querySelectorAll('[data-copiar]').forEach(function (botao) {
    botao.addEventListener('click', function () {
      var alvo = document.getElementById(botao.getAttribute('data-copiar'));
      if (!alvo) return;
      var texto = alvo.textContent.trim();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(texto).then(function () {
          botao.textContent = 'Copiado';
        });
      }
    });
  });

  var geo = document.getElementById('usar-geo');
  if (geo) {
    geo.addEventListener('click', function () {
      if (!navigator.geolocation) {
        window.alert('Seu navegador não informou a localização. Escolha a cidade.');
        return;
      }
      geo.disabled = true;
      navigator.geolocation.getCurrentPosition(function (pos) {
        document.getElementById('lat-geo').value = pos.coords.latitude;
        document.getElementById('lng-geo').value = pos.coords.longitude;
        document.getElementById('form-local').submit();
      }, function () {
        geo.disabled = false;
        window.alert('Não foi possível usar sua localização. Escolha a cidade.');
      });
    });
  }

  var geoCadastro = document.getElementById('usar-geo-cadastro');
  if (geoCadastro) {
    geoCadastro.addEventListener('click', function () {
      if (!navigator.geolocation) {
        window.alert('Seu navegador não informou a localização.');
        return;
      }
      navigator.geolocation.getCurrentPosition(function (pos) {
        var lat = document.getElementById('id_latitude');
        var lng = document.getElementById('id_longitude');
        if (lat) lat.value = pos.coords.latitude.toFixed(6);
        if (lng) lng.value = pos.coords.longitude.toFixed(6);
      }, function () {
        window.alert('Não foi possível ler a localização deste aparelho.');
      });
    });
  }

  function atualizarTipo() {
    var marcado = document.querySelector('input[name="tipo"]:checked');
    var caixa = document.getElementById('dados-produtor');
    if (!caixa) return;
    caixa.hidden = !marcado || marcado.value !== 'produtor';
  }
  document.querySelectorAll('input[name="tipo"]').forEach(function (campo) {
    campo.addEventListener('change', atualizarTipo);
  });
  atualizarTipo();

  document.querySelectorAll('[data-recebimento]').forEach(function (grupo) {
    function atualizar() {
      var entrega = grupo.querySelector('input[value="entrega"]');
      var caixa = grupo.querySelector('.js-endereco');
      if (caixa && entrega) caixa.hidden = !entrega.checked;
    }
    grupo.addEventListener('change', atualizar);
    atualizar();
  });
})();
