from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("quem-somos/", views.quem_somos, name="quem_somos"),
    path("produtos/", views.produtos, name="produtos"),
    path("comprar/<int:id_servico>/", views.comprar, name="comprar"),
    path("contato/", views.contato, name="contato"),
    path("entrar/", views.Login.as_view(), name="login"),
    path("sair/", auth_views.LogoutView.as_view(), name="logout"),
    path("cadastro/", views.cadastro, name="cadastro"),
    path("senha/esqueci/", auth_views.PasswordResetView.as_view(), name="password_reset"),
    path("senha/esqueci/enviado/", auth_views.PasswordResetDoneView.as_view(), name="password_reset_done"),
    path("senha/redefinir/<uidb64>/<token>/", auth_views.PasswordResetConfirmView.as_view(), name="password_reset_confirm"),
    path("senha/redefinir/concluido/", auth_views.PasswordResetCompleteView.as_view(), name="password_reset_complete"),
    path("dashboard/", views.dashboard, name="dashboard"),
    path("perfil/", views.perfil, name="perfil"),
    path("perfil/senha/", views.AlterarSenha.as_view(), name="alterar_senha"),
    path("contatos/", views.contatos, name="contatos"),
    path("contatos/<int:id_contato>/excluir/", views.excluir_contato, name="excluir_contato"),
    path("servicos/", views.servicos, name="servicos"),
    path("servicos/novo/", views.servico_form, name="novo_servico"),
    path("servicos/<int:id_servico>/editar/", views.servico_form, name="editar_servico"),
    path("servicos/<int:id_servico>/excluir/", views.excluir_servico, name="excluir_servico"),
    path("equipe/", views.equipe, name="equipe"),
    path("equipe/novo/", views.integrante_form, name="novo_integrante"),
    path("equipe/<int:id_integrante>/editar/", views.integrante_form, name="editar_integrante"),
    path("equipe/<int:id_integrante>/excluir/", views.excluir_integrante, name="excluir_integrante"),
    path("pedidos/", views.pedidos, name="pedidos"),
    path("relatorios/", views.relatorios, name="relatorios"),
]
