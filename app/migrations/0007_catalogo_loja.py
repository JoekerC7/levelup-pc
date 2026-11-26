from django.db import migrations

CATEGORIAS = ["Periféricos", "Peças", "Montagem", "Manutenção"]

ITENS = [
    ("Teclado Mecânico RGB", "Switches mecânicos, iluminação RGB e teclado numérico completo.", "349.90", "Periféricos", "teclado-mecanico.png", True),
    ("Mouse Gamer Sem Fio", "Sensor de alta precisão, botões programáveis e conexão sem fio.", "399.90", "Periféricos", "mouse-gamer.png", True),
    ("Headset Gamer", "Som estéreo, microfone removível e almofadas macias para sessões longas.", "279.90", "Periféricos", "headset-gamer.png", True),
    ("Mousepad Gamer RGB", "Superfície de tecido com borda iluminada em tamanho médio.", "89.90", "Periféricos", "mousepad-rgb.png", True),
    ("SSD NVMe 1 TB", "SSD M.2 PCIe 4.0 de 1 TB para o sistema e para os jogos.", "389.90", "Peças", "ssd-nvme-1tb.png", True),
    ("Memória RAM DDR5 RGB", "Memória DDR5 com dissipador branco e iluminação RGB.", "459.90", "Peças", "memoria-ddr5.png", True),
    ("Placa de Vídeo RTX 5090", "Placa de vídeo de topo de linha com 32 GB de memória.", "24999.90", "Peças", "placa-de-video.png", True),
    ("Fonte 850 W", "Fonte de 850 W com display de potência e ventilação silenciosa.", "1299.90", "Peças", "fonte-850w.png", True),
    ("Montagem de PC Gamer", "Montamos o PC com as peças que você escolher e testamos tudo antes da entrega.", "250.00", "Montagem", "montagem-pc.png", True),
    ("Upgrade de Peças", "Troca de memória, SSD, placa de vídeo ou fonte, com teste após a instalação.", "120.00", "Montagem", "upgrade-pecas.png", True),
    ("Limpeza e Manutenção", "Limpeza interna, troca de pasta térmica e revisão das ventoinhas.", "150.00", "Manutenção", "limpeza-manutencao.png", True),
    ("Formatação com Jogos", "Instalação do Windows, dos drivers e dos jogos que você usa.", "99.90", "Manutenção", "formatacao.png", False),
]


def montar_catalogo(apps, schema_editor):
    Pedido = apps.get_model("app", "Pedido")
    Servico = apps.get_model("app", "Servico")
    Categoria = apps.get_model("app", "Categoria")

    Pedido.objects.all().delete()
    Servico.objects.all().delete()
    Categoria.objects.all().delete()

    categorias = {nome: Categoria.objects.create(nome=nome) for nome in CATEGORIAS}
    for nome, descricao, preco, categoria, imagem, ativo in ITENS:
        Servico.objects.create(
            nome=nome,
            descricao=descricao,
            preco=preco,
            categoria=categorias[categoria],
            imagem=f"servicos/{imagem}",
            ativo=ativo,
        )


class Migration(migrations.Migration):
    dependencies = [
        ("app", "0006_opcoes_servico"),
    ]

    operations = [
        migrations.RunPython(montar_catalogo, migrations.RunPython.noop),
    ]
