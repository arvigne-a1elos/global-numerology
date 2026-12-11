"""Contador de visitas — o que o Pedido de 11/12 mudou.

Três coisas que este teste protege, porque cada uma já falhou ou poderia
falhar em silêncio:
  1. `site` só aceita os SEIS sites reais (antes, "QUALQUER-UM" virava site);
  2. a rota pública devolve SÓ agregado (país + contagem), e respeita o piso
     de 3 visitas por país e 5 países / 20 visitas para aparecer;
  3. o ADMIN_TOKEN não aparece no HTML do painel — ele entra por formulário
     e vira cookie de sessão HttpOnly.

Roda com SQLite temporário, sem tocar em produção:
    python testes/teste_contador_publico.py
"""
import os
import sys
import tempfile

os.environ.pop("DATABASE_URL", None)
os.environ["DATABASE_URL"] = "sqlite:///" + tempfile.mktemp(suffix=".db")
os.environ["ADMIN_TOKEN"] = "TOKEN-DE-TESTE"
os.environ["STRIPE_SECRET_KEY"] = ""
os.environ["STRIPE_WEBHOOK_SECRET"] = ""
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient          # noqa: E402
from main import app, SessionLocal, Visita          # noqa: E402
import contador_rotas                                # noqa: E402

c = TestClient(app, base_url="https://testserver")
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Chrome/120 Safari/537.36"}


def visita(pais, ip, site="global-numerology"):
    h = dict(UA)
    h["CF-IPCountry"] = pais
    h["CF-Connecting-IP"] = ip
    return c.post("/api/visita", json={"site": site, "pagina": "/x",
                 "fuso": "America/Sao_Paulo"},
                 headers=h).json()["conta"]


def testa_site_fora_da_lista():
    assert visita("BR", "9.9.9.9", site="QUALQUER-UM")
    db = SessionLocal()
    try:
        nomes = {v.site for v in db.query(Visita).all()}
    finally:
        db.close()
    assert nomes == {"global-numerology"}, nomes
    print("ok  site fora da lista cai no site padrao")


def testa_seis_sites():
    for i, s in enumerate(["global-numerology", "VIS", "PDI", "BlockBuster",
                           "Ex-Libris-Est", "Arbitra-IA"]):
        assert visita("BR", "10.0.0.%d" % i, site=s), s
    print("ok  os seis sites reais gravam")


def testa_piso():
    # um unico pais nao pode aparecer como "visitado de 1 pais"
    contador_rotas._CACHE_PUBLICO["dados"] = None
    r = c.get("/api/visitas/publico").json()
    assert r["mostrar"] is False and r["paises"] == [], r
    print("ok  sem piso, o bloco nao aparece")

    # pais com 2 visitas fica FORA; seis paises com 3 entram
    for i in range(2):
        visita("AR", "20.0.0.%d" % i)
    for i, iso in enumerate(["BR", "US", "PT", "JP", "DE", "IN"]):
        for k in range(3):
            visita(iso, "30.%d.0.%d" % (i, k))
    contador_rotas._CACHE_PUBLICO["dados"] = None    # tirar o cache do caminho
    r = c.get("/api/visitas/publico").json()
    assert r["mostrar"] is True, r
    isos = [p["iso2"] for p in r["paises"]]
    assert "AR" not in isos, isos          # 2 visitas: abaixo do piso
    assert len(isos) >= 5, isos
    for p in r["paises"]:
        assert p["n"] >= 3
        assert set(p) == {"iso2", "n", "lat", "lon"}, p   # NADA de IP/pagina
        assert -90 <= p["lat"] <= 90 and -180 <= p["lon"] <= 180
    print("ok  piso por pais (3) e por bloco (5 paises / 20 visitas)")


def testa_painel_sem_token_no_html():
    r = c.get("/api/visitas/painel")
    assert r.status_code == 401, r.status_code
    assert "TOKEN-DE-TESTE" not in r.text
    print("ok  painel sem sessao pede o token (401) e nao vaza a chave")

    r = c.post("/api/visitas/entrar", data={"token": "errado"},
               follow_redirects=False)
    assert "Token incorreto" in r.text
    r = c.post("/api/visitas/entrar", data={"token": "TOKEN-DE-TESTE"},
               follow_redirects=False)
    assert r.status_code == 303
    assert "HttpOnly" in r.headers.get("set-cookie", "")
    r = c.get("/api/visitas/painel")
    assert r.status_code == 200
    assert "TOKEN-DE-TESTE" not in r.text, "o token voltou para o HTML"
    assert "token=" not in r.text, "ainda ha link com ?token="
    print("ok  token entra por formulario e vira cookie HttpOnly")

    r = c.get("/api/visitas/sair", follow_redirects=False)
    assert r.status_code == 303
    assert c.get("/api/visitas/painel").status_code == 401
    print("ok  sair apaga a sessao")


def testa_mapa():
    r = c.get("/api/visitas/mapa.svg")
    assert r.status_code == 200 and b"<svg" in r.content
    assert b"<path" in r.content
    print("ok  o mapa-mundi e servido")


if __name__ == "__main__":
    testa_site_fora_da_lista()
    testa_seis_sites()
    testa_piso()
    testa_painel_sem_token_no_html()
    testa_mapa()
    print("\nTodos os testes do contador passaram.")
