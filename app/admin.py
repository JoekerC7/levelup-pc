from django.contrib import admin

from .models import Categoria, Contato, Pedido, Servico

admin.site.register(Categoria)
admin.site.register(Servico)
admin.site.register(Contato)
admin.site.register(Pedido)
