"""Criação e cancelamento de pedidos. O pagamento não passa por aqui."""

from django.db import transaction

from .models import ItemPedido, Pedido, Produto


class ErroPedido(Exception):
    """Erro que pode ser mostrado para quem está comprando ou vendendo."""


@transaction.atomic
def criar_pedidos(cliente, especificacoes):
    pedidos = []
    for spec in especificacoes:
        produtor = spec['produtor']
        if not produtor.ativo:
            raise ErroPedido(f'{produtor.nome_propriedade} não está recebendo pedidos agora.')
        if spec['recebimento'] == Pedido.ENTREGA and not produtor.oferece_entrega:
            raise ErroPedido(
                f'{produtor.nome_propriedade} não combina entrega. A retirada é na propriedade.'
            )
        if spec['recebimento'] == Pedido.ENTREGA and not spec['endereco'].strip():
            raise ErroPedido(f'Informe o endereço para a entrega de {produtor.nome_propriedade}.')
        if spec['recebimento'] not in (Pedido.RETIRADA, Pedido.ENTREGA):
            raise ErroPedido(f'Escolha retirada ou entrega para {produtor.nome_propriedade}.')
        if spec['pagamento'] not in (Pedido.PIX, Pedido.DINHEIRO):
            raise ErroPedido('O pagamento é Pix ou dinheiro, direto com o produtor.')

        total = 0
        congelados = []
        for item in spec['itens']:
            try:
                produto = Produto.objects.select_for_update().get(pk=item['produto'].pk)
            except Produto.DoesNotExist as exc:
                raise ErroPedido('Um produto do carrinho não está mais disponível.') from exc
            quantidade = item['quantidade']
            if produto.produtor_id != produtor.pk:
                raise ErroPedido('Há um produto que não pertence a esta banca.')
            if not produto.disponivel or produto.quantidade < quantidade:
                raise ErroPedido(f'Estoque insuficiente de {produto.nome}. Atualize o carrinho.')
            produto.quantidade -= quantidade
            produto.save()
            total += produto.preco * quantidade
            congelados.append((produto, quantidade, produto.preco))

        pedido = Pedido.objects.create(
            cliente=cliente,
            produtor=produtor,
            forma_recebimento=spec['recebimento'],
            endereco_entrega=spec['endereco'].strip() if spec['recebimento'] == Pedido.ENTREGA else '',
            forma_pagamento=spec['pagamento'],
            observacao=(spec.get('observacao') or '').strip()[:400],
            total=total,
        )
        for produto, quantidade, preco in congelados:
            ItemPedido.objects.create(
                pedido=pedido,
                produto=produto,
                nome_produto=produto.nome,
                quantidade=quantidade,
                preco_unitario=preco,
                unidade=produto.unidade,
            )
        pedidos.append(pedido)
    return pedidos


@transaction.atomic
def cancelar_pedido(pedido):
    pedido = Pedido.objects.select_for_update().get(pk=pedido.pk)
    if pedido.status == Pedido.CANCELADO:
        return pedido
    if pedido.status == Pedido.CONCLUIDO:
        raise ErroPedido('Pedido concluído não pode ser cancelado.')
    for item in pedido.itens.select_related('produto'):
        produto = Produto.objects.select_for_update().get(pk=item.produto_id)
        produto.quantidade += item.quantidade
        produto.save()
    pedido.status = Pedido.CANCELADO
    pedido.save()
    return pedido


def atualizar_pedido(pedido, novo_status, novo_pagamento):
    if novo_status not in Pedido.TRANSICOES.get(pedido.status, set()):
        raise ErroPedido('Essa mudança de situação não é permitida.')
    if pedido.status == Pedido.CANCELADO:
        raise ErroPedido('Pedido cancelado não pode ser alterado.')
    if novo_pagamento not in (Pedido.AGUARDANDO, Pedido.PAGO):
        raise ErroPedido('Situação de pagamento inválida.')
    if novo_status == Pedido.CANCELADO:
        return cancelar_pedido(pedido)
    pedido.status = novo_status
    pedido.status_pagamento = novo_pagamento
    pedido.save()
    return pedido
