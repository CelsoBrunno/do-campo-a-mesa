from django.contrib import admin

from .models import Categoria, ConteudoEducativo, ItemPedido, Pedido, Perfil, Produto, Produtor


class ItemPedidoInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ('produto', 'nome_produto', 'quantidade', 'preco_unitario', 'unidade')
    can_delete = False


@admin.register(Perfil)
class PerfilAdmin(admin.ModelAdmin):
    list_display = ('user', 'tipo', 'cidade', 'telefone')
    list_filter = ('tipo', 'cidade')
    search_fields = ('user__username', 'user__first_name', 'cidade', 'telefone')


@admin.register(Produtor)
class ProdutorAdmin(admin.ModelAdmin):
    list_display = ('nome_propriedade', 'cidade', 'oferece_entrega', 'ativo')
    list_filter = ('cidade', 'oferece_entrega', 'ativo')
    search_fields = ('nome_propriedade', 'cidade', 'user__email', 'chave_pix')


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'slug')
    prepopulated_fields = {'slug': ('nome',)}


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'produtor', 'categoria', 'preco', 'quantidade', 'unidade', 'disponivel')
    list_filter = ('categoria', 'disponivel', 'unidade', 'produtor__cidade')
    search_fields = ('nome', 'produtor__nome_propriedade')


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = (
        'id', 'cliente', 'produtor', 'total', 'forma_recebimento',
        'forma_pagamento', 'status', 'status_pagamento', 'criado_em',
    )
    list_filter = ('status', 'status_pagamento', 'forma_pagamento', 'forma_recebimento')
    search_fields = ('cliente__username', 'cliente__first_name', 'produtor__nome_propriedade')
    inlines = [ItemPedidoInline]


@admin.register(ConteudoEducativo)
class ConteudoEducativoAdmin(admin.ModelAdmin):
    list_display = ('titulo', 'publicado', 'criado_em')
    list_filter = ('publicado',)
    search_fields = ('titulo', 'resumo', 'texto')
