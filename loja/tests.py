from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.sessions.middleware import SessionMiddleware
from django.test import RequestFactory, TestCase
from django.urls import reverse

from loja.localizacao import haversine, selecionar_produtores
from loja.models import Categoria, ItemPedido, Pedido, Perfil, Produto, Produtor
from loja.pedidos import ErroPedido, criar_pedidos

User = get_user_model()


class LojaTests(TestCase):
    def setUp(self):
        self.categoria, _ = Categoria.objects.get_or_create(
            slug='hortalicas',
            defaults={'nome': 'Hortaliças'},
        )
        self.cliente = User.objects.create_user(
            username='cliente@teste.local',
            email='cliente@teste.local',
            password='CampoTeste123',
            first_name='Cliente Teste',
        )
        Perfil.objects.create(
            user=self.cliente,
            tipo='cliente',
            telefone='19999990000',
            cidade='Campinas',
            endereco='Rua das Flores, 10',
        )
        self.produtor_user = User.objects.create_user(
            username='maria@teste.local',
            email='maria@teste.local',
            password='CampoTeste123',
            first_name='Maria',
        )
        Perfil.objects.create(
            user=self.produtor_user,
            tipo='produtor',
            telefone='19988880000',
            cidade='Campinas',
            endereco='Estrada 1',
        )
        self.produtor = Produtor.objects.create(
            user=self.produtor_user,
            nome_propriedade='Sítio Teste',
            cidade='Campinas',
            endereco='Estrada 1',
            chave_pix='maria@teste.local',
            oferece_entrega=True,
            latitude=Decimal('-22.869000'),
            longitude=Decimal('-46.963000'),
        )
        self.produto = Produto.objects.create(
            produtor=self.produtor,
            categoria=self.categoria,
            nome='Alface',
            descricao='Maço',
            preco=Decimal('3.50'),
            quantidade=5,
            unidade='maco',
        )
        self.outro_user = User.objects.create_user(
            username='joao@teste.local',
            password='CampoTeste123',
            first_name='João',
        )
        Perfil.objects.create(
            user=self.outro_user,
            tipo='produtor',
            telefone='19977770000',
            cidade='Valinhos',
            endereco='Estrada 2',
        )
        self.outro = Produtor.objects.create(
            user=self.outro_user,
            nome_propriedade='Chácara Teste',
            cidade='Valinhos',
            endereco='Estrada 2',
            chave_pix='joao@teste.local',
            oferece_entrega=False,
            latitude=Decimal('-22.970600'),
            longitude=Decimal('-46.995800'),
        )

    def _carrinho(self, quantidade=2):
        self.client.force_login(self.cliente)
        sessao = self.client.session
        sessao['carrinho'] = {str(self.produto.pk): quantidade}
        sessao.save()

    def test_checkout_pix_reserva_estoque_e_guarda_preco(self):
        self._carrinho(2)
        resposta = self.client.post(reverse('checkout'), {
            f'recebimento_{self.produtor.pk}': 'retirada',
            f'pagamento_{self.produtor.pk}': 'pix',
        })
        self.assertRedirects(resposta, reverse('confirmacao'))
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.quantidade, 3)
        pedido = Pedido.objects.get()
        self.assertEqual(pedido.forma_pagamento, 'pix')
        self.assertEqual(pedido.total, Decimal('7.00'))
        self.produto.preco = Decimal('99.00')
        self.produto.save()
        item = ItemPedido.objects.get()
        self.assertEqual(item.preco_unitario, Decimal('3.50'))
        pagina = self.client.get(reverse('confirmacao'))
        self.assertContains(pagina, 'maria@teste.local')
        self.assertContains(pagina, 'Pix')

    def test_dinheiro_e_sem_cartao(self):
        self._carrinho(1)
        pagina = self.client.get(reverse('checkout'))
        self.assertContains(pagina, 'Pix')
        self.assertContains(pagina, 'Dinheiro')
        self.assertNotContains(pagina, 'cartão')
        self.client.post(reverse('checkout'), {
            f'recebimento_{self.produtor.pk}': 'retirada',
            f'pagamento_{self.produtor.pk}': 'dinheiro',
        })
        self.assertEqual(Pedido.objects.get().forma_pagamento, 'dinheiro')

    def test_entrega_recusada_quando_produtor_nao_oferece(self):
        produto = Produto.objects.create(
            produtor=self.outro,
            categoria=self.categoria,
            nome='Laranja',
            descricao='Kg',
            preco=Decimal('4.00'),
            quantidade=8,
            unidade='kg',
        )
        self.client.force_login(self.cliente)
        sessao = self.client.session
        sessao['carrinho'] = {str(produto.pk): 1}
        sessao.save()
        resposta = self.client.post(reverse('checkout'), {
            f'recebimento_{self.outro.pk}': 'entrega',
            f'pagamento_{self.outro.pk}': 'pix',
            f'endereco_{self.outro.pk}': 'Rua 9',
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(Pedido.objects.count(), 0)
        produto.refresh_from_db()
        self.assertEqual(produto.quantidade, 8)
        self.assertNotContains(resposta, 'value="entrega"')

    def test_cancelar_devolve_estoque_uma_vez(self):
        self._carrinho(2)
        self.client.post(reverse('checkout'), {
            f'recebimento_{self.produtor.pk}': 'retirada',
            f'pagamento_{self.produtor.pk}': 'pix',
        })
        pedido = Pedido.objects.get()
        self.client.post(reverse('cancelar_pedido', args=[pedido.pk]))
        self.client.post(reverse('cancelar_pedido', args=[pedido.pk]))
        self.produto.refresh_from_db()
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'cancelado')
        self.assertEqual(self.produto.quantidade, 5)

    def test_produtor_confirma_pagamento_e_outro_nao_ve_o_pedido(self):
        self._carrinho(1)
        self.client.post(reverse('checkout'), {
            f'recebimento_{self.produtor.pk}': 'retirada',
            f'pagamento_{self.produtor.pk}': 'pix',
        })
        pedido = Pedido.objects.get()
        self.client.force_login(self.outro_user)
        self.assertEqual(self.client.get(reverse('painel_pedido', args=[pedido.pk])).status_code, 404)
        self.client.force_login(self.produtor_user)
        resposta = self.client.post(reverse('painel_pedido', args=[pedido.pk]), {
            'status': 'confirmado',
            'status_pagamento': 'pago',
        })
        self.assertRedirects(resposta, reverse('painel_pedido', args=[pedido.pk]))
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, 'confirmado')
        self.assertEqual(pedido.status_pagamento, 'pago')

    def test_cliente_nao_entra_no_painel_e_anonimo_vai_para_o_login(self):
        self.client.force_login(self.cliente)
        self.assertRedirects(self.client.get(reverse('painel')), reverse('inicio'))
        self.client.logout()
        self.assertRedirects(
            self.client.get(reverse('painel')),
            f"{reverse('entrar')}?next={reverse('painel')}",
        )

    def test_produtor_nao_compra_da_propria_banca(self):
        self.client.force_login(self.produtor_user)
        sessao = self.client.session
        sessao['carrinho'] = {str(self.produto.pk): 1}
        sessao.save()
        resposta = self.client.post(reverse('checkout'), {})
        self.assertRedirects(resposta, reverse('produtos'))
        self.assertEqual(Pedido.objects.count(), 0)
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.quantidade, 5)

    def test_estoque_insuficiente_nao_grava_pedido(self):
        with self.assertRaises(ErroPedido):
            criar_pedidos(self.cliente, [{
                'produtor': self.produtor,
                'itens': [{'produto': self.produto, 'quantidade': 9}],
                'recebimento': 'retirada',
                'pagamento': 'pix',
                'endereco': '',
                'observacao': '',
            }])
        self.assertEqual(Pedido.objects.count(), 0)
        self.produto.refresh_from_db()
        self.assertEqual(self.produto.quantidade, 5)

    def test_cadastro_de_cliente_e_produtor_sem_pix(self):
        resposta = self.client.post(reverse('cadastrar'), {
            'nome': 'Nova Pessoa',
            'email': 'nova@teste.local',
            'senha': 'CampoTeste123',
            'senha2': 'CampoTeste123',
            'tipo': 'cliente',
            'telefone': '19911112222',
            'cidade': 'Campinas',
            'bairro': 'Centro',
            'endereco': 'Rua Nova, 1',
        })
        self.assertRedirects(resposta, reverse('inicio'))
        self.assertTrue(User.objects.filter(username='nova@teste.local').exists())
        self.client.logout()
        resposta = self.client.post(reverse('cadastrar'), {
            'nome': 'Sem Pix',
            'email': 'sempix@teste.local',
            'senha': 'CampoTeste123',
            'senha2': 'CampoTeste123',
            'tipo': 'produtor',
            'telefone': '19911113333',
            'cidade': 'Campinas',
            'endereco': 'Estrada 9',
            'nome_propriedade': 'Sítio Sem Pix',
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertFalse(User.objects.filter(username='sempix@teste.local').exists())

    def test_filtro_por_cidade_e_por_raio(self):
        fabrica = RequestFactory()
        pedido = fabrica.get('/')
        SessionMiddleware(lambda req: None).process_request(pedido)
        pedido.session['cidade'] = 'Valinhos'
        selecionados, modo, dentro = selecionar_produtores(pedido)
        self.assertEqual(modo, 'cidade')
        self.assertTrue(dentro)
        self.assertEqual([item.cidade for item in selecionados], ['Valinhos'])

        pedido.session.pop('cidade')
        pedido.session['lat'] = -22.869
        pedido.session['lng'] = -46.963
        selecionados, modo, dentro = selecionar_produtores(pedido)
        self.assertEqual(modo, 'geo')
        self.assertTrue(dentro)
        self.assertIn(self.produtor, selecionados)

        pedido.session['lat'] = 0
        pedido.session['lng'] = 0
        _, modo, dentro = selecionar_produtores(pedido)
        self.assertEqual(modo, 'geo')
        self.assertFalse(dentro)
        self.assertAlmostEqual(haversine(1, 1, 1, 1), 0, places=4)
