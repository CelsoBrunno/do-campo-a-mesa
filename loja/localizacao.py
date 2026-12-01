"""Produtores visíveis conforme a cidade escolhida ou a localização do navegador."""

from math import atan2, cos, radians, sin, sqrt

from .models import Produtor

RAIO_KM = 40


def haversine(lat1, lon1, lat2, lon2):
    raio_terra = 6371
    delta_lat = radians(lat2 - lat1)
    delta_lon = radians(lon2 - lon1)
    a = sin(delta_lat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(delta_lon / 2) ** 2
    return 2 * raio_terra * atan2(sqrt(a), sqrt(1 - a))


def cidades():
    return list(
        Produtor.objects.filter(ativo=True)
        .order_by('cidade')
        .values_list('cidade', flat=True)
        .distinct()
    )


def selecionar_produtores(request):
    """Devolve (lista, modo, dentro_do_filtro).

    modo: geo, cidade ou todos.
    dentro_do_filtro fica falso quando a geolocalização não acha ninguém no raio
    e a lista passa a ser a dos mais próximos.
    """
    produtores = list(Produtor.objects.filter(ativo=True))
    lat = request.session.get('lat')
    lng = request.session.get('lng')
    cidade = (request.session.get('cidade') or '').strip()

    for produtor in produtores:
        produtor.distancia_km = None

    if lat is not None and lng is not None:
        for produtor in produtores:
            if produtor.latitude is None or produtor.longitude is None:
                continue
            produtor.distancia_km = round(
                haversine(float(lat), float(lng), float(produtor.latitude), float(produtor.longitude)),
                1,
            )
        com_distancia = [produtor for produtor in produtores if produtor.distancia_km is not None]
        com_distancia.sort(key=lambda produtor: produtor.distancia_km)
        perto = [produtor for produtor in com_distancia if produtor.distancia_km <= RAIO_KM]
        if perto:
            return perto, 'geo', True
        return com_distancia[:6], 'geo', False

    if cidade:
        filtrados = [produtor for produtor in produtores if produtor.cidade.casefold() == cidade.casefold()]
        return filtrados, 'cidade', True

    return produtores, 'todos', True


def distancia_de(request, produtor):
    lat = request.session.get('lat')
    lng = request.session.get('lng')
    if lat is None or lng is None or produtor.latitude is None or produtor.longitude is None:
        return None
    return round(haversine(float(lat), float(lng), float(produtor.latitude), float(produtor.longitude)), 1)


def marcar_distancia(produtos, selecionados):
    distancias = {produtor.pk: getattr(produtor, 'distancia_km', None) for produtor in selecionados}
    for produto in produtos:
        produto.distancia_km = distancias.get(produto.produtor_id)
