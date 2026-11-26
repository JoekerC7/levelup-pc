import requests
from django.conf import settings
from django.core.cache import cache

TABELA_EQUIPE = "integrantes"
API_PRODUTOS = "https://fakestoreapi.com/products/category/electronics"


class SupabaseErro(Exception):
    pass


def _supabase(metodo, params=None, dados=None):
    if not settings.SUPABASE_URL or not settings.SUPABASE_KEY:
        raise SupabaseErro("Supabase não configurado. Defina SUPABASE_URL e SUPABASE_KEY.")
    cabecalhos = {
        "apikey": settings.SUPABASE_KEY,
        "Prefer": "return=representation",
    }
    if settings.SUPABASE_KEY.startswith("eyJ"):
        cabecalhos["Authorization"] = f"Bearer {settings.SUPABASE_KEY}"
    try:
        resposta = requests.request(
            metodo,
            f"{settings.SUPABASE_URL}/rest/v1/{TABELA_EQUIPE}",
            headers=cabecalhos,
            params=params,
            json=dados,
            timeout=8,
        )
        resposta.raise_for_status()
        return resposta.json() if resposta.content else []
    except (requests.RequestException, ValueError) as erro:
        raise SupabaseErro("Não foi possível acessar o banco de dados remoto.") from erro


def listar_integrantes():
    return _supabase("GET", {"select": "*", "order": "id"})


def obter_integrante(id_integrante):
    dados = _supabase("GET", {"select": "*", "id": f"eq.{id_integrante}"})
    return dados[0] if dados else None


def criar_integrante(dados):
    _supabase("POST", dados=dados)


def atualizar_integrante(id_integrante, dados):
    _supabase("PATCH", {"id": f"eq.{id_integrante}"}, dados)


def excluir_integrante(id_integrante):
    _supabase("DELETE", {"id": f"eq.{id_integrante}"})


def listar_produtos_externos():
    produtos = cache.get("produtos_externos")
    if produtos is None:
        try:
            resposta = requests.get(API_PRODUTOS, timeout=5)
            resposta.raise_for_status()
            produtos = resposta.json()
        except (requests.RequestException, ValueError):
            return []
        cache.set("produtos_externos", produtos, 600)
    return produtos
