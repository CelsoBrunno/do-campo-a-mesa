from django.db import migrations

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


def criar(apps, schema_editor):
    Categoria = apps.get_model('loja', 'Categoria')
    for nome, slug in CATEGORIAS:
        Categoria.objects.get_or_create(slug=slug, defaults={'nome': nome})


def remover(apps, schema_editor):
    Categoria = apps.get_model('loja', 'Categoria')
    Categoria.objects.filter(slug__in=[slug for _, slug in CATEGORIAS]).delete()


class Migration(migrations.Migration):
    dependencies = [
        ('loja', '0001_initial'),
    ]

    operations = [
        migrations.RunPython(criar, remover),
    ]
