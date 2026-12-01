from decimal import Decimal

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand

from loja.demo import ADMIN, CATEGORIAS, CLIENTE, CONTEUDOS, PRODUTORES, SENHA
from loja.models import Categoria, ConteudoEducativo, Perfil, Produto, Produtor

User = get_user_model()


class Command(BaseCommand):
    help = 'Cria categorias, conteúdos educativos e as contas de demonstração.'

    def handle(self, *args, **options):
        categorias = {}
        for nome, slug in CATEGORIAS:
            categoria, _ = Categoria.objects.get_or_create(slug=slug, defaults={'nome': nome})
            categorias[slug] = categoria

        for dados in CONTEUDOS:
            ConteudoEducativo.objects.get_or_create(
                titulo=dados['titulo'],
                defaults={
                    'resumo': dados['resumo'],
                    'texto': dados['texto'],
                    'publicado': True,
                },
            )

        self._garantir_cliente()
        for dados in PRODUTORES:
            self._garantir_produtor(dados, categorias)

        admin, criado = User.objects.get_or_create(
            username=ADMIN['usuario'],
            defaults={'email': ADMIN['email'], 'is_staff': True, 'is_superuser': True},
        )
        if criado:
            admin.set_password(ADMIN['senha'])
            admin.save()

        self.stdout.write(self.style.SUCCESS('Dados de demonstração prontos.'))
        self.stdout.write(f"Cliente: {CLIENTE['email']} / {SENHA}")
        for dados in PRODUTORES:
            self.stdout.write(f"Produtor: {dados['email']} / {SENHA}")
        self.stdout.write(f"Admin: {ADMIN['usuario']} / {ADMIN['senha']}")

    def _garantir_cliente(self):
        email = CLIENTE['email']
        usuario = User.objects.filter(username=email).first()
        if usuario is None:
            usuario = User.objects.create_user(
                username=email,
                email=email,
                password=SENHA,
                first_name=CLIENTE['nome'],
            )
        Perfil.objects.get_or_create(
            user=usuario,
            defaults={
                'tipo': 'cliente',
                'telefone': CLIENTE['telefone'],
                'cidade': CLIENTE['cidade'],
                'bairro': CLIENTE['bairro'],
                'endereco': CLIENTE['endereco'],
            },
        )

    def _garantir_produtor(self, dados, categorias):
        email = dados['email']
        usuario = User.objects.filter(username=email).first()
        if usuario is None:
            usuario = User.objects.create_user(
                username=email,
                email=email,
                password=SENHA,
                first_name=dados['nome'],
            )
        Perfil.objects.get_or_create(
            user=usuario,
            defaults={
                'tipo': 'produtor',
                'telefone': dados['telefone'],
                'cidade': dados['cidade'],
                'bairro': dados['bairro'],
                'endereco': dados['endereco'],
            },
        )
        produtor, _ = Produtor.objects.get_or_create(
            user=usuario,
            defaults={
                'nome_propriedade': dados['propriedade'],
                'historia': dados['historia'],
                'cidade': dados['cidade'],
                'bairro': dados['bairro'],
                'endereco': dados['endereco'],
                'latitude': Decimal(dados['latitude']),
                'longitude': Decimal(dados['longitude']),
                'chave_pix': dados['chave_pix'],
                'oferece_entrega': dados['oferece_entrega'],
                'info_entrega': dados['info_entrega'],
                'ativo': True,
            },
        )
        for item in dados['produtos']:
            produto, _ = Produto.objects.get_or_create(
                produtor=produtor,
                nome=item['nome'],
                defaults={
                    'categoria': categorias[item['categoria']],
                    'descricao': item['descricao'],
                    'preco': Decimal(item['preco']),
                    'quantidade': item['quantidade'],
                    'unidade': item['unidade'],
                    'disponivel': True,
                },
            )
