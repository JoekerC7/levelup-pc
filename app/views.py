from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.contrib.messages.views import SuccessMessageMixin
from django.db.models import Count, Max, Min, ProtectedError, Q, Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_POST

from . import integracoes
from .forms import FormCadastro, FormContato, FormIntegrante, FormPerfil, FormServico
from .models import Categoria, Contato, Pedido, Servico

SECOES = [
    ("Minha conta", "Editar Perfil", "Seus dados e a troca de senha.", "perfil", "Abrir perfil"),
    ("Mensagens", "Contatos", "Mensagens enviadas pelo formulário de contato.", "contatos", "Ver contatos"),
    ("Catálogo", "Serviços", "Produtos e serviços da loja, com filtros e estatísticas.", "servicos", "Ver serviços"),
    ("Equipe", "Equipe", "Integrantes que aparecem na página Quem Somos.", "equipe", "Ver equipe"),
    ("Compras", "Meus Pedidos", "O que você já comprou na loja.", "pedidos", "Ver pedidos"),
    ("Números", "Relatórios", "Gráficos e totais do catálogo.", "relatorios", "Ver relatórios"),
]

FAIXAS = {
    "ate-500": ("Até R$ 500", {"preco__lte": 500}),
    "500-1000": ("R$ 500 - R$ 1.000", {"preco__gte": 500, "preco__lte": 1000}),
    "acima-1000": ("Acima de R$ 1.000", {"preco__gt": 1000}),
}

ORDENS = {
    "menor-preco": ("Menor preço", "preco"),
    "maior-preco": ("Maior preço", "-preco"),
    "nome": ("Nome", "nome"),
}


def _integrantes(request):
    try:
        return integracoes.listar_integrantes()
    except integracoes.SupabaseErro as erro:
        messages.error(request, str(erro))
        return []


def index(request):
    return render(request, "index.html")


def quem_somos(request):
    return render(request, "quem-somos.html", {"integrantes": _integrantes(request)})


def produtos(request):
    contexto = {
        "servicos": Servico.objects.filter(ativo=True),
        "externos": integracoes.listar_produtos_externos(),
    }
    return render(request, "produtos.html", contexto)


@login_required
@require_POST
def comprar(request, id_servico):
    servico = get_object_or_404(Servico, id=id_servico, ativo=True)
    Pedido.objects.create(usuario=request.user, servico=servico, preco=servico.preco)
    return redirect("pedidos")


def contato(request):
    form = FormContato(request.POST or None)
    if form.is_valid():
        form.save()
        messages.success(request, "Mensagem enviada. Obrigado pelo contato.")
        return redirect("contato")
    return render(request, "contato.html", {"form": form})


class Login(LoginView):
    template_name = "login.html"
    redirect_authenticated_user = True

    def get_success_url(self):
        if self.request.user.is_staff:
            return reverse("admin:index")
        return self.get_redirect_url() or reverse("dashboard")


def cadastro(request):
    form = FormCadastro(request.POST or None)
    if form.is_valid():
        login(request, form.save())
        return redirect("dashboard")
    return render(request, "cadastro.html", {"form": form})


@login_required
def dashboard(request):
    return render(request, "dashboard.html", {"secoes": SECOES})


@login_required
def perfil(request):
    form = FormPerfil(request.POST or None, instance=request.user)
    if form.is_valid():
        form.save()
        messages.success(request, "Perfil atualizado com sucesso.")
        return redirect("perfil")
    return render(request, "perfil.html", {"form": form})


class AlterarSenha(LoginRequiredMixin, SuccessMessageMixin, PasswordChangeView):
    template_name = "alterar-senha.html"
    success_url = reverse_lazy("perfil")
    success_message = "Senha alterada com sucesso."


@login_required
def contatos(request):
    return render(request, "contatos.html", {"contatos": Contato.objects.order_by("-id")})


@login_required
@require_POST
def excluir_contato(request, id_contato):
    get_object_or_404(Contato, id=id_contato).delete()
    return redirect("contatos")


@login_required
def servicos(request):
    busca = request.GET.get("q", "").strip()
    categoria = request.GET.get("categoria", "")
    faixa = request.GET.get("faixa", "")
    ordem = request.GET.get("ordem", "")

    lista = Servico.objects.select_related("categoria")
    if busca:
        lista = lista.filter(nome__icontains=busca)
    if categoria.isdigit():
        lista = lista.filter(categoria_id=categoria)
    if faixa in FAIXAS:
        lista = lista.filter(**FAIXAS[faixa][1])
    lista = lista.order_by(ORDENS[ordem][1] if ordem in ORDENS else "nome")

    estatisticas = Servico.objects.aggregate(
        total=Count("id"),
        menor=Min("preco"),
        maior=Max("preco"),
        ativos=Count("id", filter=Q(ativo=True)),
    )
    contexto = {
        "servicos": lista,
        "estatisticas": estatisticas,
        "categorias": Categoria.objects.all(),
        "faixas": FAIXAS,
        "ordens": ORDENS,
        "busca": busca,
        "categoria": categoria,
        "faixa": faixa,
        "ordem": ordem,
    }
    return render(request, "servicos.html", contexto)


@login_required
def servico_form(request, id_servico=None):
    servico = get_object_or_404(Servico, id=id_servico) if id_servico else None
    form = FormServico(request.POST or None, request.FILES or None, instance=servico)
    if form.is_valid():
        form.save()
        return redirect("servicos")
    return render(request, "form-servico.html", {"form": form, "servico": servico})


@login_required
@require_POST
def excluir_servico(request, id_servico):
    servico = get_object_or_404(Servico, id=id_servico)
    try:
        servico.delete()
    except ProtectedError:
        messages.error(request, "Este serviço possui pedidos e não pode ser excluído.")
    return redirect("servicos")


@login_required
def equipe(request):
    return render(request, "equipe.html", {"integrantes": _integrantes(request)})


@login_required
def integrante_form(request, id_integrante=None):
    try:
        integrante = integracoes.obter_integrante(id_integrante) if id_integrante else None
        if id_integrante and integrante is None:
            raise Http404
        form = FormIntegrante(request.POST or None, initial=integrante)
        if form.is_valid():
            if integrante:
                integracoes.atualizar_integrante(id_integrante, form.cleaned_data)
            else:
                integracoes.criar_integrante(form.cleaned_data)
            return redirect("equipe")
    except integracoes.SupabaseErro as erro:
        messages.error(request, str(erro))
        return redirect("equipe")
    return render(request, "form-integrante.html", {"form": form, "integrante": integrante})


@login_required
@require_POST
def excluir_integrante(request, id_integrante):
    try:
        integracoes.excluir_integrante(id_integrante)
    except integracoes.SupabaseErro as erro:
        messages.error(request, str(erro))
    return redirect("equipe")


@login_required
def pedidos(request):
    lista = Pedido.objects.filter(usuario=request.user).select_related("servico")
    total = lista.aggregate(total=Sum("preco"))["total"] or 0
    return render(request, "pedidos.html", {"pedidos": lista, "total": total})


@login_required
def relatorios(request):
    totais = Servico.objects.aggregate(total=Count("id"), ativos=Count("id", filter=Q(ativo=True)))
    por_categoria = (
        Servico.objects.values("categoria__nome")
        .annotate(quantidade=Count("id"))
        .order_by("categoria__nome")
    )
    grafico = {
        "categorias": [item["categoria__nome"] or "Sem categoria" for item in por_categoria],
        "quantidades": [item["quantidade"] for item in por_categoria],
        "situacao": [totais["ativos"], totais["total"] - totais["ativos"]],
    }
    return render(request, "relatorios.html", {"totais": totais, "grafico": grafico})
