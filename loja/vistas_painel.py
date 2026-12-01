from decimal import Decimal

from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import DecimalField, ExpressionWrapper, F, Sum
from django.db.models.deletion import ProtectedError
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import produtor_obrigatorio
from .forms import AtualizarPedidoForm, ProdutoForm, ProdutorPerfilForm
from .models import ItemPedido, Pedido, Perfil, Produto
from .pedidos import ErroPedido, atualizar_pedido


def _resumo(produtor):
    pedidos = Pedido.objects.filter(produtor=produtor)
    ativos = pedidos.exclude(status=Pedido.CANCELADO)
    agora = timezone.localtime()
    inicio_mes = agora.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    vendas_mes = ativos.filter(criado_em__gte=inicio_mes).aggregate(total=Sum('total'))['total'] or Decimal('0')
    vendido = ativos.aggregate(total=Sum('total'))['total'] or Decimal('0')
    recebido = ativos.filter(status_pagamento=Pedido.PAGO).aggregate(total=Sum('total'))['total'] or Decimal('0')
    aguardando = ativos.filter(status_pagamento=Pedido.AGUARDANDO).aggregate(total=Sum('total'))['total'] or Decimal('0')
    quantidade = ativos.count()
    return {
        'pendentes': pedidos.filter(status=Pedido.RECEBIDO).count(),
        'abertos': pedidos.filter(status__in=[Pedido.RECEBIDO, Pedido.CONFIRMADO]).count(),
        'vendas_mes': vendas_mes,
        'vendido': vendido,
        'recebido': recebido,
        'aguardando': aguardando,
        'quantidade_pedidos': quantidade,
        'ticket': (vendido / quantidade) if quantidade else Decimal('0'),
        'produtos': produtor.produtos.count(),
    }


def _mais_vendidos(produtor):
    valor = ExpressionWrapper(
        F('quantidade') * F('preco_unitario'),
        output_field=DecimalField(max_digits=12, decimal_places=2),
    )
    return (
        ItemPedido.objects.filter(pedido__produtor=produtor)
        .exclude(pedido__status=Pedido.CANCELADO)
        .values('nome_produto', 'unidade')
        .annotate(quantidade_total=Sum('quantidade'), valor_total=Sum(valor))
        .order_by('-quantidade_total')[:5]
    )


@produtor_obrigatorio
def painel(request):
    produtor = request.user.produtor
    ultimos = (
        Pedido.objects.filter(produtor=produtor)
        .select_related('cliente')[:5]
    )
    return render(request, 'painel/inicio.html', {
        'resumo': _resumo(produtor),
        'ultimos': ultimos,
        'mais_vendidos': _mais_vendidos(produtor),
    })


@produtor_obrigatorio
def painel_produtos(request):
    produtos = request.user.produtor.produtos.select_related('categoria')
    return render(request, 'painel/produtos.html', {'produtos': produtos})


@produtor_obrigatorio
def painel_produto_novo(request):
    form = ProdutoForm(request.POST or None, request.FILES or None, produtor=request.user.produtor)
    if request.method == 'POST' and form.is_valid():
        produto = form.save(commit=False)
        produto.produtor = request.user.produtor
        produto.save()
        messages.success(request, 'Produto cadastrado.')
        return redirect('painel_produtos')
    return render(request, 'painel/produto_form.html', {'form': form, 'titulo': 'Novo produto', 'produto': None})


@produtor_obrigatorio
def painel_produto_editar(request, pk):
    produto = get_object_or_404(Produto, pk=pk, produtor=request.user.produtor)
    form = ProdutoForm(
        request.POST or None,
        request.FILES or None,
        instance=produto,
        produtor=request.user.produtor,
    )
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Produto atualizado.')
        return redirect('painel_produtos')
    return render(request, 'painel/produto_form.html', {
        'form': form,
        'titulo': 'Editar produto',
        'produto': produto,
    })


@produtor_obrigatorio
def painel_produto_excluir(request, pk):
    produto = get_object_or_404(Produto, pk=pk, produtor=request.user.produtor)
    if request.method == 'POST':
        try:
            produto.delete()
        except ProtectedError:
            produto.disponivel = False
            produto.save(update_fields=['disponivel', 'atualizado_em'])
            messages.warning(
                request,
                'Este produto já entrou em algum pedido, então ele foi ocultado em vez de apagado.',
            )
        else:
            messages.success(request, 'Produto apagado.')
        return redirect('painel_produtos')
    return render(request, 'painel/produto_excluir.html', {'produto': produto})


@produtor_obrigatorio
def painel_pedidos(request):
    status = request.GET.get('status', '')
    consulta = Pedido.objects.filter(produtor=request.user.produtor).select_related('cliente')
    if status in dict(Pedido.STATUS):
        consulta = consulta.filter(status=status)
    pagina = Paginator(consulta, 20).get_page(request.GET.get('page'))
    parametros = request.GET.copy()
    parametros.pop('page', None)
    return render(request, 'painel/pedidos.html', {
        'pagina': pagina,
        'status': status,
        'opcoes_status': Pedido.STATUS,
        'consulta': parametros.urlencode(),
    })


@produtor_obrigatorio
def painel_pedido(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related('cliente__perfil').prefetch_related('itens'),
        pk=pk,
        produtor=request.user.produtor,
    )
    form = AtualizarPedidoForm(request.POST or None, pedido=pedido, initial={
        'status': pedido.status,
        'status_pagamento': pedido.status_pagamento,
    })
    if request.method == 'POST' and form.is_valid():
        try:
            atualizar_pedido(pedido, form.cleaned_data['status'], form.cleaned_data['status_pagamento'])
        except ErroPedido as exc:
            messages.error(request, str(exc))
        else:
            messages.success(request, 'Pedido atualizado.')
            return redirect('painel_pedido', pk=pedido.pk)
    return render(request, 'painel/pedido.html', {'pedido': pedido, 'form': form})


@produtor_obrigatorio
def painel_vendas(request):
    produtor = request.user.produtor
    consulta = Pedido.objects.filter(produtor=produtor).select_related('cliente')
    pagina = Paginator(consulta, 20).get_page(request.GET.get('page'))
    parametros = request.GET.copy()
    parametros.pop('page', None)
    return render(request, 'painel/vendas.html', {
        'resumo': _resumo(produtor),
        'pagina': pagina,
        'mais_vendidos': _mais_vendidos(produtor),
        'consulta': parametros.urlencode(),
    })


@produtor_obrigatorio
def painel_perfil(request):
    usuario = request.user
    produtor = usuario.produtor
    perfil = getattr(usuario, 'perfil', None)
    inicial = {
        'nome': usuario.first_name,
        'telefone': perfil.telefone if perfil else '',
        'nome_propriedade': produtor.nome_propriedade,
        'historia': produtor.historia,
        'cidade': produtor.cidade,
        'bairro': produtor.bairro,
        'endereco': produtor.endereco,
        'chave_pix': produtor.chave_pix,
        'oferece_entrega': produtor.oferece_entrega,
        'info_entrega': produtor.info_entrega,
        'latitude': '' if produtor.latitude is None else f'{produtor.latitude:.6f}',
        'longitude': '' if produtor.longitude is None else f'{produtor.longitude:.6f}',
        'ativo': produtor.ativo,
    }
    form = ProdutorPerfilForm(
        request.POST or None,
        request.FILES or None,
        initial=None if request.method == 'POST' else inicial,
    )
    if request.method == 'POST' and form.is_valid():
        dados = form.cleaned_data
        usuario.first_name = dados['nome'].strip()
        usuario.save(update_fields=['first_name'])
        if perfil is None:
            perfil = Perfil(user=usuario, tipo='produtor')
        perfil.tipo = 'produtor'
        perfil.telefone = dados['telefone']
        perfil.cidade = dados['cidade'].strip()
        perfil.bairro = (dados.get('bairro') or '').strip()
        perfil.endereco = dados['endereco'].strip()
        perfil.save()
        produtor.nome_propriedade = dados['nome_propriedade'].strip()
        produtor.historia = (dados.get('historia') or '').strip()
        produtor.cidade = dados['cidade'].strip()
        produtor.bairro = (dados.get('bairro') or '').strip()
        produtor.endereco = dados['endereco'].strip()
        produtor.chave_pix = dados['chave_pix'].strip()
        produtor.oferece_entrega = bool(dados.get('oferece_entrega'))
        produtor.info_entrega = (dados.get('info_entrega') or '').strip()
        produtor.latitude = dados['latitude']
        produtor.longitude = dados['longitude']
        produtor.ativo = bool(dados.get('ativo'))
        if dados.get('foto'):
            produtor.foto = dados['foto']
        produtor.save()
        messages.success(request, 'Banca atualizada.')
        return redirect('painel_perfil')
    return render(request, 'painel/perfil.html', {'form': form, 'produtor': produtor})
