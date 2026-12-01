from decimal import Decimal, InvalidOperation

from django.contrib.auth import authenticate, get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import transaction
from django import forms

from .models import Categoria, Perfil, Produto, Produtor

User = get_user_model()
TIPOS_IMAGEM = {'image/jpeg', 'image/jpg', 'image/png', 'image/webp'}


def validar_telefone(telefone):
    telefone = telefone.strip()
    digitos = ''.join(caractere for caractere in telefone if caractere.isdigit())
    if len(digitos) < 10 or len(digitos) > 13:
        raise forms.ValidationError('Informe o telefone com DDD.')
    return telefone


def validar_imagem(arquivo):
    if not arquivo:
        return arquivo
    tamanho = getattr(arquivo, 'size', 0) or 0
    if tamanho > 5 * 1024 * 1024:
        raise forms.ValidationError('A imagem deve ter no máximo 5 MB.')
    tipo = getattr(arquivo, 'content_type', '') or ''
    if tipo and tipo not in TIPOS_IMAGEM:
        raise forms.ValidationError('Envie uma imagem JPG, PNG ou WebP.')
    return arquivo


class ComEstilo:
    def estilizar(self):
        for campo in self.fields.values():
            widget = campo.widget
            if isinstance(widget, (forms.CheckboxInput, forms.RadioSelect)):
                continue
            if isinstance(widget, forms.FileInput):
                widget.attrs.setdefault('class', 'campo-arquivo')
                continue
            widget.attrs.setdefault('class', 'campo')
            if isinstance(widget, forms.Textarea):
                widget.attrs.setdefault('rows', 4)


class EntrarForm(ComEstilo, forms.Form):
    identificacao = forms.CharField(label='E-mail')
    senha = forms.CharField(label='Senha', widget=forms.PasswordInput)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.estilizar()
        self.usuario = None

    def clean(self):
        dados = super().clean()
        identificacao = (dados.get('identificacao') or '').strip()
        senha = dados.get('senha')
        if identificacao and senha:
            chave = identificacao.lower() if '@' in identificacao else identificacao
            usuario = authenticate(username=chave, password=senha)
            if usuario is None:
                raise forms.ValidationError('E-mail ou senha incorretos.')
            self.usuario = usuario
        return dados


class CadastroForm(ComEstilo, forms.Form):
    nome = forms.CharField(label='Nome completo', max_length=80)
    email = forms.EmailField(label='E-mail')
    senha = forms.CharField(
        label='Senha',
        widget=forms.PasswordInput,
        min_length=8,
        help_text='Mínimo de 8 caracteres.',
    )
    senha2 = forms.CharField(label='Confirmar senha', widget=forms.PasswordInput)
    tipo = forms.ChoiceField(
        label='Como você vai usar o site',
        choices=[('cliente', 'Quero comprar'), ('produtor', 'Sou produtor')],
        widget=forms.RadioSelect,
        initial='cliente',
    )
    telefone = forms.CharField(label='Telefone (WhatsApp)', max_length=20)
    cidade = forms.CharField(label='Cidade', max_length=80)
    bairro = forms.CharField(label='Bairro', max_length=80, required=False)
    endereco = forms.CharField(
        label='Endereço',
        max_length=200,
        help_text='Para quem produz, este é o endereço da retirada. Para quem compra, o endereço da entrega.',
    )
    nome_propriedade = forms.CharField(label='Nome da propriedade', max_length=120, required=False)
    chave_pix = forms.CharField(
        label='Chave Pix',
        max_length=140,
        required=False,
        help_text='CPF, e-mail, telefone ou chave aleatória. O cliente paga direto nela.',
    )
    oferece_entrega = forms.BooleanField(
        label='Posso combinar entrega em casa',
        required=False,
        help_text='Não há entregador da plataforma. A entrega é combinada entre você e o cliente.',
    )
    info_entrega = forms.CharField(
        label='Como a entrega funciona',
        max_length=200,
        required=False,
        help_text='Dias, distância e como a pessoa fala com você.',
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.estilizar()

    def clean_email(self):
        email = self.cleaned_data['email'].strip().lower()
        if len(email) > 150:
            raise forms.ValidationError('Use um e-mail mais curto.')
        if User.objects.filter(username__iexact=email).exists():
            raise forms.ValidationError('Já existe uma conta com este e-mail.')
        return email

    def clean_telefone(self):
        return validar_telefone(self.cleaned_data['telefone'])

    def clean(self):
        dados = super().clean()
        if dados.get('senha') and dados.get('senha2') and dados['senha'] != dados['senha2']:
            self.add_error('senha2', 'As senhas não coincidem.')
        if dados.get('tipo') == 'produtor':
            if not (dados.get('nome_propriedade') or '').strip():
                self.add_error('nome_propriedade', 'Informe o nome da propriedade.')
            if not (dados.get('chave_pix') or '').strip():
                self.add_error('chave_pix', 'Informe a chave Pix para receber direto do cliente.')
            if not (dados.get('endereco') or '').strip():
                self.add_error('endereco', 'Informe o endereço da propriedade para a retirada.')
        if dados.get('senha'):
            usuario = User(
                username=dados.get('email') or '',
                first_name=dados.get('nome') or '',
                email=dados.get('email') or '',
            )
            try:
                validate_password(dados['senha'], usuario)
            except ValidationError as exc:
                self.add_error('senha', exc)
        return dados

    def salvar(self):
        dados = self.cleaned_data
        with transaction.atomic():
            usuario = User.objects.create_user(
                username=dados['email'],
                email=dados['email'],
                password=dados['senha'],
                first_name=dados['nome'].strip(),
            )
            Perfil.objects.create(
                user=usuario,
                tipo=dados['tipo'],
                telefone=dados['telefone'],
                cidade=dados['cidade'].strip(),
                bairro=(dados.get('bairro') or '').strip(),
                endereco=(dados.get('endereco') or '').strip(),
            )
            if dados['tipo'] == 'produtor':
                Produtor.objects.create(
                    user=usuario,
                    nome_propriedade=dados['nome_propriedade'].strip(),
                    cidade=dados['cidade'].strip(),
                    bairro=(dados.get('bairro') or '').strip(),
                    endereco=dados['endereco'].strip(),
                    chave_pix=dados['chave_pix'].strip(),
                    oferece_entrega=bool(dados.get('oferece_entrega')),
                    info_entrega=(dados.get('info_entrega') or '').strip(),
                )
        return usuario


class PerfilClienteForm(ComEstilo, forms.Form):
    nome = forms.CharField(label='Nome completo', max_length=80)
    telefone = forms.CharField(label='Telefone (WhatsApp)', max_length=20)
    cidade = forms.CharField(label='Cidade', max_length=80)
    bairro = forms.CharField(label='Bairro', max_length=80, required=False)
    endereco = forms.CharField(label='Endereço', max_length=200)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.estilizar()

    def clean_telefone(self):
        return validar_telefone(self.cleaned_data['telefone'])


class ProdutorPerfilForm(ComEstilo, forms.Form):
    nome = forms.CharField(label='Seu nome', max_length=80)
    telefone = forms.CharField(label='Telefone (WhatsApp)', max_length=20)
    nome_propriedade = forms.CharField(label='Nome da propriedade', max_length=120)
    historia = forms.CharField(
        label='História da família',
        widget=forms.Textarea,
        required=False,
        help_text='O texto que a comunidade e a escola leem na sua banca. Pode ser a entrevista.',
    )
    cidade = forms.CharField(label='Cidade da propriedade', max_length=80)
    bairro = forms.CharField(label='Bairro', max_length=80, required=False)
    endereco = forms.CharField(label='Endereço da retirada', max_length=200)
    chave_pix = forms.CharField(label='Chave Pix', max_length=140)
    oferece_entrega = forms.BooleanField(label='Combino entrega em casa', required=False)
    info_entrega = forms.CharField(
        label='Como a entrega funciona',
        max_length=200,
        required=False,
        help_text='A entrega é combinada por telefone ou WhatsApp. O site não tem chat nem entregador.',
    )
    latitude = forms.CharField(
        label='Latitude',
        required=False,
        help_text='Opcional. Use o botão abaixo para marcar o lugar da propriedade no mapa.',
    )
    longitude = forms.CharField(label='Longitude', required=False)
    foto = forms.ImageField(
        label='Foto da propriedade',
        required=False,
        widget=forms.FileInput,
    )
    ativo = forms.BooleanField(label='Mostrar minha banca na loja', required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.estilizar()

    def clean_telefone(self):
        return validar_telefone(self.cleaned_data['telefone'])

    def clean_foto(self):
        return validar_imagem(self.cleaned_data.get('foto'))

    def clean_latitude(self):
        return _coordenada(self.cleaned_data.get('latitude'), Decimal('-90'), Decimal('90'), 'Latitude')

    def clean_longitude(self):
        return _coordenada(self.cleaned_data.get('longitude'), Decimal('-180'), Decimal('180'), 'Longitude')

    def clean_chave_pix(self):
        chave = self.cleaned_data['chave_pix'].strip()
        if not chave:
            raise forms.ValidationError('Informe a chave Pix.')
        return chave


def _coordenada(bruto, minimo, maximo, nome):
    texto = (bruto or '').strip().replace(',', '.')
    if not texto:
        return None
    try:
        valor = Decimal(texto)
    except InvalidOperation as exc:
        raise forms.ValidationError(f'{nome} inválida. Exemplo: -22.869000.') from exc
    if valor < minimo or valor > maximo:
        raise forms.ValidationError(f'{nome} fora do intervalo permitido.')
    return valor.quantize(Decimal('0.000001'))


class ProdutoForm(ComEstilo, forms.ModelForm):
    class Meta:
        model = Produto
        fields = ['categoria', 'nome', 'descricao', 'preco', 'quantidade', 'unidade', 'foto', 'disponivel']
        labels = {
            'categoria': 'Categoria',
            'nome': 'Nome',
            'descricao': 'Descrição',
            'preco': 'Preço (R$)',
            'quantidade': 'Quantidade disponível',
            'unidade': 'Unidade de venda',
            'foto': 'Foto',
            'disponivel': 'Visível na loja',
        }
        help_texts = {
            'preco': 'Valor de uma unidade. Ele vai inteiro para você, sem comissão.',
            'quantidade': 'Quantas unidades ainda podem ser pedidas. Ex.: 10 kg, se a unidade for kg.',
        }
        widgets = {
            'descricao': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, produtor, **kwargs):
        self.produtor = produtor
        super().__init__(*args, **kwargs)
        self.fields['categoria'].queryset = Categoria.objects.order_by('nome')
        self.fields['categoria'].empty_label = 'Escolha a categoria'
        self.fields['preco'].widget.attrs.update({'step': '0.01', 'min': '0.01'})
        self.fields['quantidade'].widget.attrs.update({'min': '0'})
        self.estilizar()

    def clean_nome(self):
        nome = self.cleaned_data['nome'].strip()
        consulta = Produto.objects.filter(produtor=self.produtor, nome__iexact=nome)
        if self.instance.pk:
            consulta = consulta.exclude(pk=self.instance.pk)
        if consulta.exists():
            raise forms.ValidationError('Você já tem um produto com este nome.')
        return nome

    def clean_preco(self):
        preco = self.cleaned_data['preco']
        if preco <= 0:
            raise forms.ValidationError('O preço precisa ser maior que zero.')
        return preco

    def clean_foto(self):
        return validar_imagem(self.cleaned_data.get('foto'))


class AtualizarPedidoForm(ComEstilo, forms.Form):
    status = forms.ChoiceField(label='Situação do pedido')
    status_pagamento = forms.ChoiceField(label='Pagamento recebido')

    def __init__(self, *args, pedido, **kwargs):
        super().__init__(*args, **kwargs)
        permitidos = PedidoStatusPermitidos(pedido)
        self.fields['status'].choices = permitidos
        self.fields['status_pagamento'].choices = pedido_pagamento_choices()
        self.estilizar()


def PedidoStatusPermitidos(pedido):
    from .models import Pedido
    liberados = Pedido.TRANSICOES.get(pedido.status, set())
    return [opcao for opcao in Pedido.STATUS if opcao[0] in liberados]


def pedido_pagamento_choices():
    from .models import Pedido
    return Pedido.PAGAMENTO_STATUS
