"""Carrinho guardado na sessão. A chave é o id do produto e o valor é a quantidade."""

from .models import Produto

SESSION_KEY = 'carrinho'


def _lido(request):
    bruto = request.session.get(SESSION_KEY, {})
    if not isinstance(bruto, dict):
        return {}
    return bruto


def salvar(request, carrinho):
    request.session[SESSION_KEY] = carrinho
    request.session.modified = True


def limpar(request):
    salvar(request, {})


def contar(request):
    total = 0
    for quantidade in _lido(request).values():
        try:
            total += int(quantidade)
        except (TypeError, ValueError):
            continue
    return total


def adicionar(request, produto, quantidade):
    carrinho = _lido(request)
    chave = str(produto.pk)
    try:
        atual = int(carrinho.get(chave, 0))
    except (TypeError, ValueError):
        atual = 0
    desejado = atual + max(quantidade, 1)
    novo = min(desejado, produto.quantidade)
    if novo < 1:
        carrinho.pop(chave, None)
    else:
        carrinho[chave] = novo
    salvar(request, carrinho)
    return novo, desejado > produto.quantidade


def definir(request, produto, quantidade):
    carrinho = _lido(request)
    chave = str(produto.pk)
    if quantidade < 1 or not produto.disponivel or not produto.produtor.ativo:
        carrinho.pop(chave, None)
    else:
        limitado = min(quantidade, produto.quantidade)
        if limitado < 1:
            carrinho.pop(chave, None)
        else:
            carrinho[chave] = limitado
    salvar(request, carrinho)


def remover(request, produto_id):
    carrinho = _lido(request)
    carrinho.pop(str(produto_id), None)
    salvar(request, carrinho)


def itens_detalhados(request):
    carrinho = _lido(request)
    if not carrinho:
        return []

    ids = []
    for chave in carrinho:
        try:
            ids.append(int(chave))
        except (TypeError, ValueError):
            continue

    produtos = {
        produto.pk: produto
        for produto in Produto.objects.select_related('produtor', 'categoria').filter(pk__in=ids)
    }
    itens = []
    alterado = False

    for chave in list(carrinho.keys()):
        try:
            pk = int(chave)
            quantidade = int(carrinho[chave])
        except (TypeError, ValueError):
            carrinho.pop(chave, None)
            alterado = True
            continue

        produto = produtos.get(pk)
        if produto is None or not produto.disponivel or not produto.produtor.ativo or produto.quantidade < 1:
            carrinho.pop(chave, None)
            alterado = True
            continue
        if quantidade > produto.quantidade:
            quantidade = produto.quantidade
            carrinho[chave] = quantidade
            alterado = True
        if quantidade < 1:
            carrinho.pop(chave, None)
            alterado = True
            continue
        itens.append({
            'produto': produto,
            'quantidade': quantidade,
            'subtotal': produto.preco * quantidade,
        })

    if alterado:
        salvar(request, carrinho)
    return itens


def grupos(request):
    mapa = {}
    for item in itens_detalhados(request):
        produtor = item['produto'].produtor
        grupo = mapa.setdefault(produtor.pk, {'produtor': produtor, 'itens': [], 'total': 0})
        grupo['itens'].append(item)
        grupo['total'] += item['subtotal']
    return list(mapa.values())
