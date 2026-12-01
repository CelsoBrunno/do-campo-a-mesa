from decimal import Decimal, InvalidOperation

from django import template

from loja.models import Produto

register = template.Library()
UNIDADES = dict(Produto.UNIDADES)


@register.filter
def moeda(valor):
    if valor is None or valor == '':
        valor = 0
    try:
        quantizado = Decimal(valor).quantize(Decimal('0.01'))
    except (InvalidOperation, TypeError, ValueError):
        return 'R$ 0,00'
    texto = f'{quantizado:,.2f}'.replace(',', 'X').replace('.', ',').replace('X', '.')
    return f'R$ {texto}'


@register.filter
def unidade_label(codigo):
    return UNIDADES.get(codigo, codigo)


@register.filter
def whatsapp(perfil, texto=''):
    if not hasattr(perfil, 'link_whatsapp'):
        return ''
    return perfil.link_whatsapp(texto)
