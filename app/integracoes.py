import requests
from django.conf import settings
from django.core.cache import cache

TABELA_EQUIPE = "integrantes"
API_PRODUTOS = "https://fakestoreapi.com/products/category/electronics"
API_RESERVA = "https://dummyjson.com/products/category/laptops?limit=6"
CABECALHOS_WEB = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Accept": "application/json",
}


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


def _buscar_fakestore():
    resposta = requests.get(API_PRODUTOS, headers=CABECALHOS_WEB, timeout=10)
    resposta.raise_for_status()
    return resposta.json()


def _buscar_dummyjson():
    resposta = requests.get(API_RESERVA, headers=CABECALHOS_WEB, timeout=10)
    resposta.raise_for_status()
    itens = resposta.json().get("products", [])
    return [
        {
            "title": item.get("title", ""),
            "description": item.get("description", ""),
            "price": item.get("price", 0),
            "image": item.get("thumbnail", ""),
        }
        for item in itens
    ]


def listar_produtos_externos():
    produtos = cache.get("produtos_externos")
    if produtos is None:
        for buscar in (_buscar_fakestore, _buscar_dummyjson):
            try:
                produtos = buscar()
            except (requests.RequestException, ValueError, AttributeError):
                produtos = None
            if produtos:
                break
        if not produtos:
            return []
        cache.set("produtos_externos", produtos, 600)
    return produtos
