from django.db import migrations

CATEGORIAS = ["Desenvolvimento", "Design", "Full Stack", "Aprimoramento Web"]


def criar_categorias(apps, schema_editor):
    Categoria = apps.get_model("app", "Categoria")
    for nome in CATEGORIAS:
        Categoria.objects.get_or_create(nome=nome)


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0004_categoria_pedido_servico_categoria"),
    ]

    operations = [
        migrations.RunPython(criar_categorias, migrations.RunPython.noop),
    ]
