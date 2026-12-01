from decimal import Decimal
from urllib.parse import quote

from django.conf import settings
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse


class Perfil(models.Model):
    TIPOS = [
        ('cliente', 'Cliente'),
        ('produtor', 'Produtor'),
    ]

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='perfil',
    )
    tipo = models.CharField(max_length=20, choices=TIPOS)
    telefone = models.CharField(max_length=20)
    cidade = models.CharField(max_length=80)
    bairro = models.CharField(max_length=80, blank=True)
    endereco = models.CharField(max_length=200, blank=True)

    class Meta:
        verbose_name = 'perfil'
        verbose_name_plural = 'perfis'

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} ({self.get_tipo_display()})'

    def endereco_completo(self):
        return ', '.join(parte for parte in (self.endereco, self.bairro, self.cidade) if parte)

    def link_whatsapp(self, texto=''):
        digitos = ''.join(caractere for caractere in self.telefone if caractere.isdigit())
        if len(digitos) < 10:
            return ''
        if not digitos.startswith('55'):
            digitos = '55' + digitos
        url = f'https://wa.me/{digitos}'
        if texto:
            url += '?text=' + quote(texto)
        return url


class Produtor(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='produtor',
    )
    nome_propriedade = models.CharField(max_length=120)
    historia = models.TextField(blank=True)
    cidade = models.CharField(max_length=80)
    bairro = models.CharField(max_length=80, blank=True)
    endereco = models.CharField(max_length=200)
    latitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    longitude = models.DecimalField(max_digits=9, decimal_places=6, null=True, blank=True)
    chave_pix = models.CharField(max_length=140)
    oferece_entrega = models.BooleanField(default=False)
    info_entrega = models.CharField(max_length=200, blank=True)
    foto = models.ImageField(upload_to='produtores/', blank=True)
    ativo = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'produtor'
        verbose_name_plural = 'produtores'
        ordering = ['nome_propriedade']
        indexes = [models.Index(fields=['cidade'])]

    def __str__(self):
        return self.nome_propriedade

    def get_absolute_url(self):
        return reverse('produtor', args=[self.pk])

    def local_retirada(self):
        return ', '.join(parte for parte in (self.endereco, self.bairro, self.cidade) if parte)


class Categoria(models.Model):
    nome = models.CharField(max_length=60, unique=True)
    slug = models.SlugField(max_length=60, unique=True)

    class Meta:
        verbose_name = 'categoria'
        verbose_name_plural = 'categorias'
        ordering = ['nome']

    def __str__(self):
        return self.nome


class Produto(models.Model):
    UNIDADES = [
        ('kg', 'kg'),
        ('un', 'unidade'),
        ('maco', 'maço'),
        ('duzia', 'dúzia'),
        ('litro', 'litro'),
        ('pote', 'pote'),
    ]

    produtor = models.ForeignKey(Produtor, on_delete=models.CASCADE, related_name='produtos')
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='produtos')
    nome = models.CharField(max_length=120)
    descricao = models.TextField()
    preco = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal('0.01'))],
    )
    quantidade = models.PositiveIntegerField(default=0)
    unidade = models.CharField(max_length=10, choices=UNIDADES)
    foto = models.ImageField(upload_to='produtos/', blank=True)
    disponivel = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'produto'
        verbose_name_plural = 'produtos'
        ordering = ['nome']
        constraints = [
            models.UniqueConstraint(fields=['produtor', 'nome'], name='produto_unico_por_produtor'),
        ]

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse('produto', args=[self.pk])

    @property
    def a_venda(self):
        return self.disponivel and self.quantidade > 0 and self.produtor.ativo


class ConteudoEducativo(models.Model):
    titulo = models.CharField(max_length=160)
    resumo = models.CharField(max_length=240)
    texto = models.TextField()
    publicado = models.BooleanField(default=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'conteúdo educativo'
        verbose_name_plural = 'conteúdos educativos'
        ordering = ['-criado_em']

    def __str__(self):
        return self.titulo

    def get_absolute_url(self):
        return reverse('educativo_detalhe', args=[self.pk])


class Pedido(models.Model):
    RETIRADA = 'retirada'
    ENTREGA = 'entrega'
    RECEBIMENTO = [
        (RETIRADA, 'Retirada com o produtor'),
        (ENTREGA, 'Entrega combinada'),
    ]
    PIX = 'pix'
    DINHEIRO = 'dinheiro'
    PAGAMENTO = [
        (PIX, 'Pix'),
        (DINHEIRO, 'Dinheiro'),
    ]
    RECEBIDO = 'recebido'
    CONFIRMADO = 'confirmado'
    CONCLUIDO = 'concluido'
    CANCELADO = 'cancelado'
    STATUS = [
        (RECEBIDO, 'Recebido'),
        (CONFIRMADO, 'Confirmado'),
        (CONCLUIDO, 'Concluído'),
        (CANCELADO, 'Cancelado'),
    ]
    AGUARDANDO = 'aguardando'
    PAGO = 'pago'
    PAGAMENTO_STATUS = [
        (AGUARDANDO, 'Aguardando'),
        (PAGO, 'Pago'),
    ]
    TRANSICOES = {
        RECEBIDO: {RECEBIDO, CONFIRMADO, CONCLUIDO, CANCELADO},
        CONFIRMADO: {CONFIRMADO, CONCLUIDO, CANCELADO},
        CONCLUIDO: {CONCLUIDO},
        CANCELADO: {CANCELADO},
    }

    cliente = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='pedidos',
    )
    produtor = models.ForeignKey(Produtor, on_delete=models.PROTECT, related_name='pedidos')
    forma_recebimento = models.CharField(max_length=20, choices=RECEBIMENTO)
    endereco_entrega = models.CharField(max_length=200, blank=True)
    forma_pagamento = models.CharField(max_length=20, choices=PAGAMENTO)
    status_pagamento = models.CharField(max_length=20, choices=PAGAMENTO_STATUS, default=AGUARDANDO)
    status = models.CharField(max_length=20, choices=STATUS, default=RECEBIDO)
    observacao = models.TextField(blank=True)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'pedido'
        verbose_name_plural = 'pedidos'
        ordering = ['-criado_em']
        indexes = [models.Index(fields=['status'])]

    def __str__(self):
        return f'Pedido {self.numero}'

    @property
    def numero(self):
        return f'#{self.pk:04d}'

    def pode_cancelar_cliente(self):
        return self.status == self.RECEBIDO


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Produto, on_delete=models.PROTECT, related_name='itens_pedido')
    nome_produto = models.CharField(max_length=120)
    quantidade = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    preco_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    unidade = models.CharField(max_length=10)

    class Meta:
        verbose_name = 'item do pedido'
        verbose_name_plural = 'itens do pedido'

    def __str__(self):
        return f'{self.quantidade} x {self.nome_produto}'

    @property
    def subtotal(self):
        return self.preco_unitario * self.quantidade
