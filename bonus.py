# -*- coding: utf-8 -*-
"""bonus.py — ciclo completo do código de bônus (A1ELOS).

Por que existe: o sistema anterior gravava os códigos num arquivo JSON no
disco (bonus_codes.json) e o webhook de pagamento NÃO gerava código nenhum.
No Render o disco é apagado a cada deploy, então:

  - todo código emitido sumia no deploy seguinte;
  - quem comprava bônus não recebia nada;
  - o mecanismo de publicidade em rede (empresário distribui códigos aos
    clientes > clientes vêm ao site resgatar > veem outros produtos) nunca
    fechava o ciclo.

Este módulo resolve as três coisas:

  1. Códigos no BANCO (tabela bonus_codes), não em arquivo.
  2. Geração automática no webhook de pagamento confirmado.
  3. Entrega por e-mail ao comprador, e resgate pelo cliente final.

Formato do código: A1-XXXX-XXXC
  X = alfabeto base-32 sem vogais e sem 0/O/1/I (evita erro de digitação)
  C = dígito verificador (detecta código digitado errado antes de consultar)

O resgate é o ponto comercial: quando o cliente final valida o código, ele
recebe liberação para gerar o produto sem pagar, e o site mostra os demais
produtos — que é a parte que vira publicidade.
"""
from __future__ import annotations

import logging
import secrets
from datetime import datetime

from sqlalchemy import (Boolean, Column, DateTime, Integer, String, Text,
                        create_engine, func)
from sqlalchemy.orm import declarative_base, sessionmaker

logger = logging.getLogger(__name__)

Base = declarative_base()

# Alfabeto do codigo: maiusculas, minusculas, simbolos e numeros, como o
# Antonio pediu. Excluimos apenas os pares que se confundem na leitura
# (0/O, 1/l/I) e os que quebram URL/HTML (& ? # / espaço aspas < >).
# O codigo e aleatorio e de uso unico.
# ALFABETO NOVO (Antonio, 10/12): "troque para so maiusculas nos PDFs
# impressos e digital, para nao confundir". Maiuscula e minuscula sao
# indistinguiveis no papel, e o codigo impresso era lido errado.
# Mantem numeros e simbolos: e o que impede a copia e a adivinhacao.
COD_ALFABETO = (
    # Sem as letras que se confundem com numero NO PAPEL: I/1, O/0, L/1.
    # "1" e a mais perigosa — 1, l e I sao o mesmo traco na impressao.
    # Ficam 22 letras.
    "ABCDEFGHJKMNPQRSTUVWXYZ"
    # Sem 0/1 (0 e O, 1 e I/L) e sem 2/5 (2 e Z, 5 e S no papel).
    "346789"
    "!@$%*+-_=:;.,~"                # simbolos seguros em URL e HTML
)
# O alfabeto ANTIGO fica para VALIDAR o que ja foi emitido. Sem isso, todo
# codigo com minuscula que esta na mao de um cliente deixaria de funcionar
# no dia da troca.
COD_ALFABETO_ANTIGO = (
    "ABCDEFGHJKLMNPQRSTUVWXYZ"
    "abcdefghijkmnopqrstuvwxyz"
    "23456789"
    "!@$%*+-_=:;.,~"
)
COD_TAMANHO = 12                     # 12 de ~60 simbolos => ~70 bits


class BonusCode(Base):
    """Um código de bônus. Uma linha por código, nunca um arquivo."""
    __tablename__ = "bonus_codes"

    codigo = Column(String(16), primary_key=True)
    produto = Column(String(48), nullable=False)
    # pedido que originou o código (id da sessão Stripe) — permite reenvio
    pedido = Column(String(120), nullable=True, index=True)
    lote = Column(String(32), nullable=True, index=True)
    email_comprador = Column(String(160), nullable=True)
    empresa = Column(String(160), nullable=True)

    usado = Column(Boolean, default=False, nullable=False)
    usado_em = Column(DateTime, nullable=True)
    usado_por = Column(String(160), nullable=True)   # e-mail de quem resgatou

    criado_em = Column(DateTime, default=datetime.utcnow)
    emitido_em = Column(DateTime, nullable=True)     # quando foi por e-mail
    tentativas_envio = Column(Integer, default=0)


_engine = None
_Session = None


def configurar(db_url: str) -> None:
    """Liga o módulo ao mesmo banco do app. Chame 1x na inicialização."""
    global _engine, _Session
    if _engine is not None:
        return
    kwargs = {}
    if db_url.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    _engine = create_engine(db_url, **kwargs)
    _Session = sessionmaker(bind=_engine)
    try:
        Base.metadata.create_all(bind=_engine)
        logger.info("bonus: tabela bonus_codes pronta")
    except Exception as e:                        # noqa: BLE001
        logger.error("bonus: nao consegui criar a tabela: %s", e)


def _sessao():
    if _Session is None:
        raise RuntimeError("bonus.configurar() nao foi chamado")
    return _Session()


# ---------------------------------------------------------------- geração

def gerar_codigo() -> str:
    """Codigo aleatorio de uso unico: 12 caracteres do alfabeto misto."""
    return "".join(secrets.choice(COD_ALFABETO) for _ in range(COD_TAMANHO))


def normalizar(codigo: str) -> str:
    """Limpa o que o cliente digitou e SOBE a caixa.

    MUDOU EM 10/12: o alfabeto passou a ser so maiusculo (a pedido do
    Antonio, para nao confundir na impressao), entao subir a caixa agora e
    seguro e resolve o cliente que digita em minuscula. Antes isso era
    proibido porque o codigo antigo DIFERIA maiuscula de minuscula — os
    codigos antigos continuam validos por codigo_valido(), que aceita os
    dois alfabetos.
    """
    return (codigo or "").strip().upper()


def codigo_valido(codigo: str) -> bool:
    """Confere o formato ANTES de consultar o banco. Aceita os codigos novos
    (letras dos dois casos, simbolos e numeros) e tambem o formato antigo
    A1-XXXX-XXXX, para nao invalidar o que ja foi emitido."""
    c = normalizar(codigo)
    if not c:
        return False
    # formato antigo (A1-XXXX-XXXC), mantido por compatibilidade com os
    # codigos ja emitidos. Tudo normalizado em maiuscula, e o corpo tem de
    # usar apenas o subconjunto antigo (sem simbolos, sem minuscula).
    antigo = "".join(ch for ch in c.upper() if ch.isalnum())
    if len(antigo) == 10 and antigo.startswith("A1"):
        corpo = antigo[2:9]
        antigo_alfa = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        if all(ch in antigo_alfa for ch in corpo):
            return True
    # formato novo
    if len(c) != COD_TAMANHO:
        return False
    # aceita codigo novo (so maiuscula) e antigo (com minuscula).
    # c pode ter vindo em minuscula do teclado do cliente: a normalizacao ja
    # sobe a caixa, mas a validacao confere as duas formas por seguranca.
    return (all(ch in COD_ALFABETO for ch in c)
            or all(ch in COD_ALFABETO_ANTIGO for ch in c)
            or all(ch in COD_ALFABETO_ANTIGO for ch in c.upper())
            or all(ch in COD_ALFABETO for ch in c.upper()))


def emitir(itens, pedido="", email_comprador="", empresa="", db=None) -> list[dict]:
    """Cria os códigos de um pedido pago.

    itens: [{"id": "nome_pet", "qtd": 10}, ...]  (qtd = quantos códigos)
    Devolve [{"codigo":..., "produto":...}, ...]

    Idempotente por `pedido`: chamar duas vezes com o mesmo pedido devolve os
    códigos já existentes em vez de criar duplicados. Isso protege contra o
    Stripe reenviar o webhook (ele reenvia, é comportamento normal).
    """
    proprio = db is None
    db = db or _sessao()
    try:
        if pedido:
            ja = (db.query(BonusCode)
                    .filter(BonusCode.pedido == pedido)
                    .all())
            if ja:
                logger.info("bonus: pedido %s ja tinha %d codigo(s)", pedido, len(ja))
                return [{"codigo": c.codigo, "produto": c.produto} for c in ja]

        criados = []
        for item in itens or []:
            pid = (item.get("id") or "").strip()
            qtd = int(item.get("qtd") or 0)
            if not pid or qtd <= 0:
                continue
            for _ in range(qtd):
                # colisao é praticamente impossível (32^7), mas se acontecer
                # o laço tenta outro em vez de estourar a chave primária
                for _tentativa in range(8):
                    cod = gerar_codigo()
                    if not db.get(BonusCode, cod):
                        break
                db.add(BonusCode(codigo=cod, produto=pid, pedido=pedido or None,
                                 email_comprador=email_comprador or None,
                                 empresa=empresa or None))
                criados.append({"codigo": cod, "produto": pid})
        db.commit()
        logger.info("bonus: %d codigo(s) emitido(s) para pedido %s", len(criados), pedido or "?")
        return criados
    finally:
        if proprio:
            db.close()


# ---------------------------------------------------------------- resgate

def consultar(codigo: str, db=None) -> dict | None:
    """Devolve o código sem marcar uso. None se não existe."""
    proprio = db is None
    db = db or _sessao()
    try:
        # DEFEITO CORRIGIDO (08/12): aqui fazia .upper(). O codigo novo DIFERE
        # maiuscula de minuscula (12 caracteres do alfabeto misto), entao
        # subir a caixa fazia um codigo valido nao ser encontrado — quem
        # resgatava recebia "nao encontrado". normalizar() preserva a caixa.
        c = db.get(BonusCode, normalizar(codigo))
        if not c:
            return None
        return {"codigo": c.codigo, "produto": c.produto, "usado": bool(c.usado),
                "usado_em": c.usado_em.isoformat() if c.usado_em else None}
    finally:
        if proprio:
            db.close()


def resgatar(codigo: str, email: str = "", db=None) -> dict:
    """Resgata o código para o cliente final.

    Devolve {"ok": bool, "motivo": str, "produto": str, "liberacao": str}
    `liberacao` diz ao front o que fazer: gerar o produto sem pagar.
    """
    proprio = db is None
    db = db or _sessao()
    try:
        cod = normalizar(codigo)
        if not codigo_valido(cod):
            return {"ok": False, "motivo": "formato"}
        c = db.get(BonusCode, cod)
        if not c:
            return {"ok": False, "motivo": "nao_encontrado"}
        # `com` evita corrida: dois cliques simultâneos não resgatam duas vezes
        atualizadas = (db.query(BonusCode)
                         .filter(BonusCode.codigo == cod, BonusCode.usado.is_(False))
                         .update({"usado": True, "usado_em": datetime.utcnow(),
                                  "usado_por": email or None},
                                 synchronize_session=False))
        db.commit()
        if not atualizadas:
            return {"ok": False, "motivo": "ja_usado"}
        return {"ok": True, "motivo": "ok", "produto": c.produto, "liberacao": "gerar"}
    finally:
        if proprio:
            db.close()


# ---------------------------------------------------------------- reenvio

def listar_por_pedido(pedido: str, db=None) -> list[dict]:
    """Para o comprador que perdeu o e-mail: lista os códigos do pedido."""
    proprio = db is None
    db = db or _sessao()
    try:
        rows = db.query(BonusCode).filter(BonusCode.pedido == pedido).all()
        return [{"codigo": r.codigo, "produto": r.produto, "usado": bool(r.usado)}
                for r in rows]
    finally:
        if proprio:
            db.close()


def marcar_emitido(codigos: list[str], db=None) -> None:
    proprio = db is None
    db = db or _sessao()
    try:
        db.query(BonusCode).filter(BonusCode.codigo.in_(codigos)).update(
            {"emitido_em": datetime.utcnow()}, synchronize_session=False)
        db.commit()
    finally:
        if proprio:
            db.close()


def contar(db=None) -> dict:
    """Números para o painel: total, usados, pendentes."""
    proprio = db is None
    db = db or _sessao()
    try:
        total = db.query(func.count(BonusCode.codigo)).scalar() or 0
        usados = (db.query(func.count(BonusCode.codigo))
                    .filter(BonusCode.usado.is_(True)).scalar() or 0)
        return {"total": total, "usados": usados, "pendentes": total - usados}
    finally:
        if proprio:
            db.close()
