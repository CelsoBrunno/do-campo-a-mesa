from django.contrib import messages
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .carrinho import adicionar, definir, grupos, limpar, remover
from .localizacao import distancia_de, marcar_distancia, selecionar_produtores
from .models import Categoria, ConteudoEducativo, Pedido, Produto, Produtor
from .pedidos import ErroPedido, criar_pedidos


def inicio(request):
    selecionados, modo, dentro = selecionar_produtores(request)
    ids = [produtor.pk for produtor in selecionados]
    destaques = list(
        Produto.objects.filter(
            produtor_id__in=ids,
            disponivel=True,
            quantidade__gt=0,
            produtor__ativo=True,
        ).select_related('produtor', 'categoria').order_by('-criado_em')[:8]
    )
    marcar_distancia(destaques, selecionados)
    nomes_fortes = ('tomate', 'laranja', 'banana', 'cenoura', 'queijo', 'mamão', 'mamao')
    capa = next((item for item in destaques if any(nome in item.nome.lower() for nome in nomes_fortes)), None)
    if capa is None and destaques:
        capa = destaques[0]
    return render(request, 'inicio.html', {
        'destaques': destaques,
        'capa': capa,
        'produtores': selecionados[:6],
        'modo': modo,
        'dentro': dentro,
        'conteudos': ConteudoEducativo.objects.filter(publicado=True)[:3],
    })


def produtores(request):
    selecionados, modo, dentro = selecionar_produtores(request)
    return render(request, 'produtores.html', {
        'produtores': selecionados,
        'modo': modo,
        'dentro': dentro,
    })


def produtor_detalhe(request, pk):
    produtor = get_object_or_404(Produtor.objects.select_related('user__perfil'), pk=pk, ativo=True)
    produtos = produtor.produtos.filter(disponivel=True).select_related('categoria')
    return render(request, 'produtor.html', {
        'produtor': produtor,
        'produtos': produtos,
        'distancia': distancia_de(request, produtor),
    })


def produtos(request):
    busca = request.GET.get('q', '').strip()
    slug = request.GET.get('categoria', '').strip()
    todas = request.GET.get('todas') == '1'
    if todas:
        selecionados = list(Produtor.objects.filter(ativo=True))
        for produtor in selecionados:
            produtor.distancia_km = None
        modo, dentro = 'todos', True
    else:
        selecionados, modo, dentro = selecionar_produtores(request)

    ids = [produtor.pk for produtor in selecionados]
    base = Produto.objects.filter(
        produtor_id__in=ids,
        disponivel=True,
        quantidade__gt=0,
    ).select_related('produtor', 'categoria')
    if busca:
        base = base.filter(
            Q(nome__icontains=busca)
            | Q(descricao__icontains=busca)
            | Q(produtor__nome_propriedade__icontains=busca)
        )
    categorias = Categoria.objects.filter(pk__in=base.values('categoria_id')).order_by('nome')
    if slug:
        base = base.filter(categoria__slug=slug)
    base = base.order_by('nome')
    pagina = Paginator(base, 12).get_page(request.GET.get('page'))
    marcar_distancia(pagina, selecionados)
    consulta = request.GET.copy()
    consulta.pop('page', None)
    return render(request, 'produtos.html', {
        'pagina': pagina,
        'categorias': categorias,
        'busca': busca,
        'categoria_ativa': slug,
        'todas': todas,
        'modo': modo,
        'dentro': dentro,
        'consulta': consulta.urlencode(),
    })


def produto_detalhe(request, pk):
    produto = get_object_or_404(
        Produto.objects.select_related('produtor', 'produtor__user__perfil', 'categoria'),
        pk=pk,
        disponivel=True,
        produtor__ativo=True,
    )
    return render(request, 'produto.html', {
        'produto': produto,
        'distancia': distancia_de(request, produto.produtor),
    })


def mapa(request):
    produtores = Produtor.objects.filter(ativo=True).select_related('user__perfil')
    marcadores = []
    for produtor in produtores:
        if produtor.latitude is None or produtor.longitude is None:
            continue
        marcadores.append({
            'nome': produtor.nome_propriedade,
            'cidade': produtor.cidade,
            'lat': float(produtor.latitude),
            'lng': float(produtor.longitude),
            'url': reverse('produtor', args=[produtor.pk]),
        })
    return render(request, 'mapa.html', {
        'produtores': produtores,
        'marcadores': marcadores,
    })


def educativo(request):
    conteudos = ConteudoEducativo.objects.filter(publicado=True)
    return render(request, 'educativo.html', {'conteudos': conteudos})


def educativo_detalhe(request, pk):
    conteudo = get_object_or_404(ConteudoEducativo, pk=pk, publicado=True)
    return render(request, 'educativo_detalhe.html', {'conteudo': conteudo})


def sobre(request):
    return render(request, 'sobre.html', {
        'total_produtores': Produtor.objects.filter(ativo=True).count(),
        'total_produtos': Produto.objects.filter(disponivel=True, quantidade__gt=0, produtor__ativo=True).count(),
    })


def carrinho(request):
    lista = grupos(request)
    total = sum((grupo['total'] for grupo in lista), start=0)
    return render(request, 'carrinho.html', {'grupos': lista, 'total': total})


@require_POST
def carrinho_adicionar(request, pk):
    produto = get_object_or_404(Produto, pk=pk, disponivel=True, quantidade__gt=0, produtor__ativo=True)
    try:
        quantidade = int(request.POST.get('quantidade', 1))
    except (TypeError, ValueError):
        quantidade = 1
    quantidade = max(1, quantidade)
    novo, limitado = adicionar(request, produto, quantidade)
    if novo < 1:
        messages.error(request, f'{produto.nome} está esgotado.')
    elif limitado:
        messages.warning(
            request,
            f'Só há {produto.quantidade} de {produto.nome}. O carrinho ficou com {novo}.',
        )
    else:
        messages.success(request, f'{produto.nome} foi para o carrinho.')
    if request.POST.get('proxima') == 'ficar':
        return redirect('produto', pk=produto.pk)
    return redirect('carrinho')


@require_POST
def carrinho_atualizar(request, pk):
    produto = get_object_or_404(Produto, pk=pk)
    try:
        quantidade = int(request.POST.get('quantidade', 1))
    except (TypeError, ValueError):
        quantidade = 1
    definir(request, produto, quantidade)
    return redirect('carrinho')


@require_POST
def carrinho_remover(request, pk):
    remover(request, pk)
    messages.success(request, 'Item retirado do carrinho.')
    return redirect('carrinho')


def _anexar_escolhas(request, lista, endereco_base):
    for grupo in lista:
        pid = grupo['produtor'].pk
        if request.method == 'POST':
            grupo['recebimento'] = request.POST.get(f'recebimento_{pid}', Pedido.RETIRADA)
            grupo['pagamento'] = request.POST.get(f'pagamento_{pid}', Pedido.PIX)
            grupo['endereco'] = request.POST.get(f'endereco_{pid}', '')
            grupo['observacao'] = request.POST.get(f'observacao_{pid}', '')
        else:
            grupo['recebimento'] = Pedido.RETIRADA
            grupo['pagamento'] = Pedido.PIX
            grupo['endereco'] = endereco_base
            grupo['observacao'] = ''
    return lista


def _tirar_propria_banca(request, lista):
    if not hasattr(request.user, 'produtor'):
        return lista
    meu_id = request.user.produtor.pk
    retirou = False
    for grupo in lista:
        if grupo['produtor'].pk == meu_id:
            for item in grupo['itens']:
                remover(request, item['produto'].pk)
            retirou = True
    if retirou:
        messages.warning(request, 'Você não compra da própria banca. Esses itens saíram do carrinho.')
    return grupos(request)


def checkout(request):
    if not request.user.is_authenticated:
        messages.info(request, 'Entre na sua conta para concluir o pedido.')
        return redirect(f"{reverse('entrar')}?next={reverse('checkout')}")

    perfil = getattr(request.user, 'perfil', None)
    if perfil is None or not perfil.telefone.strip():
        messages.error(request, 'Cadastre seu telefone para o produtor combinar a retirada ou a entrega.')
        destino = 'painel_perfil' if hasattr(request.user, 'produtor') else 'perfil'
        return redirect(destino)

    lista = _tirar_propria_banca(request, grupos(request))
    if not lista:
        messages.info(request, 'Seu carrinho está vazio.')
        return redirect('produtos')

    endereco_base = perfil.endereco_completo()
    if request.method == 'POST':
        especificacoes = []
        erros = []
        for grupo in lista:
            produtor = grupo['produtor']
            pid = produtor.pk
            recebimento = request.POST.get(f'recebimento_{pid}', '')
            pagamento = request.POST.get(f'pagamento_{pid}', '')
            endereco = request.POST.get(f'endereco_{pid}', '')
            observacao = request.POST.get(f'observacao_{pid}', '')
            if recebimento not in (Pedido.RETIRADA, Pedido.ENTREGA):
                erros.append(f'Escolha retirada ou entrega para {produtor.nome_propriedade}.')
            if recebimento == Pedido.ENTREGA and not produtor.oferece_entrega:
                erros.append(f'{produtor.nome_propriedade} só faz retirada na propriedade.')
            if recebimento == Pedido.ENTREGA and not endereco.strip():
                erros.append(f'Informe o endereço de entrega para {produtor.nome_propriedade}.')
            if pagamento not in (Pedido.PIX, Pedido.DINHEIRO):
                erros.append(f'Escolha Pix ou dinheiro para {produtor.nome_propriedade}.')
            especificacoes.append({
                'produtor': produtor,
                'itens': grupo['itens'],
                'recebimento': recebimento,
                'pagamento': pagamento,
                'endereco': endereco,
                'observacao': observacao,
            })
        if erros:
            for erro in erros:
                messages.error(request, erro)
        else:
            try:
                pedidos = criar_pedidos(request.user, especificacoes)
            except ErroPedido as exc:
                messages.error(request, str(exc))
            else:
                limpar(request)
                request.session['ultimos_pedidos'] = [pedido.pk for pedido in pedidos]
                return redirect('confirmacao')
        lista = grupos(request)

    lista = _anexar_escolhas(request, lista, endereco_base)
    total = sum((grupo['total'] for grupo in lista), start=0)
    return render(request, 'checkout.html', {'grupos': lista, 'total': total})


def confirmacao(request):
    if not request.user.is_authenticated:
        return redirect('entrar')
    ids = request.session.get('ultimos_pedidos') or []
    pedidos = (
        Pedido.objects.filter(pk__in=ids, cliente=request.user)
        .select_related('produtor', 'produtor__user__perfil')
        .prefetch_related('itens')
    )
    if not pedidos:
        return redirect('meus_pedidos')
    return render(request, 'confirmacao.html', {'pedidos': pedidos})


@require_POST
def definir_localizacao(request):
    proxima = request.POST.get('proxima') or reverse('produtores')
    if not url_has_allowed_host_and_scheme(proxima, allowed_hosts={request.get_host()}):
        proxima = reverse('produtores')

    if request.POST.get('limpar'):
        for chave in ('cidade', 'lat', 'lng'):
            request.session.pop(chave, None)
        return redirect(proxima)

    lat = (request.POST.get('lat') or '').strip().replace(',', '.')
    lng = (request.POST.get('lng') or '').strip().replace(',', '.')
    cidade = (request.POST.get('cidade') or '').strip()

    if lat or lng:
        try:
            lat_f = float(lat)
            lng_f = float(lng)
            if not (-90 <= lat_f <= 90 and -180 <= lng_f <= 180):
                raise ValueError
        except (TypeError, ValueError):
            messages.error(request, 'Não foi possível usar essa localização.')
        else:
            request.session['lat'] = lat_f
            request.session['lng'] = lng_f
            request.session.pop('cidade', None)
            return redirect(proxima)

    request.session.pop('lat', None)
    request.session.pop('lng', None)
    if cidade:
        request.session['cidade'] = cidade
    else:
        request.session.pop('cidade', None)
    return redirect(proxima)


def pagina_nao_encontrada(request, exception):
    return render(request, '404.html', status=404)
