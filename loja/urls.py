from django.contrib.auth import views as auth_views
from django.urls import path

from . import vistas_conta, vistas_painel, vistas_publicas

urlpatterns = [
    path('', vistas_publicas.inicio, name='inicio'),
    path('produtores/', vistas_publicas.produtores, name='produtores'),
    path('produtores/<int:pk>/', vistas_publicas.produtor_detalhe, name='produtor'),
    path('produtos/', vistas_publicas.produtos, name='produtos'),
    path('produtos/<int:pk>/', vistas_publicas.produto_detalhe, name='produto'),
    path('mapa/', vistas_publicas.mapa, name='mapa'),
    path('educativo/', vistas_publicas.educativo, name='educativo'),
    path('educativo/<int:pk>/', vistas_publicas.educativo_detalhe, name='educativo_detalhe'),
    path('sobre/', vistas_publicas.sobre, name='sobre'),
    path('carrinho/', vistas_publicas.carrinho, name='carrinho'),
    path('carrinho/adicionar/<int:pk>/', vistas_publicas.carrinho_adicionar, name='carrinho_adicionar'),
    path('carrinho/atualizar/<int:pk>/', vistas_publicas.carrinho_atualizar, name='carrinho_atualizar'),
    path('carrinho/remover/<int:pk>/', vistas_publicas.carrinho_remover, name='carrinho_remover'),
    path('checkout/', vistas_publicas.checkout, name='checkout'),
    path('pedido/confirmacao/', vistas_publicas.confirmacao, name='confirmacao'),
    path('localizacao/', vistas_publicas.definir_localizacao, name='localizacao'),
    path('entrar/', vistas_conta.entrar, name='entrar'),
    path('cadastrar/', vistas_conta.cadastrar, name='cadastrar'),
    path('sair/', auth_views.LogoutView.as_view(), name='sair'),
    path('meus-pedidos/', vistas_conta.meus_pedidos, name='meus_pedidos'),
    path('meus-pedidos/<int:pk>/', vistas_conta.pedido_detalhe, name='pedido'),
    path('meus-pedidos/<int:pk>/cancelar/', vistas_conta.cancelar_pedido_cliente, name='cancelar_pedido'),
    path('conta/perfil/', vistas_conta.perfil, name='perfil'),
    path('painel/', vistas_painel.painel, name='painel'),
    path('painel/produtos/', vistas_painel.painel_produtos, name='painel_produtos'),
    path('painel/produtos/novo/', vistas_painel.painel_produto_novo, name='painel_produto_novo'),
    path('painel/produtos/<int:pk>/editar/', vistas_painel.painel_produto_editar, name='painel_produto_editar'),
    path('painel/produtos/<int:pk>/excluir/', vistas_painel.painel_produto_excluir, name='painel_produto_excluir'),
    path('painel/pedidos/', vistas_painel.painel_pedidos, name='painel_pedidos'),
    path('painel/pedidos/<int:pk>/', vistas_painel.painel_pedido, name='painel_pedido'),
    path('painel/vendas/', vistas_painel.painel_vendas, name='painel_vendas'),
    path('painel/perfil/', vistas_painel.painel_perfil, name='painel_perfil'),
]
