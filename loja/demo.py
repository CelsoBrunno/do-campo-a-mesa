"""Conteúdo inicial de demonstração. As famílias reais entram pelo cadastro."""

SENHA = 'campo123'

ADMIN = {
    'usuario': 'admin',
    'email': 'admin@campoamesa.local',
    'senha': 'admin123',
}

CATEGORIAS = [
    ('Hortaliças', 'hortalicas'),
    ('Frutas', 'frutas'),
    ('Laticínios', 'laticinios'),
    ('Ovos', 'ovos'),
    ('Mel e doces', 'mel-e-doces'),
    ('Padaria caseira', 'padaria-caseira'),
    ('Grãos', 'graos'),
    ('Outros', 'outros'),
]

CLIENTE = {
    'nome': 'Lúcia Fernandes',
    'email': 'lucia@campoamesa.local',
    'telefone': '19988882000',
    'cidade': 'Campinas',
    'bairro': 'Centro',
    'endereco': 'Rua das Flores, 120',
}

PRODUTORES = [
    {
        'nome': 'Maria Aparecida dos Santos',
        'email': 'maria@campoamesa.local',
        'telefone': '19988881001',
        'propriedade': 'Sítio Santa Maria',
        'cidade': 'Campinas',
        'bairro': 'Joaquim Egídio',
        'endereco': 'Estrada Municipal do Jaguari, km 3',
        'latitude': '-22.869000',
        'longitude': '-46.963000',
        'chave_pix': 'maria@campoamesa.local',
        'oferece_entrega': True,
        'info_entrega': 'Entrega combinada pelo WhatsApp, até 15 km, às terças e sábados.',
        'cor': '#2f6b3c',
        'historia': (
            'A família da Maria planta hortaliças em Joaquim Egídio há três gerações. '
            'Ela conta que a maior parte da colheita ainda sai nas mãos de um atravessador, '
            'que define o preço na hora e deixa pouco para quem plantou, irrigou e colheu. '
            'Na feira, quando chove, a alface volta para casa e se perde.\n\n'
            'Com a banca no Do Campo a Mesa, a Maria avisa o que está maduro. A escola e a '
            'vizinhança reservam, e o que sai da horta já tem destino. O pagamento cai no Pix '
            'dela ou é recebido em mãos, na retirada ou na entrega que ela mesma combina.'
        ),
        'produtos': [
            {
                'nome': 'Alface crespa',
                'categoria': 'hortalicas',
                'descricao': 'Maço colhido no dia, lavado só na água da propriedade.',
                'preco': '3.50',
                'quantidade': 40,
                'unidade': 'maco',
                'cor': '#3f7d4e',
            },
            {
                'nome': 'Tomate italiano',
                'categoria': 'hortalicas',
                'descricao': 'Tomate de horta, maduro, bom para molho e salada.',
                'preco': '7.00',
                'quantidade': 25,
                'unidade': 'kg',
                'cor': '#b84a32',
            },
            {
                'nome': 'Cenoura',
                'categoria': 'hortalicas',
                'descricao': 'Cenoura lavada, com talo curto, da última colheita.',
                'preco': '4.00',
                'quantidade': 30,
                'unidade': 'kg',
                'cor': '#d98a2b',
            },
            {
                'nome': 'Ovos caipira',
                'categoria': 'ovos',
                'descricao': 'Dúzia de ovos das galinhas soltas no terreiro.',
                'preco': '18.00',
                'quantidade': 20,
                'unidade': 'duzia',
                'cor': '#c4a035',
            },
        ],
    },
    {
        'nome': 'João Batista Oliveira',
        'email': 'joao@campoamesa.local',
        'telefone': '19988881002',
        'propriedade': 'Chácara Boa Vista',
        'cidade': 'Valinhos',
        'bairro': 'Macuco',
        'endereco': 'Estrada do Macuco, 450',
        'latitude': '-22.970600',
        'longitude': '-46.995800',
        'chave_pix': 'joao@campoamesa.local',
        'oferece_entrega': True,
        'info_entrega': 'O João combina a entrega pelo WhatsApp no fim da tarde, sem motoboy.',
        'cor': '#6b4a32',
        'historia': (
            'O João cuida de um pomar pequeno em Valinhos com a esposa e o filho mais velho. '
            'A banana e a laranja amadurecem juntas e, sem pedido combinado, uma parte se perde no pé. '
            'Ele quer vender para quem mora perto, com o nome da chácara no produto, e não para um '
            'galpão que mistura fruta de vários lugares.\n\n'
            'A entrega, quando acontece, é ele mesmo que combina. Não existe equipe de entrega '
            'da plataforma: o combinado é direto entre a família e quem comprou.'
        ),
        'produtos': [
            {
                'nome': 'Banana prata',
                'categoria': 'frutas',
                'descricao': 'Penca madura, cortada no dia do pedido.',
                'preco': '5.50',
                'quantidade': 50,
                'unidade': 'kg',
                'cor': '#e0b000',
            },
            {
                'nome': 'Laranja lima',
                'categoria': 'frutas',
                'descricao': 'Laranja doce do pomar, boa para suco.',
                'preco': '4.00',
                'quantidade': 40,
                'unidade': 'kg',
                'cor': '#e07a20',
            },
            {
                'nome': 'Mamão formosa',
                'categoria': 'frutas',
                'descricao': 'Mamão no ponto, unidade com cerca de 1,5 kg.',
                'preco': '8.00',
                'quantidade': 15,
                'unidade': 'un',
                'cor': '#d98a2b',
            },
            {
                'nome': 'Mel silvestre',
                'categoria': 'mel-e-doces',
                'descricao': 'Pote de 300 g, das caixas de abelha da chácara.',
                'preco': '28.00',
                'quantidade': 12,
                'unidade': 'pote',
                'cor': '#c46b3a',
            },
        ],
    },
    {
        'nome': 'Ana Lúcia Ribeiro',
        'email': 'ana@campoamesa.local',
        'telefone': '19988881003',
        'propriedade': 'Rancho da Ana',
        'cidade': 'Indaiatuba',
        'bairro': 'Helvétia',
        'endereco': 'Estrada Municipal de Helvétia, km 8',
        'latitude': '-23.081000',
        'longitude': '-47.180000',
        'chave_pix': 'ana@campoamesa.local',
        'oferece_entrega': False,
        'info_entrega': '',
        'cor': '#8a623e',
        'historia': (
            'A Ana faz queijo e doce com o leite das vacas da família, em Indaiatuba. '
            'O processo é caseiro e a quantidade é curta, então ela não promete entrega: '
            'quem pede retira na propriedade, vê o pasto e leva na hora.\n\n'
            'Ela entrou no site para a comunidade escolar conhecer quem faz o alimento, '
            'não só o preço da prateleira. O valor do queijo fica inteiro com ela. '
            'Não há atravessador e não há taxa da plataforma.'
        ),
        'produtos': [
            {
                'nome': 'Queijo minas',
                'categoria': 'laticinios',
                'descricao': 'Peça fresca de cerca de 500 g, feita na semana.',
                'preco': '32.00',
                'quantidade': 10,
                'unidade': 'un',
                'cor': '#f0e2c0',
                'texto': '#3e2a1e',
            },
            {
                'nome': 'Iogurte natural',
                'categoria': 'laticinios',
                'descricao': 'Pote de 500 ml, sem corante, leite do próprio rancho.',
                'preco': '8.00',
                'quantidade': 18,
                'unidade': 'un',
                'cor': '#f7f1e4',
                'texto': '#3e2a1e',
            },
            {
                'nome': 'Bolo de milho',
                'categoria': 'padaria-caseira',
                'descricao': 'Bolo de forma, milho verde da horta, assado no dia.',
                'preco': '22.00',
                'quantidade': 6,
                'unidade': 'un',
                'cor': '#e2b15a',
                'texto': '#3e2a1e',
            },
            {
                'nome': 'Doce de leite',
                'categoria': 'mel-e-doces',
                'descricao': 'Pote de 250 g, receita da avó da Ana.',
                'preco': '16.00',
                'quantidade': 14,
                'unidade': 'pote',
                'cor': '#a86b45',
            },
        ],
    },
]

CONTEUDOS = [
    {
        'titulo': 'Circuito curto: o alimento que não atravessa o país',
        'resumo': 'Comprar de quem produz perto reduz perda, transporte e a distância entre o campo e a mesa.',
        'texto': (
            'Circuito curto é quando o alimento passa por poucas mãos, ou por nenhuma, '
            'entre a colheita e o prato. A feira é um circuito curto. O atravessador que '
            'leva a verdura para um galpão em outra cidade, não.\n\n'
            'No caminho longo, a alface viaja, espera e estraga. O produtor colhe mais do que '
            'vende porque não sabe o que a cidade vai querer naquela semana. Quem compra paga '
            'o frete, a perda e a margem de cada parada, e mesmo assim não sabe o nome de quem plantou.\n\n'
            'No Do Campo a Mesa o pedido nasce da quantidade que ainda está no chão ou no pomar. '
            'A retirada é na propriedade, ou a entrega é combinada com a própria família, por perto. '
            'Menos estrada, menos desperdício, e o bairro passa a conhecer o sítio da região.'
        ),
    },
    {
        'titulo': 'Sem atravessador: para onde vai o dinheiro',
        'resumo': 'O preço anunciado é o preço de quem produz. A plataforma não fica com comissão.',
        'texto': (
            'Na cadeia comum, o produtor entrega a caixa e recebe um valor definido por quem '
            'revende. O risco do clima, da praga e do dia de feira fraco continua com a família. '
            'O preço na gôndola, lá na frente, cabe em outro bolso.\n\n'
            'Aqui o modelo é outro. O produtor cadastra o preço da unidade — o quilograma, o maço, '
            'a dúzia, o pote. O cliente paga esse valor direto, por Pix ou em dinheiro, na retirada '
            'ou quando a entrega combinada acontece. O site não processa o pagamento e não desconta taxa.\n\n'
            'Por isso o painel do produtor é simples de propósito: estoque, pedidos e o que já entrou. '
            'A conta fecha na propriedade, não numa operadora. Cartão fica para uma etapa futura, '
            'se a família quiser. No começo, Pix e dinheiro bastam e não exigem maquininha.'
        ),
    },
    {
        'titulo': 'A escola no caminho entre o campo e a mesa',
        'resumo': 'A comunidade escolar é público do projeto: comer perto, saber a origem e contar a história de quem planta.',
        'texto': (
            'O projeto não é só uma vitrine. A pergunta que ele carrega é como uma ferramenta digital '
            'simples devolve autonomia a quem produz e, ao mesmo tempo, liga a escola a um alimento '
            'com nome e endereço.\n\n'
            'Dá para usar a plataforma na sala de várias formas. Entrevistar uma família e reescrever '
            'a história que aparece na banca. Comparar o preço do atravessador com o preço direto. '
            'Mapear os sítios do município e discutir o que é comida de perto. Calcular a perda de uma '
            'feira chuvosa quando não existe pedido combinado.\n\n'
            'As histórias e os produtos que vêm na instalação são de demonstração, de sítios fictícios '
            'em Campinas, Valinhos e Indaiatuba. A família de verdade entra em “Criar conta”, escolhe '
            '“Sou produtor” e substitui o texto pela entrevista dela. O conteúdo educativo pode ser '
            'editado pela equipe da escola na área de administração.'
        ),
    },
]


def contas_tela():
    contas = [{
        'papel': 'Cliente',
        'acesso': CLIENTE['email'],
        'senha': SENHA,
        'detalhe': CLIENTE['cidade'],
    }]
    for produtor in PRODUTORES:
        detalhe = produtor['cidade']
        if not produtor['oferece_entrega']:
            detalhe += ' · só retirada'
        contas.append({
            'papel': produtor['propriedade'],
            'acesso': produtor['email'],
            'senha': SENHA,
            'detalhe': detalhe,
        })
    return contas
