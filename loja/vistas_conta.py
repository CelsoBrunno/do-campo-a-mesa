from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from .demo import ADMIN, contas_tela
from .forms import CadastroForm, EntrarForm, PerfilClienteForm
from .models import Pedido, Perfil
from .pedidos import ErroPedido, cancelar_pedido


def _destino_seguro(request, proximo):
    if proximo and url_has_allowed_host_and_scheme(proximo, allowed_hosts={request.get_host()}):
        return proximo
    return ''


def _lembrar_cidade(request, usuario):
    perfil = getattr(usuario, 'perfil', None)
    if perfil and perfil.cidade and not request.session.get('cidade') and request.session.get('lat') is None:
        request.session['cidade'] = perfil.cidade


def entrar(request):
    if request.user.is_authenticated:
        return redirect('painel' if hasattr(request.user, 'produtor') else 'inicio')
    proximo = _destino_seguro(request, request.POST.get('next') or request.GET.get('next') or '')
    form = EntrarForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        login(request, form.usuario, backend='django.contrib.auth.backends.ModelBackend')
        _lembrar_cidade(request, form.usuario)
        if proximo:
            return redirect(proximo)
        return redirect('painel' if hasattr(form.usuario, 'produtor') else 'inicio')
    return render(request, 'entrar.html', {
        'form': form,
        'next': proximo,
        'contas_demo': contas_tela(),
        'admin_demo': ADMIN,
    })


def cadastrar(request):
    if request.user.is_authenticated:
        return redirect('inicio')
    form = CadastroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        usuario = form.salvar()
        login(request, usuario, backend='django.contrib.auth.backends.ModelBackend')
        _lembrar_cidade(request, usuario)
        messages.success(request, 'Conta criada. Bem-vindo ao Do Campo a Mesa.')
        if hasattr(usuario, 'produtor'):
            return redirect('painel')
        return redirect('inicio')
    return render(request, 'cadastrar.html', {'form': form})


@login_required
def meus_pedidos(request):
    pedidos = (
        Pedido.objects.filter(cliente=request.user)
        .select_related('produtor')
        .prefetch_related('itens')
    )
    return render(request, 'meus_pedidos.html', {'pedidos': pedidos})


@login_required
def pedido_detalhe(request, pk):
    pedido = get_object_or_404(
        Pedido.objects.select_related('produtor', 'produtor__user__perfil').prefetch_related('itens'),
        pk=pk,
        cliente=request.user,
    )
    return render(request, 'pedido.html', {'pedido': pedido})


@login_required
@require_POST
def cancelar_pedido_cliente(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk, cliente=request.user)
    if not pedido.pode_cancelar_cliente():
        messages.error(request, 'Este pedido não pode mais ser cancelado por você.')
        return redirect('pedido', pk=pedido.pk)
    try:
        cancelar_pedido(pedido)
    except ErroPedido as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, f'Pedido {pedido.numero} cancelado. O estoque voltou para o produtor.')
    return redirect('pedido', pk=pedido.pk)


@login_required
def perfil(request):
    if hasattr(request.user, 'produtor'):
        return redirect('painel_perfil')
    perfil_obj = getattr(request.user, 'perfil', None)
    inicial = {
        'nome': request.user.first_name,
        'telefone': perfil_obj.telefone if perfil_obj else '',
        'cidade': perfil_obj.cidade if perfil_obj else '',
        'bairro': perfil_obj.bairro if perfil_obj else '',
        'endereco': perfil_obj.endereco if perfil_obj else '',
    }
    form = PerfilClienteForm(request.POST or None, initial=None if request.method == 'POST' else inicial)
    if request.method == 'POST' and form.is_valid():
        dados = form.cleaned_data
        request.user.first_name = dados['nome'].strip()
        request.user.save(update_fields=['first_name'])
        if perfil_obj is None:
            perfil_obj = Perfil(user=request.user, tipo='cliente')
        perfil_obj.telefone = dados['telefone']
        perfil_obj.cidade = dados['cidade'].strip()
        perfil_obj.bairro = (dados.get('bairro') or '').strip()
        perfil_obj.endereco = dados['endereco'].strip()
        perfil_obj.save()
        request.session['cidade'] = perfil_obj.cidade
        request.session.pop('lat', None)
        request.session.pop('lng', None)
        messages.success(request, 'Seus dados foram atualizados. A loja agora usa a sua cidade.')
        return redirect('perfil')
    return render(request, 'perfil.html', {'form': form})
