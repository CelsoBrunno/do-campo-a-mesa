from .carrinho import contar
from .localizacao import RAIO_KM, cidades


def loja(request):
    return {
        'carrinho_qtd': contar(request),
        'cidade_ativa': request.session.get('cidade', ''),
        'usando_geo': request.session.get('lat') is not None and request.session.get('lng') is not None,
        'cidades_disponiveis': cidades(),
        'raio_km': RAIO_KM,
    }
