from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("app", "0005_categorias_iniciais"),
    ]

    operations = [
        migrations.AlterModelOptions(
            name="servico",
            options={"verbose_name": "serviço", "verbose_name_plural": "serviços"},
        ),
    ]
