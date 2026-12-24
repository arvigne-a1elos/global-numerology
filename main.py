# -*- coding: utf-8 -*-
# main.py - A1ELOS Global Numerology API
# VERSÃO CONSOLIDADA CORRIGIDA - TODAS AS ROTAS DOS 24 PRODUTOS
import stripe
import tempfile
from nome_energia import normalizar_sexo
import os, json, uuid, logging, secrets, string, base64, traceback, time, io
from produtos.mapa import reduzir, calc_mapa, calc_grid, analisar_express, analisar_completo, analisar_vida
from produtos.calendario import analisar_calendario
# Blindagem: um import faltando não pode derrubar o site inteiro
try:
    from pdf_service import gerar_pdf_calendario
    from gerador_pdf import gerar_pdf
except ImportError:
    def gerar_pdf_calendario(*args, **kwargs):
        logger.error("gerar_pdf_calendario indisponivel em pdf_service; calendario nao gerado, site permanece no ar.")
        return None
from produtos.nome import analisar_nome
from produtos.urna import validar_nomes_urna
from produtos.eleitoral import gerar_numeros
from produtos.imovel import analisar_imovel
from produtos.casal import analisar_casal
from produtos.familia import analisar_familia
from produtos.equipe import analisar_equipe
from produtos.coletivo import desconto_bc
from produtos.ong import analisar_ong
import os, json, uuid, logging, secrets, string, base64, traceback
from referencia.cissay import energia_nome, reduzir as _reduzir_cissay
from datetime import date, datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Request, BackgroundTasks
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi import UploadFile, File, Form
from pydantic import BaseModel
from sqlalchemy import create_engine, Column, String, Integer, Float, DateTime, Text, Boolean
from sqlalchemy.orm import sessionmaker, declarative_base
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
import qrcode
import dateutil.parser as dp
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from produtos.calendario import analisar_periodo
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse, Response
from referencia.precos import (VALORES, SIMBOLO, PRECO_DISPLAY,
                               PRODUTO_FAIXA, CASAS,
                               preco_local, preco_display)
# t() traduz rotulos fixos de PDF (positivo/negativo/licao) nos 14 idiomas
from dicionarios import t
# ===== FONTES CJK (ja/zh) — restaura glifos kanji nos PDFs (07/11/2026) =====
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
try:
    pdfmetrics.registerFont(UnicodeCIDFont("HeiseiKakuGo-W5"))   # japonês
    pdfmetrics.registerFont(UnicodeCIDFont("STSong-Light"))      # chinês
except Exception:
    pass
# ===== SEMANTICA (energias, vidas, formas e cores) - IMPORT OPCIONAL =====
# O main NUNCA quebra se o módulo ainda não existir: import protegido.
try:
    from referencia.semantica import (obter_texto_energia, obter_texto_vida,
                                      renderizar_forma_cor, obter_descricao_mestre)
    SEMANTICA_OK = True
except Exception:
    SEMANTICA_OK = False
# ===== MOEDAS POR IDIOMA (ISO 4217, para o Stripe) =====
MOEDA = {
    "pt": "brl", "en": "usd", "es": "eur", "it": "eur", "fr": "eur", "de": "eur",
    "ja": "jpy", "zh": "cny", "ru": "rub", "id": "idr", "tr": "try",
    "vi": "vnd", "he": "ils",
    # Argelino: decisao do Antonio (08/12) — a capa do arabe diz AED (dirham
    # dos Emirados), entao a cobranca passa a ser AED. Antes era "sar"
    # (rial saudita): divergencia real de pais, nao de codigo.
    "ar": "aed"
}

# ===== APP (OBRIGATÓRIO ANTES DE QUALQUER ROTA) =====
# ATENCAO ao limpar: calc_service.py e numerologia_core.py PARECEM mortos
# num grep simples, mas sao usados na primeira linha de pdf_service.py e
# gerador_pdf.py (import de modulo inteiro). Eu quase os removi em 08/12 e o
# PDF saiu em branco. O mapa confiavel esta em deps.py.
app = FastAPI(title="Global Numerology")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True,
                   allow_methods=["*"], allow_headers=["*"])
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
if os.path.isdir(STATIC_DIR):
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

STRIPE_KEY = os.getenv("STRIPE_SECRET_KEY", "")
STRIPE_PUB = os.getenv("STRIPE_PUBLISHABLE_KEY", "")
# REMETENTE (Antonio, 09/12): o Gmail RECUSA enviar em nome de um dominio que
# nao e o da conta — "From: noreply@a1elos.com.br" autenticando como
# arvigne@gmail.com cai em spam ou e descartado. O remetente passa a ser a
# propria conta; quem quiser "A1ELOS" no nome usa o display name.
FROM_EMAIL = os.getenv("FROM_EMAIL") or os.getenv("SMTP_USER") or os.getenv("SMTP_USERNAME") or "arvigne@gmail.com"
FROM_NAME = "A1ELOS Numerologia Global"
BASE_URL = (os.getenv("BASE_URL") or os.getenv("SITE_URL") or "https://global-numerology.onrender.com").rstrip("/")
DB_URL = os.getenv("DATABASE_URL", "sqlite:///./numerologia.db")
ADMIN_EMAIL = "arvigne@gmail.com"

if STRIPE_KEY:
    stripe.api_key = STRIPE_KEY

# ===== CONFIG DE DESCONTO DO BÔNUS COLETIVO =====
# Usado por /criar-checkout-coletivo: "teto_automatico" recusa acima de 2.000
# unidades e "faixas" limita o desconto a 50%. O app.js mantém cópia própria
# para calcular na tela. As duas concordam hoje por disciplina, não por
# construção. A unificação vem em referencia/descontos.py.
CONFIG_DESCONTO = {
    "faixas": [
        {"min": 10, "pct": 10}, {"min": 50, "pct": 15}, {"min": 100, "pct": 20},
        {"min": 200, "pct": 30}, {"min": 500, "pct": 40}, {"min": 1000, "pct": 45},
        {"min": 2000, "pct": 50},
    ],
    "teto_automatico": 2000,
    # Acima do teto automatico a negociacao segue pela faixa empresarial
    # (2.000 -> 60%, 3.000 -> 70%). Passar disto exige contato humano.
    "limite_negociacao": 3000,
    "pct_teto_negociacao": 70,
}

# ===== STRIPE INLINE (16/12) =====
# Preco vai no proprio checkout, sem Price ID. Fonte unica: referencia/precos.py
ISO_MOEDA = {
    "pt": "brl", "en": "usd", "es": "eur", "it": "eur", "fr": "eur",
    "de": "eur", "ja": "jpy", "zh": "cny", "ru": "rub", "id": "idr",
    "tr": "try", "vi": "vnd", "he": "ils", "ar": "aed",
}

LOCALE_STRIPE = {
    "pt": "pt-BR", "en": "en", "es": "es", "it": "it", "fr": "fr",
    "de": "de", "ja": "ja", "zh": "zh", "ru": "ru", "id": "id",
    "tr": "tr", "vi": "vi", "he": "he", "ar": "ar",
}


def _item_checkout(lang, produto):
    """Item de checkout com preco inline, direto de referencia/precos.py."""
    faixa = PRODUTO_FAIXA.get(produto, 0)
    valores = VALORES.get(lang) or VALORES["pt"]
    return {
        "quantity": 1,
        "price_data": {
            "currency": ISO_MOEDA.get(lang, "brl"),
            "unit_amount": int(valores[faixa]),
            "product_data": {
                "name": PRODUTOS.get(lang, PRODUTOS["pt"]).get(produto, produto),
            },
        },
    }



# ===== BANCO DE DADOS =====
# ATENCAO: o site NAO pode morrer por causa do banco. Antes desta protecao,
# um DATABASE_URL de Postgres sem o driver psycopg derrubava o app no import:
# o create_engine estourava e o FastAPI nem subia. Agora, se o Postgres falhar,
# o app sobe mesmo assim em SQLite e registra o motivo no log e em /api/health.
_DB_ATIVO = DB_URL
_DB_AVISO = ""
# Neon hiberna: a conexao cai depois de um tempo. pool_pre_ping testa antes de
# usar (se caiu, reabre) e pool_recycle recicla a conexao a cada 300 s.
engine_kwargs = {"pool_pre_ping": True, "pool_recycle": 300}
if _DB_ATIVO.startswith("sqlite"):
    engine_kwargs = {"connect_args": {"check_same_thread": False}}
try:
    engine = create_engine(_DB_ATIVO, **engine_kwargs)
except Exception as _e_db:
    _DB_AVISO = f"falha ao abrir {_DB_ATIVO.split(':')[0]}: {_e_db}"
    logger.error("DB: %s — caindo para SQLite local", _DB_AVISO)
    _DB_ATIVO = "sqlite:///./numerologia.db"
    engine = create_engine(_DB_ATIVO, connect_args={"check_same_thread": False})
Base = declarative_base()
SessionLocal = sessionmaker(bind=engine)

class Calc(Base):
    __tablename__ = "calculations"
    id = Column(String, primary_key=True)
    name = Column(String)
    birth_date = Column(String)
    email = Column(String, nullable=True)
    life_path = Column(Integer)
    expression = Column(Integer)
    soul_urge = Column(Integer)
    personality = Column(Integer)
    destiny = Column(Integer)
    created_at = Column(DateTime, default=datetime.utcnow)

class Order(Base):
    __tablename__ = "orders"
    id = Column(String, primary_key=True)
    email = Column(String)
    product = Column(String)
    price = Column(Float)
    status = Column(String, default="pending")
    payment_id = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Sugestao(Base):
    """Sugestao enviada pelo site.

    O Antonio decidiu (07/12): a sugestao NAO vira bonus automatico. Quantidade
    nao e qualidade — um cliente pode visitar uma vez e comprar 2000 produtos,
    outro pode olhar 10 vezes, nao comprar nada e ainda ofender. O premio e por
    IDEIA APROVEITADA, entregue EM BLOCO no aniversario de 2 anos do lancamento.

    Por isso: `aproveitada` (NULL = ainda nao avaliada) e `premiada` (NULL =
    ainda nao entrou no lote) sao decididos pela curadoria, nao pelo sistema.
    """
    __tablename__ = "sugestoes"
    id = Column(Integer, primary_key=True, autoincrement=True)
    nome = Column(String(length=200))
    email = Column(String(length=200), index=True)
    mensagem = Column(Text)
    tem_anexo = Column(Boolean, default=False)
    aproveitada = Column(Boolean, nullable=True)
    premiada = Column(Boolean, nullable=True)
    criada_em = Column(DateTime, default=datetime.utcnow)
    avaliada_em = Column(DateTime, nullable=True)

# contador de visitas (10/12): so numeros e lugar, nunca o IP do visitante
try:
    import contador as _contador
    Visita = _contador.criar_modelo(Base)
except Exception as _e_cont:
    logger.error(f"contador indisponivel: {_e_cont}")
    Visita = None

try:
    Base.metadata.create_all(bind=engine)
except Exception as e:
    logger.error(f"DB init adiado: {e}")

# ===== BONUS: ciclo completo (banco, nao arquivo) =====
# O sistema antigo gravava os codigos em bonus_codes.json, que o Render apaga
# a cada deploy. Aqui os codigos vivem na mesma base do app.
import bonus as _bonus
try:
    _bonus.configurar(DB_URL)
except Exception as _e_bonus:
    logger.error(f"bonus: inicializacao falhou: {_e_bonus}")

# ===== FONTES POR IDIOMA (14 idiomas) =====
# Toda a lógica de registro vive em fontes.py (híbrido TTF -> CID).
from fontes import registrar_tudo, fonte_para

try:
    registrar_tudo()
    logger.info("Fontes dos 14 idiomas registradas")
except Exception as e:
    logger.warning("Falha ao registrar fontes: %s", e)

# FONTE_POR_IDIOMA delega para fontes.fonte_para (fonte ÚNICA desde 08/12).
# Antes havia TRES mapas de fonte no projeto: fontes.py, pdf_service._ia_fonte
# e este — e eles divergiram. O de hebraico mandava para "NotoSansHebrew-Bold",
# que nunca e registrada, e todo Paragraph estourava (PDF com \x00 ou vazio).
FONTE_POR_IDIOMA = {}


def _fonte_do_idioma(lang):
    """(regular, negrito) do idioma, sempre da fonte unica."""
    if lang not in FONTE_POR_IDIOMA:
        from fontes import fonte_para as _fp
        try:
            FONTE_POR_IDIOMA[lang] = _fp(lang)
        except Exception:
            FONTE_POR_IDIOMA[lang] = ("DejaVu", "DejaVu-Bold")
    return FONTE_POR_IDIOMA[lang]



IDIOMAS_RTL = {'he', 'ar'}

# ===== NOMES DOS 24 PRODUTOS (14 IDIOMAS) =====
PRODUTOS = {
    "pt": {"express": "Mapa Express", "vida": "Qual Vida/Ano", "completo": "Mapa Completo",
        "ia": "Pesquisa IA de Nomes", "urna": "Validação Nome de Urna", "eleitoral": "Número Eleitoral",
        "imovel": "Número do Imóvel", "calendario": "Calendário Mensal Energético",
        "artistico": "Validação Nome Artístico", "bebe": "Planejamento Nome de Bebê",
        "assinatura": "Validação de Assinaturas", "negocio": "Nome para Negócio/Produto",
        "casal": "Mapa do Casal", "familia": "Mapa Família Premium", "coletivo": "Bônus Coletivo/Empresarial",
        "nome_pet": "Nome do Pet", "nickname": "Nickname Digital", "nome_dominio": "Nome do Domínio",
        "nome_canal": "Nome do Canal", "nome_equipe": "Nome da Equipe",
        "nome_ong": "Nome de ONG, Associação, Instituto ou Fundação",
        "compatibilidade_equipes": "Compatibilidade de Equipes",
        "nome_projeto": "Nome do Projeto", "nome_evento": "Nome do Evento"},
    "en": {"express": "Express Map", "vida": "Life Phase & Year", "completo": "Complete Map",
        "ia": "AI Name Search", "urna": "Ballot Name Validation", "eleitoral": "Electoral Number",
        "imovel": "Property Number", "calendario": "Monthly Energy Calendar",
        "artistico": "Artistic Name Validation", "bebe": "Baby Name Planning",
        "assinatura": "Signature Validation", "negocio": "Business & Product Name",
        "casal": "Couple Map", "familia": "Premium Family Map", "coletivo": "Corporate Bonus",
        "nome_pet": "Pet Name", "nickname": "Digital Nickname", "nome_dominio": "Domain Name",
        "nome_canal": "Channel Name", "nome_equipe": "Team Name", "nome_projeto": "Project Name", "nome_evento": "Event Name",
        "nome_ong": "NGO, Association, Institute or Foundation Name", "compatibilidade_equipes": "Team Compatibility"},
    "es": {"express": "Mapa Exprés", "vida": "Ciclo de Vida y Año", "completo": "Mapa Completo",
        "ia": "Búsqueda IA de Nombres", "urna": "Validación Nombre de Urna", "eleitoral": "Número Electoral",
        "imovel": "Número de la Propiedad", "calendario": "Calendario Mensual Energético",
        "artistico": "Validación Nombre Artístico", "bebe": "Planificación Nombre de Bebé",
        "assinatura": "Validación de Firmas", "negocio": "Nombre para Negocio/Producto",
        "casal": "Mapa de Pareja", "familia": "Mapa Familiar Premium", "coletivo": "Bono Corporativo",
        "nome_pet": "Nombre de la Mascota", "nickname": "Apodo Digital", "nome_dominio": "Nombre de Dominio",
        "nome_canal": "Nombre del Canal", "nome_equipe": "Nombre del Equipo", 
        "nome_projeto": "Nombre del Proyecto", "nome_evento": "Nombre del Evento",
        "nome_ong": "Nombre de ONG, Asociacion, Instituto o Fundacion", "compatibilidade_equipes": "Compatibilidad de Equipos"}, 
    "it": {"express": "Mappa Espressa", "vida": "Fase di Vita e Anno", "completo": "Mappa Completa",
        "ia": "Ricerca IA Nomi", "urna": "Validazione Nome della Scheda", "eleitoral": "Numero Elettorale",
        "imovel": "Numero dell'Immobile", "calendario": "Calendario Mensile Energetico",
        "artistico": "Validazione Nome d'Arte", "bebe": "Pianificazione Nome del Bambino",
        "assinatura": "Validazione delle Firme", "negocio": "Nome per Business/Prodotto",
        "casal": "Mappa di Coppia", "familia": "Mappa Famiglia Premium", "coletivo": "Bonus Aziendale",
        "nome_pet": "Nome dell'Animale", "nickname": "Nickname Digitale", "nome_dominio": "Nome del Dominio",
        "nome_canal": "Nome del Canale", "nome_equipe": "Nome della Squadra", 
        "nome_projeto": "Nome del Progetto", "nome_evento": "Nome dell'Evento",
        "nome_ong": "Nome di ONG, Associazione, Istituto o Fondazione", "compatibilidade_equipes": "Compatibilità di Squadra"},
    "fr": {"express": "Carte Express", "vida": "Phase de Vie et Année", "completo": "Carte Complète",
        "ia": "Recherche IA de Noms", "urna": "Validation Nom du Bulletin", "eleitoral": "Numéro Électoral",
        "imovel": "Numéro du Bien", "calendario": "Calendrier Mensuel Énergétique",
        "artistico": "Validation Nom de Scène", "bebe": "Planification Prénom de Bébé",
        "assinatura": "Validation des Signatures", "negocio": "Nom pour Entreprise/Produit",
        "casal": "Carte du Couple", "familia": "Carte Famille Premium", "coletivo": "Bonus d'Entreprise",
        "nome_pet": "Nom de l'Animal", "nickname": "Pseudo Numerique", "nome_dominio": "Nom de Domaine",
        "nome_canal": "Nom de la Chaine", "nome_equipe": "Nom de l'Equipe", 
        "nome_projeto": "Nom du Projet", "nome_evento": "Nom de l'Evenement",
        "nome_ong": "Nom d'ONG, Association, Institut ou Fondation", "compatibilidade_equipes": "Compatibilité d'Équipe"},
    "de": {"express": "Express-Karte", "vida": "Lebensphase & Jahr", "completo": "Vollständige Karte",
        "ia": "KI-Namenssuche", "urna": "Stimmzettelname-Validierung", "eleitoral": "Wahlnummer",
        "imovel": "Immobiliennummer", "calendario": "Monatlicher Energiekalender",
        "artistico": "Künstlername-Validierung", "bebe": "Babynamen-Planung",
        "assinatura": "Unterschrifts-Validierung", "negocio": "Name für Unternehmen/Produkt",
        "casal": "Paar-Karte", "familia": "Premium-Familien-Karte", "coletivo": "Unternehmensbonus",
        "nome_pet": "Haustiername", "nickname": "Digitaler Spitzname", "nome_dominio": "Domainname",
        "nome_canal": "Kanalname", "nome_equipe": "Teamname", 
        "nome_projeto": "Projektname", "nome_evento": "Veranstaltungsname", 
        "nome_ong": "Name von NGO, Verein, Institut oder Stiftung", "compatibilidade_equipes": "Team-Kompatibilität"},
    "ja": {"express": "エクスプレスマップ", "vida": "ライフステージと年", "completo": "完全マップ",
        "ia": "AI名前検索", "urna": "投票用紙名の検証", "eleitoral": "選挙番号",
        "imovel": "不動産番号", "calendario": "月間エネルギーカレンダー",
        "artistico": "芸名の検証", "bebe": "赤ちゃんの名前計画",
        "assinatura": "署名の検証", "negocio": "ビジネス・商品名",
        "casal": "カップルマップ", "familia": "プレミアム家族マップ", "coletivo": "法人ボーナス",
        "nome_pet": "ペットの名前", "nickname": "デジタルニックネーム", "nome_dominio": "ドメイン名",
        "nome_canal": "チャンネル名", "nome_equipe": "チーム名", 
        "nome_projeto": "プロジェクト名", "nome_evento": "イベント名", 
        "nome_ong": "NGO・協会・研究所・財団の名前", "compatibilidade_equipes": "チーム相性診断"},
    "zh": {"express": "快速地图", "vida": "生命阶段与年份", "completo": "完整地图",
        "ia": "AI名字搜索", "urna": "选票名称验证", "eleitoral": "选举号码",
        "imovel": "房产号码", "calendario": "每月能量日历",
        "artistico": "艺名验证", "bebe": "宝宝取名规划",
        "assinatura": "签名验证", "negocio": "企业/产品名称",
        "casal": "情侣地图", "familia": "高级家庭地图", "coletivo": "企业奖励",
        "nome_pet": "宠物名字", "nickname": "数字昵称", "nome_dominio": "域名",
        "nome_canal": "频道名称", "nome_equipe": "团队名称", 
        "nome_projeto": "项目名称", "nome_evento": "活动名称", 
        "nome_ong": "非政府组织、协会、研究所或基金会名称", "compatibilidade_equipes": "团队兼容性"},
    "ru": {"express": "Экспресс-карта", "vida": "Жизненный этап и год", "completo": "Полная карта",
        "ia": "ИИ-поиск имён", "urna": "Проверка названия бюллетеня", "eleitoral": "Избирательный номер",
        "imovel": "Номер недвижимости", "calendario": "Ежемесячный энергетический календарь",
        "artistico": "Проверка сценического имени", "bebe": "Планирование имени ребёнка",
        "assinatura": "Проверка подписей", "negocio": "Название для бизнеса/продукта",
        "casal": "Карта пары", "familia": "Премиальная семейная карта", "coletivo": "Корпоративный бонус",
        "nome_pet": "Имя питомца", "nickname": "Цифровой никнейм", "nome_dominio": "Имя домена",
        "nome_canal": "Название канала", "nome_equipe": "Название команды", 
        "nome_projeto": "Название проекта", "nome_evento": "Название события", 
        "nome_ong": "Название НКО, ассоциации, института или фонда", "compatibilidade_equipes": "Совместимость команды"},
    "he": {"express": "מפה מהירה", "vida": "שלב חיים ושנה", "completo": "מפה מלאה",
        "ia": "חיפוש שמות AI", "urna": "אימות שם פתק", "eleitoral": "מספר בחירות",
        "imovel": "מספר נכס", "calendario": "לוח אנרגיה חודשי",
        "artistico": "אימות שם במה", "bebe": "תכנון שם לתינוק",
        "assinatura": "אימות חתימות", "negocio": "שם לעסק/מוצר",
        "nome_pet": "שם חיית המחמד", "nickname": "כינוי דיגיטלי", "nome_dominio": "שם דומיין",
        "nome_canal": "שם הערוץ", "nome_equipe": "שם הצוות", 
        "nome_projeto": "שם הפרויקט", "nome_evento": "שם האירוע",
        "casal": "מפת זוג", "familia": "מפת משפחה פרימיום", "coletivo": "בונוס ארגוני",
        "nome_ong": "שם עמותה, ארגון, מכון או קרן", "compatibilidade_equipes": "תאימות צוות"},
    "ar": {"express": "خريطة سريعة", "vida": "مرحلة الحياة والسنة", "completo": "خريطة كاملة",
        "ia": "بحث الأسماء بالذكاء الاصطناعي", "urna": "التحقق من اسم الاقتراع", "eleitoral": "الرقم الانتخابي",
        "imovel": "رقم العقار", "calendario": "التقويم الشهري للطاقة",
        "artistico": "التحقق من الاسم الفني", "bebe": "تخطيط اسم الطفل",
        "assinatura": "التحقق من التوقيعات", "negocio": "اسم للأعمال/المنتج",
        "casal": "خريطة الزوجين", "familia": "خريطة العائلة المميزة", "coletivo": "مكافأة الشركات",
        "nome_pet": "اسم الحيوان الأليف", "nickname": "اللقب الرقمي", "nome_dominio": "اسم النطاق",
        "nome_canal": "اسم القناة", "nome_equipe": "اسم الفريق", 
        "nome_projeto": "اسم المشروع", "nome_evento": "اسم الفعالية",
        "nome_ong": "اسم منظمة أو جمعية أو معهد أو مؤسسة", "compatibilidade_equipes": "توافق الفريق"},
    "id": {"express": "Peta Ekspres", "vida": "Fase Kehidupan & Tahun", "completo": "Peta Lengkap",
        "ia": "Pencarian Nama AI", "urna": "Validasi Nama Surat Suara", "eleitoral": "Nomor Elektoral",
        "imovel": "Nomor Properti", "calendario": "Kalender Energi Bulanan",
        "artistico": "Validasi Nama Artistik", "bebe": "Perencanaan Nama Bayi",
        "assinatura": "Validasi Tanda Tangan", "negocio": "Nama untuk Bisnis/Produk",
        "casal": "Peta Pasangan", "familia": "Peta Keluarga Premium", "coletivo": "Bonus Kolektif/Perusahaan",
        "nome_pet": "Nama Hewan Peliharaan", "nickname": "Nama Panggilan Digital", "nome_dominio": "Nama Domain",
        "nome_canal": "Nama Kanal", "nome_equipe": "Nama Tim", 
        "nome_projeto": "Nama Proyek", "nome_evento": "Nama Acara",
        "nome_ong": "Nama LSM, Asosiasi, Lembaga atau Yayasan", "compatibilidade_equipes": "Kompatibilitas Tim"},     
    "tr": {"express": "Ekspres Harita", "vida": "Yaşam Evresi ve Yıl", "completo": "Tam Harita",
        "ia": "AI İsim Arama", "urna": "Oy Pusulası İsim Doğrulama", "eleitoral": "Seçim Numarası",
        "imovel": "Mülk Numarası", "calendario": "Aylık Enerji Takvimi",
        "artistico": "Sahne Adı Doğrulama", "bebe": "Bebek İsmi Planlama",
        "assinatura": "İmza Doğrulama", "negocio": "İşletme/Ürün Adı",
        "casal": "Çift Haritası", "familia": "Premium Aile Haritası", "coletivo": "Kurumsal Bonus",
        "nome_pet": "Evcil Hayvan Adı", "nickname": "Dijital Takma Ad", "nome_dominio": "Alan Adı",
        "nome_canal": "Kanal Adı", "nome_equipe": "Ekip Adı", 
        "nome_projeto": "Proje Adı", "nome_evento": "Etkinlik Adı",
        "nome_ong": "STK, Dernek, Enstitü veya Vakıf Adı", "compatibilidade_equipes": "Ekip Uyumu"},     
    "vi": {"express": "Bản Đồ Nhanh", "vida": "Giai Đoạn Cuộc Đời & Năm", "completo": "Bản Đồ Đầy Đủ",
        "ia": "Tìm Kiếm Tên AI", "urna": "Xác Minh Tên Phiếu Bầu", "eleitoral": "Số Bầu Cử",
        "imovel": "Số Bất Động Sản", "calendario": "Lịch Năng Lượng Hàng Tháng",
        "artistico": "Xác Minh Nghệ Danh", "bebe": "Lên Kế Hoạch Tên Cho Bé",
        "assinatura": "Xác Minh Chữ Ký", "negocio": "Tên Cho Doanh Nghiệp/Sản Phẩm",
        "casal": "Bản Đồ Cặp Đôi", "familia": "Bản Đồ Gia Đình Cao Cấp", "coletivo": "Thưởng Tập Thể/Doanh Nghiệp",
        "nome_pet": "Tên Thú Cưng", "nickname": "Biệt Danh Kỹ Thuật Số", "nome_dominio": "Tên Miền",
        "nome_canal": "Tên Kênh", "nome_equipe": "Tên Đội Nhóm", 
        "nome_projeto": "Tên Dự Án", "nome_evento": "Tên Sự Kiện",
        "nome_ong": "Tên Tổ Chức, Hiệp Hội, Viện hoặc Quỹ", "compatibilidade_equipes": "Tương hợp đội nhóm"}     
    }

# Espelha a "INJEÇÃO FINAL" dos dois JS: o sufixo de RH é localizado por idioma.
# Atribui o valor final em vez de derivar do que já existe, então rodar duas
# vezes dá sempre o mesmo resultado. Fonte: bloco NOMES de produtos.js.
_RH_NOME = {
    "pt": "Compatibilidade de Equipes (RH)",
    "en": "Team Compatibility (HR)",
    "es": "Compatibilidad de Equipos (RRHH)",
    "it": "Compatibilità di Squadre (HR)",
    "fr": "Compatibilité des Équipes (RH)",
    "de": "Teamkompatibilität (HR)",
    "ja": "チーム相性（人事）",
    "zh": "团队兼容性（人力资源）",
    "ru": "Совместимость команд (HR)",
    "he": "תאימות צוות",
    "ar": "توافق الفريق",
    "id": "Kompatibilitas Tim (HR)",
    "tr": "Ekip Uyumu (İK)",
    "vi": "Tương Hợp Đội Nhóm (Nhân sự)",
}
for _l, _nome_rh in _RH_NOME.items():
    if _l in PRODUTOS:
        PRODUTOS[_l]["compatibilidade_equipes"] = _nome_rh

# ===== PRICE IDS STRIPE (24 produtos, 14 idiomas) =====
PRICE_IDS = {
    "pt": {"express": "price_1UlS7yBMLa84bVJ0iT53owtJ", "completo": "price_1UlS81BMLa84bVJ0xIPJQzmp", "urna": "price_1UlS83BMLa84bVJ0NjC32Kg6", "eleitoral": "price_1UlS82BMLa84bVJ0q8ObCsvx", "vida": "price_1UlS81BMLa84bVJ0e5h5Gvoe", "ia": "price_1UlS81BMLa84bVJ0K6Uxkrmn", "nickname": "price_1UlS7yBMLa84bVJ04VPgzhbZ", "nome_pet": "price_1UlS80BMLa84bVJ0FRNRGKdw", "nome_dominio": "price_1UlS7zBMLa84bVJ03fYN1AJc", "nome_canal": "price_1UlS7zBMLa84bVJ0o2o6ejdC", "nome_equipe": "price_1UlS7zBMLa84bVJ0aw9hjk1l", "nome_projeto": "price_1UlS80BMLa84bVJ0E8ygzff3", "nome_evento": "price_1UlS80BMLa84bVJ0gu9vj0b6", "calendario": "price_1UlS82BMLa84bVJ0vYW3xC2O", "imovel": "price_1UlS82BMLa84bVJ05yqBPXY2", "nome_ong": "price_1UlS83BMLa84bVJ08r3LKK80", "artistico": "price_1UlS84BMLa84bVJ0aIsxETXm", "bebe": "price_1UlS83BMLa84bVJ0s3ykR1ET", "assinatura": "price_1UlS84BMLa84bVJ0A3dFCZU0", "negocio": "price_1UlS85BMLa84bVJ05v5GFpx3", "casal": "price_1UlS84BMLa84bVJ0Ei519S0N", "familia": "price_1UlS86BMLa84bVJ0Fo5gzbol", "compatibilidade_equipes": "price_1UlS85BMLa84bVJ07SnnMfhx", "diagnostico": "price_1UlS85BMLa84bVJ0QltEN5DG"},
    "en": {"express": "price_1UlS7YBMLa84bVJ0iSXbe2eD", "completo": "price_1UlS7cBMLa84bVJ0ZDgIqEEn", "urna": "price_1UlS7dBMLa84bVJ04ZOR0Gv9", "eleitoral": "price_1UlS7dBMLa84bVJ01OoEAxtB", "vida": "price_1UlS7bBMLa84bVJ0LjWQblAH", "ia": "price_1UlS7bBMLa84bVJ0bSU8hB0f", "nickname": "price_1UlS7ZBMLa84bVJ0N8NvVtCN", "nome_pet": "price_1UlS7aBMLa84bVJ0KAcbVzFl", "nome_dominio": "price_1UlS7aBMLa84bVJ09ewmMqEQ", "nome_canal": "price_1UlS7ZBMLa84bVJ0ij3cUhSL", "nome_equipe": "price_1UlS7ZBMLa84bVJ0krSYsXbb", "nome_projeto": "price_1UlS7bBMLa84bVJ0PYtg8oVG", "nome_evento": "price_1UlS7aBMLa84bVJ0qYtGcqpg", "calendario": "price_1UlS7cBMLa84bVJ0naQ9hjwk", "imovel": "price_1UlS7cBMLa84bVJ0g723cKFJ", "nome_ong": "price_1UlS7dBMLa84bVJ0uek2B1Ik", "artistico": "price_1UlS7eBMLa84bVJ03xlMS1X5", "bebe": "price_1UlS7eBMLa84bVJ0yYyXTf5u", "assinatura": "price_1UlS7eBMLa84bVJ0c0LnfP9W", "negocio": "price_1UlS7fBMLa84bVJ0UBTscwhQ", "casal": "price_1UlS7fBMLa84bVJ0tcXDkOgQ", "familia": "price_1UlS7gBMLa84bVJ0eUNpsOnl", "compatibilidade_equipes": "price_1UlS7fBMLa84bVJ061NQkIsC", "diagnostico": "price_1UlS7gBMLa84bVJ0LygZiMtQ"},
    "es": {"express": "price_1UlS73BMLa84bVJ0Wv6h4YW3", "completo": "price_1UlS77BMLa84bVJ00r4xMgMG", "urna": "price_1UlS78BMLa84bVJ0oRFLPsmA", "eleitoral": "price_1UlS78BMLa84bVJ0kbuJ2f03", "vida": "price_1UlS76BMLa84bVJ0i51DK0r8", "ia": "price_1UlS76BMLa84bVJ0Ts88QNRD", "nickname": "price_1UlS74BMLa84bVJ0ZJweKnAa", "nome_pet": "price_1UlS75BMLa84bVJ0ACgidpCg", "nome_dominio": "price_1UlS75BMLa84bVJ08KWLOixL", "nome_canal": "price_1UlS74BMLa84bVJ0XhSeHVzx", "nome_equipe": "price_1UlS74BMLa84bVJ0ZzVweVLX", "nome_projeto": "price_1UlS76BMLa84bVJ0IHtAWn0n", "nome_evento": "price_1UlS75BMLa84bVJ0eBMiT33X", "calendario": "price_1UlS77BMLa84bVJ05Xc2x3Z9", "imovel": "price_1UlS77BMLa84bVJ0UhbLxmrB", "nome_ong": "price_1UlS78BMLa84bVJ0qWow2aez", "artistico": "price_1UlS79BMLa84bVJ0rxW1B6xL", "bebe": "price_1UlS79BMLa84bVJ0pKnl9nYJ", "assinatura": "price_1UlS79BMLa84bVJ0zoiHq8bN", "negocio": "price_1UlS7ABMLa84bVJ0LOozq2ce", "casal": "price_1UlS7ABMLa84bVJ0xRNqvKYl", "familia": "price_1UlS7BBMLa84bVJ01vMSSNC4", "compatibilidade_equipes": "price_1UlS7ABMLa84bVJ08HPWiZjq", "diagnostico": "price_1UlS7BBMLa84bVJ0ofIvlS0c"},
    "it": {"express": "price_1UlS7gBMLa84bVJ0CM2cbq7A", "completo": "price_1UlS7kBMLa84bVJ0mkfyLihY", "urna": "price_1UlS7lBMLa84bVJ0olQYNdwD", "eleitoral": "price_1UlS7kBMLa84bVJ0quuTAFvW", "vida": "price_1UlS7jBMLa84bVJ0MxyV5G76", "ia": "price_1UlS7jBMLa84bVJ0ZsVqMoa5", "nickname": "price_1UlS7hBMLa84bVJ0pOGeUcBc", "nome_pet": "price_1UlS7iBMLa84bVJ0JEmpdJMJ", "nome_dominio": "price_1UlS7iBMLa84bVJ0ic4VGn6f", "nome_canal": "price_1UlS7hBMLa84bVJ0PsLyV4Xh", "nome_equipe": "price_1UlS7hBMLa84bVJ0Jl9BJcaK", "nome_projeto": "price_1UlS7jBMLa84bVJ0D7ijGaut", "nome_evento": "price_1UlS7iBMLa84bVJ06rp3T9Yl", "calendario": "price_1UlS7kBMLa84bVJ02omiiYOu", "imovel": "price_1UlS7kBMLa84bVJ0mThHJRST", "nome_ong": "price_1UlS7lBMLa84bVJ0y1ISMvjl", "artistico": "price_1UlS7mBMLa84bVJ0bQIzvWGU", "bebe": "price_1UlS7lBMLa84bVJ0JoRqYxew", "assinatura": "price_1UlS7mBMLa84bVJ0XGzng8m6", "negocio": "price_1UlS7nBMLa84bVJ0E7CFETEC", "casal": "price_1UlS7mBMLa84bVJ0hrbXNCvV", "familia": "price_1UlS7oBMLa84bVJ09QxUsYI2", "compatibilidade_equipes": "price_1UlS7nBMLa84bVJ0Qdzqff7u", "diagnostico": "price_1UlS7nBMLa84bVJ0UenwOCMz"},
    "fr": {"express": "price_1UlS7BBMLa84bVJ0dud0oElt", "completo": "price_1UlS7EBMLa84bVJ0z6AzWyBn", "urna": "price_1UlS7GBMLa84bVJ0oMnkpxNZ", "eleitoral": "price_1UlS7FBMLa84bVJ0XHsU7HLd", "vida": "price_1UlS7EBMLa84bVJ0kgSbQATv", "ia": "price_1UlS7EBMLa84bVJ0HqANzwax", "nickname": "price_1UlS7CBMLa84bVJ0ms2C296c", "nome_pet": "price_1UlS7DBMLa84bVJ0lqyaEmhG", "nome_dominio": "price_1UlS7CBMLa84bVJ0CVCrL8OZ", "nome_canal": "price_1UlS7CBMLa84bVJ0gXv3baQe", "nome_equipe": "price_1UlS7CBMLa84bVJ0m4cbLAyq", "nome_projeto": "price_1UlS7DBMLa84bVJ02COvQGN4", "nome_evento": "price_1UlS7DBMLa84bVJ0INu2CuTY", "calendario": "price_1UlS7FBMLa84bVJ0VduROU2t", "imovel": "price_1UlS7FBMLa84bVJ02II2Bld5", "nome_ong": "price_1UlS7GBMLa84bVJ0St0cEPON", "artistico": "price_1UlS7HBMLa84bVJ0XOxqqZhf", "bebe": "price_1UlS7GBMLa84bVJ0QHvNtK7w", "assinatura": "price_1UlS7HBMLa84bVJ08aUQp4dY", "negocio": "price_1UlS7IBMLa84bVJ0JmowBB9W", "casal": "price_1UlS7HBMLa84bVJ0aAE35dKO", "familia": "price_1UlS7JBMLa84bVJ0G5bNx25m", "compatibilidade_equipes": "price_1UlS7IBMLa84bVJ0F8cmRH00", "diagnostico": "price_1UlS7IBMLa84bVJ0EeZIagXc"},
    "de": {"express": "price_1UlS6gBMLa84bVJ0pc5DhiHs", "completo": "price_1UlS6jBMLa84bVJ0GuVJQp8k", "urna": "price_1UlS6kBMLa84bVJ0o2GcjWZ3", "eleitoral": "price_1UlS6kBMLa84bVJ0b1E7isFs", "vida": "price_1UlS6jBMLa84bVJ0J9mU6YzD", "ia": "price_1UlS6jBMLa84bVJ0uM4Gvpse", "nickname": "price_1UlS6gBMLa84bVJ0qDsb2RVN", "nome_pet": "price_1UlS6iBMLa84bVJ0xImkv0Oi", "nome_dominio": "price_1UlS6hBMLa84bVJ0WAYFFluX", "nome_canal": "price_1UlS6hBMLa84bVJ0x3UsvL5Y", "nome_equipe": "price_1UlS6hBMLa84bVJ0hpJzodoO", "nome_projeto": "price_1UlS6iBMLa84bVJ0zbgsSby2", "nome_evento": "price_1UlS6iBMLa84bVJ0bG6OpfeA", "calendario": "price_1UlS6jBMLa84bVJ0pQstnE4O", "imovel": "price_1UlS6kBMLa84bVJ0DZDTcNj5", "nome_ong": "price_1UlS6lBMLa84bVJ0mdfavoEc", "artistico": "price_1UlS6mBMLa84bVJ0p2PO3rQb", "bebe": "price_1UlS6lBMLa84bVJ0O2B6VOJT", "assinatura": "price_1UlS6lBMLa84bVJ0qhNJLk2i", "negocio": "price_1UlS6mBMLa84bVJ0N0zRC3f2", "casal": "price_1UlS6mBMLa84bVJ03CJzmMQP", "familia": "price_1UlS6nBMLa84bVJ0gdYYVLyi", "compatibilidade_equipes": "price_1UlS6nBMLa84bVJ0SVBimdHS", "diagnostico": "price_1UlS6nBMLa84bVJ0xhQWAg61"},
    "ja": {"express": "price_1UlS7oBMLa84bVJ0axky4c0o", "completo": "price_1UlS7sBMLa84bVJ0MRQRCuKG", "urna": "price_1UlS7uBMLa84bVJ0xP60i0nY", "eleitoral": "price_1UlS7uBMLa84bVJ0FJKcYFu6", "vida": "price_1UlS7sBMLa84bVJ0qyKKzWTW", "ia": "price_1UlS7sBMLa84bVJ0DUya5ysK", "nickname": "price_1UlS7pBMLa84bVJ0tTQnJJEr", "nome_pet": "price_1UlS7rBMLa84bVJ0XNZHJyzJ", "nome_dominio": "price_1UlS7qBMLa84bVJ0U4iqRokl", "nome_canal": "price_1UlS7pBMLa84bVJ0BTBjvTqu", "nome_equipe": "price_1UlS7pBMLa84bVJ0CT4Xz7NK", "nome_projeto": "price_1UlS7rBMLa84bVJ0FRt57kFv", "nome_evento": "price_1UlS7qBMLa84bVJ0vq2apW1A", "calendario": "price_1UlS7tBMLa84bVJ0uNy0SISf", "imovel": "price_1UlS7tBMLa84bVJ0q3Kj7gzx", "nome_ong": "price_1UlS7uBMLa84bVJ0Lascha6g", "artistico": "price_1UlS7wBMLa84bVJ0plKnJ4KP", "bebe": "price_1UlS7vBMLa84bVJ00V0RRfwI", "assinatura": "price_1UlS7vBMLa84bVJ01fp5I4Oo", "negocio": "price_1UlS7xBMLa84bVJ0zlIpV1kb", "casal": "price_1UlS7wBMLa84bVJ0stIQOEd5", "familia": "price_1UlS7yBMLa84bVJ0RMK1yX9G", "compatibilidade_equipes": "price_1UlS7xBMLa84bVJ0ZgTzAJ8s", "diagnostico": "price_1UlS7xBMLa84bVJ0nQj8w8Md"},
    "zh": {"express": "price_1UlS6wBMLa84bVJ0WP5Ti6dR", "completo": "price_1UlS6zBMLa84bVJ0J5BM4pFL", "urna": "price_1UlS70BMLa84bVJ0YsO3VAiN", "eleitoral": "price_1UlS70BMLa84bVJ0RCgXVAVT", "vida": "price_1UlS6zBMLa84bVJ0c3XkJDVS", "ia": "price_1UlS6yBMLa84bVJ0W3L6froP", "nickname": "price_1UlS6wBMLa84bVJ029jEHi7t", "nome_pet": "price_1UlS6yBMLa84bVJ0zDAPYatZ", "nome_dominio": "price_1UlS6xBMLa84bVJ0sPCZesV0", "nome_canal": "price_1UlS6xBMLa84bVJ0QFb3mgXR", "nome_equipe": "price_1UlS6wBMLa84bVJ0AY9TktQI", "nome_projeto": "price_1UlS6yBMLa84bVJ0Ha9EQHaP", "nome_evento": "price_1UlS6xBMLa84bVJ02J1ieb1J", "calendario": "price_1UlS6zBMLa84bVJ0dY3YaueR", "imovel": "price_1UlS70BMLa84bVJ0PoN4iePW", "nome_ong": "price_1UlS70BMLa84bVJ02ZukUKLS", "artistico": "price_1UlS71BMLa84bVJ0pa9fMyWs", "bebe": "price_1UlS71BMLa84bVJ06ythjqGD", "assinatura": "price_1UlS71BMLa84bVJ0GvZM24dY", "negocio": "price_1UlS72BMLa84bVJ0TXAuZzAK", "casal": "price_1UlS72BMLa84bVJ057shNusi", "familia": "price_1UlS73BMLa84bVJ0pK7PxGYq", "compatibilidade_equipes": "price_1UlS72BMLa84bVJ04sV0QPOP", "diagnostico": "price_1UlS73BMLa84bVJ09VYlydPM"},
    "ru": {"express": "price_1UlS86BMLa84bVJ00kFujCdl", "completo": "price_1UlS89BMLa84bVJ0j2kELwnu", "urna": "price_1UlS8ABMLa84bVJ0cSHtQx7D", "eleitoral": "price_1UlS8ABMLa84bVJ0KQ7j8z71", "vida": "price_1UlS89BMLa84bVJ0IU1kIvyL", "ia": "price_1UlS88BMLa84bVJ0bUzZdNRd", "nickname": "price_1UlS86BMLa84bVJ0rvtlsbFw", "nome_pet": "price_1UlS88BMLa84bVJ0DylAwVpj", "nome_dominio": "price_1UlS87BMLa84bVJ0bZZ9XY74", "nome_canal": "price_1UlS87BMLa84bVJ0O8sjRokc", "nome_equipe": "price_1UlS87BMLa84bVJ0DaQfu8U4", "nome_projeto": "price_1UlS88BMLa84bVJ0LtfsUQ1J", "nome_evento": "price_1UlS88BMLa84bVJ0cv4kYbUt", "calendario": "price_1UlS89BMLa84bVJ0X2hrjLHx", "imovel": "price_1UlS8ABMLa84bVJ0poErkHxD", "nome_ong": "price_1UlS8BBMLa84bVJ02GbwL6zX", "artistico": "price_1UlS8CBMLa84bVJ09rnC0k2K", "bebe": "price_1UlS8BBMLa84bVJ0WdpEq39T", "assinatura": "price_1UlS8BBMLa84bVJ0mOVZfasi", "negocio": "price_1UlS8CBMLa84bVJ0f5ndhsbR", "casal": "price_1UlS8CBMLa84bVJ0q769Tsls", "familia": "price_1UlS8DBMLa84bVJ0MOCFlhNh", "compatibilidade_equipes": "price_1UlS8DBMLa84bVJ0PrVENXxk", "diagnostico": "price_1UlS8DBMLa84bVJ0p0dbGmLn"},
    "id": {"express": "price_1UlS7RBMLa84bVJ0XrrojNlr", "completo": "price_1UlS7UBMLa84bVJ0pq58Mvxd", "urna": "price_1UlS7VBMLa84bVJ0QS2C3Vlx", "eleitoral": "price_1UlS7VBMLa84bVJ0T0NT1itZ", "vida": "price_1UlS7UBMLa84bVJ0VZS1iMjf", "ia": "price_1UlS7TBMLa84bVJ0OGNzrabW", "nickname": "price_1UlS7RBMLa84bVJ08SsW7IYc", "nome_pet": "price_1UlS7TBMLa84bVJ053pVxCCg", "nome_dominio": "price_1UlS7SBMLa84bVJ0TN2tTicn", "nome_canal": "price_1UlS7SBMLa84bVJ0qnRCJXl6", "nome_equipe": "price_1UlS7RBMLa84bVJ0k6mWMLJR", "nome_projeto": "price_1UlS7TBMLa84bVJ0PQk0u6u0", "nome_evento": "price_1UlS7SBMLa84bVJ0eWKTfaQt", "calendario": "price_1UlS7UBMLa84bVJ0gTRafstx", "imovel": "price_1UlS7VBMLa84bVJ0l1sLYJfF", "nome_ong": "price_1UlS7WBMLa84bVJ0sS8qBqQj", "artistico": "price_1UlS7WBMLa84bVJ0fQE3g1W9", "bebe": "price_1UlS7WBMLa84bVJ0aqwM5gDG", "assinatura": "price_1UlS7WBMLa84bVJ089S65lOB", "negocio": "price_1UlS7XBMLa84bVJ00JSF7ZWZ", "casal": "price_1UlS7XBMLa84bVJ0isKSQjbx", "familia": "price_1UlS7YBMLa84bVJ0AnbhDyAq", "compatibilidade_equipes": "price_1UlS7XBMLa84bVJ0eHqpPhVS", "diagnostico": "price_1UlS7YBMLa84bVJ0K1EtT9Jd"},
    "tr": {"express": "price_1UlS8EBMLa84bVJ0LAMSsK8Z", "completo": "price_1UlS8HBMLa84bVJ0Xf1d6mNa", "urna": "price_1UlS8IBMLa84bVJ0YnKHQcAe", "eleitoral": "price_1UlS8IBMLa84bVJ0PDZtQhYL", "vida": "price_1UlS8GBMLa84bVJ0gHmtG0HC", "ia": "price_1UlS8GBMLa84bVJ0iiLQUXMI", "nickname": "price_1UlS8EBMLa84bVJ0YQrryyuY", "nome_pet": "price_1UlS8FBMLa84bVJ0JCjmhRAz", "nome_dominio": "price_1UlS8FBMLa84bVJ0BXou42YZ", "nome_canal": "price_1UlS8FBMLa84bVJ0k4RJ3TE6", "nome_equipe": "price_1UlS8EBMLa84bVJ0OlAjtVz5", "nome_projeto": "price_1UlS8GBMLa84bVJ0YElI5nG6", "nome_evento": "price_1UlS8FBMLa84bVJ0jNJnj17v", "calendario": "price_1UlS8HBMLa84bVJ07oXD4Ql5", "imovel": "price_1UlS8HBMLa84bVJ0N2zABU6v", "nome_ong": "price_1UlS8IBMLa84bVJ0ihLWnzjn", "artistico": "price_1UlS8JBMLa84bVJ005cjuybQ", "bebe": "price_1UlS8JBMLa84bVJ0o6lnEQFV", "assinatura": "price_1UlS8JBMLa84bVJ07As1BgG1", "negocio": "price_1UlS8KBMLa84bVJ0XBr22GvW", "casal": "price_1UlS8KBMLa84bVJ0LDZPtdYQ", "familia": "price_1UlS8LBMLa84bVJ0YBDCE44S", "compatibilidade_equipes": "price_1UlS8KBMLa84bVJ0GB0LyWFo", "diagnostico": "price_1UlS8LBMLa84bVJ0aVtUvQN6"},
    "vi": {"express": "price_1UlS8LBMLa84bVJ0YueOp2aC", "completo": "price_1UlS8OBMLa84bVJ0aJePWffx", "urna": "price_1UlS8QBMLa84bVJ0c8xnNCTM", "eleitoral": "price_1UlS8PBMLa84bVJ0AqyHL5pP", "vida": "price_1UlS8OBMLa84bVJ0NEFgSjYz", "ia": "price_1UlS8OBMLa84bVJ0zliNYWK2", "nickname": "price_1UlS8MBMLa84bVJ0qZbWKG5w", "nome_pet": "price_1UlS8NBMLa84bVJ0Rf4aOLwy", "nome_dominio": "price_1UlS8NBMLa84bVJ0QUMDvNqx", "nome_canal": "price_1UlS8MBMLa84bVJ0jQGa1ezF", "nome_equipe": "price_1UlS8MBMLa84bVJ0KJB9eZGS", "nome_projeto": "price_1UlS8OBMLa84bVJ0JSsKnWU6", "nome_evento": "price_1UlS8NBMLa84bVJ0kPzS4yl5", "calendario": "price_1UlS8PBMLa84bVJ0DR7vdlXb", "imovel": "price_1UlS8PBMLa84bVJ0XXI3wy0q", "nome_ong": "price_1UlS8QBMLa84bVJ0dZRzkRSB", "artistico": "price_1UlS8RBMLa84bVJ0j3eXjADW", "bebe": "price_1UlS8QBMLa84bVJ0tpGGChkF", "assinatura": "price_1UlS8RBMLa84bVJ0todwDh8W", "negocio": "price_1UlS8SBMLa84bVJ0QSrgVw0y", "casal": "price_1UlS8RBMLa84bVJ0m0S9qVUi", "familia": "price_1UlS8TBMLa84bVJ0r628THny", "compatibilidade_equipes": "price_1UlS8SBMLa84bVJ0GSnqJhaW", "diagnostico": "price_1UlS8SBMLa84bVJ0egKknJfv"},
    "he": {"express": "price_1UlS7JBMLa84bVJ0gDcyIZnZ", "completo": "price_1UlS7MBMLa84bVJ0vxYXoADi", "urna": "price_1UlS7NBMLa84bVJ0fhEKEn0z", "eleitoral": "price_1UlS7NBMLa84bVJ0zws9BUJ0", "vida": "price_1UlS7MBMLa84bVJ0VU5cWFcl", "ia": "price_1UlS7MBMLa84bVJ0BnML0rCU", "nickname": "price_1UlS7JBMLa84bVJ0IiyXuU3R", "nome_pet": "price_1UlS7LBMLa84bVJ05ofrQqhg", "nome_dominio": "price_1UlS7KBMLa84bVJ0jMJyfM7p", "nome_canal": "price_1UlS7KBMLa84bVJ0jvepjNJR", "nome_equipe": "price_1UlS7KBMLa84bVJ0OACevIUZ", "nome_projeto": "price_1UlS7LBMLa84bVJ09q3DOAZx", "nome_evento": "price_1UlS7LBMLa84bVJ0kVqRWELK", "calendario": "price_1UlS7NBMLa84bVJ01KIVJcKa", "imovel": "price_1UlS7NBMLa84bVJ0yxASnHGp", "nome_ong": "price_1UlS7OBMLa84bVJ0tQcUPg8U", "artistico": "price_1UlS7PBMLa84bVJ0yN7YK1hB", "bebe": "price_1UlS7OBMLa84bVJ0YrgqyBP0", "assinatura": "price_1UlS7OBMLa84bVJ03TmSDEtI", "negocio": "price_1UlS7PBMLa84bVJ0Oa6tO9d2", "casal": "price_1UlS7PBMLa84bVJ0Hui3gXqN", "familia": "price_1UlS7QBMLa84bVJ02LSc9RVt", "compatibilidade_equipes": "price_1UlS7QBMLa84bVJ0f5Uw52OS", "diagnostico": "price_1UlS7QBMLa84bVJ0dKdBdQO7"},
    "ar": {"express": "price_1UlS6oBMLa84bVJ0mXXpYzcZ", "completo": "price_1UlS6rBMLa84bVJ0eRix3BM7", "urna": "price_1UlS6sBMLa84bVJ0lc0Hm2kI", "eleitoral": "price_1UlS6sBMLa84bVJ02OpfpOTi", "vida": "price_1UlS6rBMLa84bVJ0KK5qEtwI", "ia": "price_1UlS6qBMLa84bVJ0paYglADp", "nickname": "price_1UlS6oBMLa84bVJ0u3TpUoKO", "nome_pet": "price_1UlS6qBMLa84bVJ0DkRSamx4", "nome_dominio": "price_1UlS6pBMLa84bVJ0UmzdOMOh", "nome_canal": "price_1UlS6pBMLa84bVJ0rQtPUTs3", "nome_equipe": "price_1UlS6oBMLa84bVJ09LLwa6bq", "nome_projeto": "price_1UlS6qBMLa84bVJ0KKk5cJtJ", "nome_evento": "price_1UlS6pBMLa84bVJ0AFPZhX48", "calendario": "price_1UlS6rBMLa84bVJ0tQgwFkOM", "imovel": "price_1UlS6sBMLa84bVJ0TqIj1OyZ", "nome_ong": "price_1UlS6tBMLa84bVJ0O3qeZvi0", "artistico": "price_1UlS6uBMLa84bVJ0vFgcpeNt", "bebe": "price_1UlS6tBMLa84bVJ06wvjL7E4", "assinatura": "price_1UlS6tBMLa84bVJ0URZWsJcn", "negocio": "price_1UlS6uBMLa84bVJ0vYG1UJ4j", "casal": "price_1UlS6uBMLa84bVJ0qEYJoSIr", "familia": "price_1UlS6vBMLa84bVJ0O42vs4Rg", "compatibilidade_equipes": "price_1UlS6vBMLa84bVJ0YxgT14eT", "diagnostico": "price_1UlS6vBMLa84bVJ0LxUykvsY"},
}

PRODUTO_TARGET = {
    "express": "calculadora", "vida": "produtos", "completo": "calculadora",
    "ia": "produtos", "urna": "form-urna", "eleitoral": "form-eleitoral",
    "imovel": "produtos", "calendario": "produtos", "artistico": "produtos",
    "bebe": "produtos", "assinatura": "produtos", "negocio": "produtos",
    "casal": "produtos", "familia": "produtos", "coletivo": "corporativo",
    "compatibilidade_equipes": "produtos",   # ← NOVO 24º produto (mesmo padrão de casal/família)
    "nome_pet": "calculadora", "nickname": "calculadora", "nome_dominio": "calculadora",
    "nome_canal": "calculadora", "nome_equipe": "calculadora", "nome_ong": "calculadora",
    "nome_projeto": "calculadora", "nome_evento": "calculadora"
}

# ===== ALIAS PARA COMPATIBILIDADE (checkout coletivo) =====
PRODUCT_NAMES = PRODUTOS

# ===== MODELOS PYDANTIC =====
class PayReq(BaseModel):
    nome: str
    nascimento: str
    email: Optional[str] = ""
    lang: str = "pt"

class UrnaPayReq(BaseModel):
    nome_completo: str
    nome_urna: str = ""
    email: Optional[str] = ""
    lang: str = "pt"
    cargo: str = "vereador"
    genero: str = "masculino"
    energia: str = ""
    nome1: str = ""
    nome2: str = ""
    nome3: str = ""
    nome4: str = ""
    nome5: str = ""

class EleitoralPayReq(BaseModel):
    nome_completo: str
    numero: str
    email: Optional[str] = ""
    lang: str = "pt"
    cargo: str = "vereador"

class SugestaoReq(BaseModel):
    nome: str
    email: Optional[str] = ""
    mensagem: str

class BonusReq(BaseModel):
    nome: str
    email: Optional[str] = ""
    motivo: str

class NegociacaoReq(BaseModel):
    nome: str
    empresa: str = ""
    email: str
    quantidade: str = ""
    mensagem: str = ""

class AtivarBonusReq(BaseModel):
    codigo: str

class ReenviarBonusReq(BaseModel):
    pedido: str
    email: str
    empresa: Optional[str] = ""

class BannerContrato(BaseModel):
    id: str
    marca: str
    url_anunciante: str
    imagem_url: str
    escopo: str  # "pais", "continente" ou "mundo"
    pais: str = ""
    continente: str = ""
    posicao: str = "topo"  # topo, lateral, central
    tipo: str = "fixo"     # fixo ou temporario
    data_inicio: str = ""
    data_fim: str = ""
    ativo: bool = True

# ===== CONSTANTES DE ESTILO (PDFs) =====
GOLD = colors.HexColor("#B8860B")
LGRAY = colors.HexColor("#f0f0f0")
DARK = colors.HexColor("#222")
GRAY = colors.HexColor("#888")
FONTE = "Helvetica"
FN = "Helvetica-Bold"

def estilo(tam, bold, cor, alinh=TA_LEFT, antes=0, depois=0, fonte=None, lang="pt"):
    regular, negrito = _fonte_do_idioma(lang)
    fn = fonte or (negrito if bold else regular)
    if lang in IDIOMAS_RTL and alinh == TA_LEFT:
        alinh = TA_RIGHT
    return ParagraphStyle(
        "estilo", fontName=fn, fontSize=tam, textColor=cor,
        alignment=alinh, spaceBefore=antes, spaceAfter=depois,
        leading=tam * 1.4
    )


CARGO_INFO = {
    "vereador": {"label": "Vereador"},
    "dep_estadual": {"label": "Deputado Estadual"},
    "dep_federal": {"label": "Deputado Federal"},
    "senador": {"label": "Senador"},
}

ENERGIAS = {
    1: "Iniciativa", 2: "Sensibilidade", 3: "Brilho",
    4: "Estrutura", 5: "Desejo", 6: "Espiritualidade",
    7: "Sabedoria", 8: "Poder", 9: "Maturidade",
}

# ===== ENERGIAS POR PRODUTO =====
# Ideal (★): padrão pré-selecionado, mas o cliente SEMPRE pode mudar
# Chaves seguem os IDs reais usados no frontend (produtos.html/app.js)
IDEAL_ENERGIA = {
    "urna": "8",        # Validação Nome de Urna (poder)
    "eleitoral": "8",   # Número Eleitoral (poder)
    "artistico": "2",   # Validação Nome Artístico (cooperação, expressão)
    "nome_ong": "6",    # ONG, Instituto, Associação, Fundação (amor altruísta)
    "assinatura": "8",  # Validação de Assinaturas (poder)
    "negocio": "8",     # Nome para Negócio/Produto (poder)
    "ia": "8",          # Pesquisa IA de Nomes (poder/assertividade)
    "bebe": "8",        # Planejamento Nome de Bebê (poder/afirmação)
    "nome_pet": "5",    # Nome do Pet (afeto, sensibilidade)
    "nickname": "8",    # Nickname Digital (presença, autoridade)
    "nome_dominio": "8",# Nome do Domínio (marca forte)
    "nome_canal": "8",  # Nome do Canal (alcance, autoridade)
    "nome_equipe": "8", # Nome da Equipe (união de propósito)
    "nome_projeto": "8",# Nome do Projeto (execução, força)
    "nome_evento": "3", # Nome do Evento (expressão, brilho)
}

ROTULOS_PDF = {
    'pt': {'numero': 'Número', 'valor': 'Valor', 'life_path': 'Caminho de Vida', 'expression': 'Expressão', 'soul_urge': 'Impulso da Alma', 'personality': 'Personalidade', 'destiny': 'Destino'},
    'en': {'numero': 'Number', 'valor': 'Value', 'life_path': 'Life Path', 'expression': 'Expression', 'soul_urge': 'Soul Urge', 'personality': 'Personality', 'destiny': 'Destiny'},
    'es': {'numero': 'Número', 'valor': 'Valor', 'life_path': 'Camino de Vida', 'expression': 'Expresión', 'soul_urge': 'Impulso del Alma', 'personality': 'Personalidad', 'destiny': 'Destino'},
    'it': {'numero': 'Numero', 'valor': 'Valore', 'life_path': 'Sentiero di Vita', 'expression': 'Espressione', 'soul_urge': 'Impulso dell Anima', 'personality': 'Personalità', 'destiny': 'Destino'},
    'fr': {'numero': 'Numéro', 'valor': 'Valeur', 'life_path': 'Chemin de Vie', 'expression': 'Expression', 'soul_urge': 'Impulsion de l Âme', 'personality': 'Personnalité', 'destiny': 'Destinée'},
    'de': {'numero': 'Zahl', 'valor': 'Wert', 'life_path': 'Lebensweg', 'expression': 'Ausdruck', 'soul_urge': 'Seelenimpuls', 'personality': 'Persönlichkeit', 'destiny': 'Schicksal'},
    'ja': {'numero': '数', 'valor': '値', 'life_path': 'ライフパス', 'expression': '表現数', 'soul_urge': '魂の欲求', 'personality': '個性数', 'destiny': '運命数'},
    'zh': {'numero': '数字', 'valor': '数值', 'life_path': '生命路径数', 'expression': '表达数', 'soul_urge': '灵魂数', 'personality': '个性数', 'destiny': '命数'},
    'ru': {'numero': 'Число', 'valor': 'Значение', 'life_path': 'Число жизненного пути', 'expression': 'Число выражения', 'soul_urge': 'Число души', 'personality': 'Число личности', 'destiny': 'Число судьбы'},
    'he': {'numero': 'מספר', 'valor': 'ערך', 'life_path': 'מספר דרך החיים', 'expression': 'מספר הבעה', 'soul_urge': 'מספר הנשמה', 'personality': 'מספר האישיות', 'destiny': 'מספר הגורל'},
    'ar': {'numero': 'الرقم', 'valor': 'القيمة', 'life_path': 'رقم مسار الحياة', 'expression': 'رقم التعبير', 'soul_urge': 'رقم الروح', 'personality': 'رقم الشخصية', 'destiny': 'رقم القدر'},
    'id': {'numero': 'Angka', 'valor': 'Nilai', 'life_path': 'Jalur Kehidupan', 'expression': 'Ekspresi', 'soul_urge': 'Panggilan Jiwa', 'personality': 'Kepribadian', 'destiny': 'Takdir'},
    'tr': {'numero': 'Sayı', 'valor': 'Değer', 'life_path': 'Yaşam Yolu', 'expression': 'İfade', 'soul_urge': 'Ruh Arzusu', 'personality': 'Kişilik', 'destiny': 'Kader'},
    'vi': {'numero': 'Số', 'valor': 'Giá trị', 'life_path': 'Đường đời', 'expression': 'Biểu hiện', 'soul_urge': 'Khát vọng tâm hồn', 'personality': 'Tính cách', 'destiny': 'Số mệnh'},
}

# Fixa (sem seletor): energia gravada no metadata para o PDF usar na explicação.
# O GRAU DE COMPATIBILIDADE de casal/família continua vindo SOMENTE da tabela Cissay.
# Aqui o 5 alimenta a camada textual (energia 5 = campo afetivo, paixão, envolvimento).
ENERGIA_FIXA = {
    "casal": "5",    # Mapa do Casal: energia 5 para explicação afetiva
    "familia": "5",  # Mapa Família Premium: idem
}

# ===== GERADOR DE PDF (usa gerador_pdf.py se existir; senão fallback interno) =====
def _gerar_pdf_local(prod, data, lang, nome, bd, dado=""):
    """Último recurso: PDF mínimo, SEM texto inventado.

    RUÍDO REMOVIDO (08/12): esta função montava um PDF paralelo com rótulos
    fixos em PORTUGUÊS ("Forma:", "Cor:", "Sentido:", "(c) A1ELOS") e uma
    tabela própria. Se o gerador principal falhasse, o cliente em árabe ou
    japonês recebia um documento meio em português — e com um layout que não
    é o do produto. Agora tenta o caminho real (pdf_service) e, se nem isso
    existir, entrega um aviso curto no idioma certo, sem fingir ser o relatório.
    """
    # 1) tenta o gerador canônico de produtos
    try:
        import pdf_service as _ps
        _fn = getattr(_ps, "pdf_produto", None)
        if _fn:
            _p = _fn(prod, data or {}, nome or "", bd or "", lang or "pt", dado or "")
            if _p and os.path.exists(_p):
                return _p
    except Exception as _e:
        logger.error("fallback pdf_service (%s): %s", prod, _e)

    # 2) aviso mínimo, no idioma, sem inventar conteúdo de produto
    from reportlab.pdfgen import canvas as _cv
    from reportlab.lib.pagesizes import A4 as _A4
    from fontes import fonte_para as _fp
    _path = os.path.join(tempfile.gettempdir(),
                         "aviso_%s_%s.pdf" % (prod, uuid.uuid4().hex[:8]))
    _aviso = {
        "pt": "Não foi possível gerar este relatório agora. Fale com o suporte informando o código abaixo.",
        "en": "We could not generate this report right now. Please contact support with the code below.",
        "es": "No fue posible generar este informe ahora. Contacte al soporte con el código de abajo.",
        "it": "Non è stato possibile generare questo rapporto ora. Contatti il supporto con il codice sotto.",
        "fr": "Impossible de générer ce rapport maintenant. Contactez le support avec le code ci-dessous.",
        "de": "Dieser Bericht konnte gerade nicht erstellt werden. Kontaktieren Sie den Support mit dem Code unten.",
        "ja": "現在このレポートを生成できませんでした。下のコードを添えてサポートにご連絡ください。",
        "zh": "目前无法生成此报告。请携带下方代码联系支持。",
        "ru": "Не удалось создать отчёт. Обратитесь в поддержку, указав код ниже.",
        "he": "לא ניתן היה להפיק את הדוח כעת. פנו לתמיכה עם הקוד שלמטה.",
        "ar": "تعذر إنشاء هذا التقرير الآن. يرجى التواصل مع الدعم مع الرمز أدناه.",
        "id": "Laporan ini tidak dapat dibuat sekarang. Hubungi dukungan dengan kode di bawah.",
        "tr": "Bu rapor şu anda oluşturulamadı. Aşağıdaki kodla destek ekibine ulaşın.",
        "vi": "Không thể tạo báo cáo này ngay bây giờ. Vui lòng liên hệ hỗ trợ với mã bên dưới.",
    }
    _txt = _aviso.get(lang or "pt", _aviso["pt"])
    _fr, _fb = _fp(lang or "pt")
    c = _cv.Canvas(_path, pagesize=_A4)
    c.setFont(_fb, 14)
    c.drawString(50, _A4[1] - 80, "A1ELOS")
    c.setFont(_fr, 10)
    _y = _A4[1] - 120
    for _linha in _txt.split(". "):
        c.drawString(50, _y, _linha.strip()[:96])
        _y -= 16
    c.setFont(_fr, 8)
    c.drawString(50, 60, "ref: %s" % uuid.uuid4().hex[:10].upper())
    c.showPage()
    c.save()
    return _path


# ===== DISPATCHER GERAR_PDF (restaurado 07/11/2026 — era perdido na edicao) =====
def gerar_pdf(prod, data, lang, nome, bd, dado="",
              dado2="", dado3="", energia=0, tipo="", sexo=""):
    pf = None
    try:
        import gerador_pdf
        try:
            pf = gerador_pdf.gerar_pdf(prod, data, lang, nome, bd, dado,
                                       dado2=dado2, dado3=dado3,
                                       energia=energia, tipo=tipo, sexo=sexo)
        except TypeError:
            pf = gerador_pdf.gerar_pdf(prod, data, lang, nome, bd, dado)
    except Exception as e:
        logger.error("gerador_pdf falhou em %s: %s", prod, e)
        pf = None
    if pf and os.path.exists(pf):
        return pf
    return _gerar_pdf_local(prod, data, lang, nome, bd, dado)

NOTA_SIGILO = {
    # Português
    "pt": ("DOCUMENTO EXCLUSIVO E CONFIDENCIAL",
           "Este material foi gerado exclusivamente para você, apenas para os seus olhos. "
           "A A1ELOS não armazena cópias deste documento em seus servidores. "
           "Se perdê-lo, será necessário gerar um novo — não haverá cópia para recuperar."),
    # Inglês
    "en": ("EXCLUSIVE AND CONFIDENTIAL DOCUMENT",
           "This material was generated exclusively for you, for your eyes only. "
           "A1ELOS does not store copies of this document on its servers. "
           "If lost, a new one must be generated — there will be no copy to recover."),
    # Espanhol
    "es": ("DOCUMENTO EXCLUSIVO Y CONFIDENCIAL",
           "Este material fue generado exclusivamente para usted, solo para sus ojos. "
           "A1ELOS no almacena copias de este documento en sus servidores. "
           "Si lo pierde, deberá generar uno nuevo — no habrá copia para recuperar."),
    # Italiano
    "it": ("DOCUMENTO ESCLUSIVO E RISERVATO",
           "Questo materiale è stato generato esclusivamente per lei, solo per i suoi occhi. "
           "A1ELOS non archivia copie di questo documento sui propri server. "
           "Se lo perde, sarà necessario generarne uno nuovo — non ci sarà copia da recuperare."),
    # Francês
    "fr": ("DOCUMENT EXCLUSIF ET CONFIDENTIEL",
           "Ce document a été généré exclusivement pour vous, uniquement pour vos yeux. "
           "A1ELOS ne stocke aucune copie de ce document sur ses serveurs. "
           "En cas de perte, un nouveau document devra être généré — aucune copie ne pourra être récupérée."),
    # Alemão
    "de": ("EXKLUSIVES UND VERTRAULICHES DOKUMENT",
           "Dieses Material wurde ausschließlich für Sie erstellt, nur für Ihre Augen. "
           "A1ELOS speichert keine Kopien dieses Dokuments auf seinen Servern. "
           "Bei Verlust muss ein neues Dokument erstellt werden — es wird keine Kopie zur Wiederherstellung geben."),
    # Japonês
    "ja": ("専用機密文書",
           "この資料はお客様一人のために特別に作成されました。お客様だけのものです。"
           "A1ELOSはこの文書のコピーをサーバーに保存しません。"
           "紛失した場合は新しく作成し直す必要があります。復元用のコピーは存在しません。"),
    # Chinês
    "zh": ("专属机密文件",
           "本资料专为您一人生成，仅供您本人查阅。"
           "A1ELOS不会在服务器上存储本文件的任何副本。"
           "如若遗失，需重新生成——将没有任何副本可供恢复。"),
    # Russo
    "ru": ("ЭКСКЛЮЗИВНЫЙ И КОНФИДЕНЦИАЛЬНЫЙ ДОКУМЕНТ",
           "Этот материал был подготовлен исключительно для вас и только для ваших глаз. "
           "A1ELOS не хранит копии этого документа на своих серверах. "
           "В случае утери потребуется создать новый документ — восстановить копию будет невозможно."),
    # Hebraico
    "he": ("מסמך בלעדי וחסוי",
           "חומר זה הופק במיוחד עבורך, לעיניך בלבד. "
           "A1ELOS אינה שומרת עותקים של מסמך זה בשרתיה. "
           "אם תאבד אותו, יהיה צורך להפיק מסמך חדש — לא תהיה עותק לשחזור."),
    # Árabe
    "ar": ("وثيقة حصرية وسرية",
           "تم إنشاء هذه المادة خصيصًا لك، لعينيك وحدك. "
           "لا تحتفظ A1ELOS بنسخ من هذه الوثيقة على خوادمها. "
           "إذا فقدتها، فسيكون من الضروري إنشاء وثيقة جديدة — لن توجد نسخة يمكن استعادتها."),
    # Indonésio
    "id": ("DOKUMEN EKSKLUSIF DAN RAHASIA",
           "Materi ini dibuat secara eksklusif untuk Anda, hanya untuk mata Anda sendiri. "
           "A1ELOS tidak menyimpan salinan dokumen ini di servernya. "
           "Jika hilang, dokumen baru harus dibuat — tidak akan ada salinan untuk dipulihkan."),
    # Turco
    "tr": ("ÖZEL VE GİZLİ BELGE",
           "Bu materyal yalnızca sizin için, yalnızca sizin gözleriniz için oluşturuldu. "
           "A1ELOS bu belgenin kopyalarını sunucularında saklamaz. "
           "Kaybederseniz yeni bir belge oluşturulması gerekecektir — kurtarılacak bir kopya olmayacaktır."),
    # Vietnamita
    "vi": ("TÀI LIỆU ĐỘC QUYỀN VÀ BÍ MẬT",
           "Tài liệu này được tạo riêng cho bạn, chỉ dành cho mắt của bạn. "
           "A1ELOS không lưu trữ bất kỳ bản sao nào của tài liệu này trên máy chủ của mình. "
           "Nếu thất lạc, bạn sẽ cần tạo tài liệu mới — sẽ không có bản sao nào để khôi phục."),
}
RTL = {'he', 'ar'}

# ===== Tradução da página de confirmação (14 idiomas) =====
PAG_SUCESSO_TRAD = {
    "pt": {"titulo": "✅ Confirmado!", "ola": "Olá", "gerado": "foi gerado.",
           "btn": "📥 BAIXAR PDF", "voltar": "Voltar",
           "escaneie": "Ou escaneie (ou clique) para abrir o documento", "baixar2": "⬇️ Baixar PDF"},
    "en": {"titulo": "✅ Confirmed!", "ola": "Hello", "gerado": "has been generated.",
           "btn": "📥 DOWNLOAD PDF", "voltar": "Back",
           "escaneie": "Or scan (or click) to open the document", "baixar2": "⬇️ Download PDF"},
    "es": {"titulo": "✅ ¡Confirmado!", "ola": "Hola", "gerado": "fue generado.",
           "btn": "📥 DESCARGAR PDF", "voltar": "Volver",
           "escaneie": "O escanee (o haga clic) para abrir el documento", "baixar2": "⬇️ Descargar PDF"},
    "it": {"titulo": "✅ Confermato!", "ola": "Ciao", "gerado": "è stato generato.",
           "btn": "📥 SCARICA PDF", "voltar": "Indietro",
           "escaneie": "Oppure scansiona (o clicca) per aprire il documento", "baixar2": "⬇️ Scarica PDF"},
    "fr": {"titulo": "✅ Confirmé !", "ola": "Bonjour", "gerado": "a été généré.",
           "btn": "📥 TÉLÉCHARGER PDF", "voltar": "Retour", 
           "escaneie": "Ou scannez (ou cliquez) pour ouvrir le document", "baixar2": "⬇️ Télécharger PDF"},
    "de": {"titulo": "✅ Bestätigt!", "ola": "Hallo", "gerado": "wurde erstellt.",
           "btn": "📥 PDF HERUNTERLADEN", "voltar": "Zurück",
           "escaneie": "Oder scannen (oder klicken), um das Dokument zu öffnen", "baixar2": "⬇️ PDF herunterladen"},
    "ja": {"titulo": "✅ 確認されました！", "ola": "", "gerado": "が生成されました。",
           "btn": "📥 PDFをダウンロード", "voltar": "戻る",
           "escaneie": "スキャンまたはクリックでドキュメントを開く", "baixar2": "⬇️ PDFをダウンロード"},
    "zh": {"titulo": "✅ 已确认！", "ola": "您好", "gerado": "已生成。",
           "btn": "📥 下载PDF", "voltar": "返回",
           "escaneie": "或扫描（或点击）以打开文档", "baixar2": "⬇️ 下载PDF"},
    "ru": {"titulo": "✅ Подтверждено!", "ola": "Здравствуйте", "gerado": "сгенерирован.",
           "btn": "📥 СКАЧАТЬ PDF", "voltar": "Назад",
           "escaneie": "Или отсканируйте (или нажмите), чтобы открыть документ", "baixar2": "⬇️ Скачать PDF"},
    "id": {"titulo": "✅ Dikonfirmasi!", "ola": "Halo", "gerado": "telah dibuat.",
           "btn": "📥 UNDUH PDF", "voltar": "Kembali",
           "escaneie": "Atau pindai (atau klik) untuk membuka dokumen", "baixar2": "⬇️ Unduh PDF"},
    "tr": {"titulo": "✅ Onaylandı!", "ola": "Merhaba", "gerado": "oluşturuldu.",
           "btn": "📥 PDF İNDİR", "voltar": "Geri",
           "escaneie": "Belgeyi açmak için tarayın (veya tıklayın)", "baixar2": "⬇️ PDF İndir"},
    "vi": {"titulo": "✅ Đã xác nhận!", "ola": "Xin chào", "gerado": "đã được tạo.",
           "btn": "📥 TẢI PDF", "voltar": "Quay lại",
           "escaneie": "Hoặc quét (hoặc nhấp) để mở tài liệu", "baixar2": "⬇️ Tải PDF"},
    "he": {"titulo": "✅ אושר!", "ola": "שלום", "gerado": "הופק.",
           "btn": "📥 הורד PDF", "voltar": "חזרה",
           "escaneie": "או סרוק (או לחץ) לפתיחת המסמך", "baixar2": "⬇️ הורד PDF"},
    "ar": {"titulo": "✅ تم التأكيد!", "ola": "مرحباً", "gerado": "تم إنشاؤه.",
           "btn": "📥 تحميل PDF", "voltar": "رجوع",
           "escaneie": "أو امسح (أو انقر) لفتح المستند", "baixar2": "⬇️ تحميل PDF"},
}

def _pagina_sucesso_local(pdf_path, nome, prod_nome, lang="pt", nome_arq="",
                          url_pdf="", codigos_bonus=None, url_codigos=""):
    b64 = ""
    T2 = PAG_SUCESSO_TRAD.get(lang, PAG_SUCESSO_TRAD["pt"])
    if pdf_path and os.path.exists(pdf_path):
        with open(pdf_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
    btn = ""
    if url_pdf:
        # URL real: o navegador reconhece a origem e não bloqueia a verificação
        btn = (f'<a href="{url_pdf}?download=1" '
               f'style="display:inline-block;padding:18px 50px;background:#C9A94E;color:#000;'
               f'text-decoration:none;border-radius:50px;font-weight:700;font-size:1.2rem;margin:25px 0">{T2["btn"]}</a>')
    elif b64:
        # fallback para rotas sem URL (urna, eleitoral)
        btn = (f'<a href="data:application/pdf;base64,{b64}" download="A1ELOS_{prod_nome}.pdf" '
               f'style="display:inline-block;padding:18px 50px;background:#C9A94E;color:#000;'
               f'text-decoration:none;border-radius:50px;font-weight:700;font-size:1.2rem;margin:25px 0">{T2["btn"]}</a>')
    t, txt = NOTA_SIGILO.get(lang, NOTA_SIGILO["pt"])
    dir_attr = ' dir="rtl"' if lang in RTL else ''
    nota = (f'<div style="max-width:560px;margin:38px auto 0;padding:20px 24px;'
            f'border:1px solid #C9A94E55;border-left:3px solid #C9A94E;'
            f'border-radius:6px;background:#141414;text-align:left">'
            f'<p style="color:#C9A94E;font-size:.75rem;letter-spacing:.14em;'
            f'font-weight:700;margin:0 0 10px">{t}</p>'
            f'<p{dir_attr} style="color:#b8b8b8;font-size:.9rem;line-height:1.65;margin:0">{txt}</p></div>')

    # CODIGOS DE BONUS NA TELA (09/12): o Render Free bloqueia as portas de
    # SMTP, entao o e-mail pode nao sair. Os codigos sao gravados no banco
    # ANTES do envio, mas o comprador so os via por e-mail: pagava, nao
    # recebia e precisava pedir reenvio. Agora aparecem na pagina de sucesso,
    # que o e-mail passe ou nao.
    _bonus_html = ""
    if codigos_bonus:
        _itens_b = "".join(
            f'<li style="margin:6px 0;font-family:monospace;font-size:1.05rem;'
            f'color:#C9A94E;letter-spacing:.06em">{c}</li>'
            for c in codigos_bonus)
        _bonus_html = (
            f'<div style="max-width:560px;background:#151515;border:1px solid #C9A94E;'
            f'border-radius:10px;padding:18px 24px;margin:24px auto 0;text-align:left">'
            f'<p style="color:#C9A94E;font-size:.75rem;letter-spacing:.14em;'
            f'font-weight:700;margin:0 0 10px">SEUS CÓDIGOS DE BÔNUS</p>'
            f'<ul style="margin:0;padding-left:20px">{_itens_b}</ul>'
            f'<p style="color:#b8b8b8;font-size:.8rem;margin:12px 0 0">'
            f'Guarde esta página: cada código é de uso único.</p>'
            + (f'<p style="margin:14px 0 0"><a href="{url_codigos}?download=1" '
               f'style="display:inline-block;padding:10px 22px;background:#C9A94E;'
               f'color:#000;text-decoration:none;border-radius:24px;font-weight:700;'
               f'font-size:.95rem">Baixar os códigos em PDF para imprimir</a></p>'
               if url_codigos else '')
            + '</div>')
    beacon = ""
    if nome_arq:
        beacon = (
            '<script>window.addEventListener("beforeunload",function(){'
            'navigator.sendBeacon("/api/sessao-encerrada",'
            'new Blob([JSON.stringify({arq:"' + nome_arq + '"}),'
            '{type:"application/json"}]))});</script>'
        )
    saudacao = f'{T2["ola"]} <b>{nome}</b>, seu {prod_nome} {T2["gerado"]}' if T2["ola"] \
               else f'<b>{nome}</b>様の{prod_nome}{T2["gerado"]}'
    return (f'<html><body style="background:#0a0a0a;color:#fff;text-align:center;padding:40px;'
            f'font-family:sans-serif"><h1 style="color:#C9A94E">{T2["titulo"]}</h1>'
            f'<p>{saudacao}</p>{btn}{_bonus_html}{nota}{beacon}'
            f'<a href="/" style="color:#C9A94E">{T2["voltar"]}</a></body></html>')

pagina_sucesso = _pagina_sucesso_local

DIR_RELATORIOS = os.path.join(STATIC_DIR, "relatorios")
ARQ_TTL_MINUTOS = 30
os.makedirs(DIR_RELATORIOS, exist_ok=True)

def _limpar_expirados() -> int:
    """Remove PDFs e PNGs mais velhos que o TTL. Rede de segurança do sendBeacon."""
    agora, removidos = time.time(), 0
    if not os.path.isdir(DIR_RELATORIOS):
        return 0
    for arq in os.listdir(DIR_RELATORIOS):
        if not arq.lower().endswith((".pdf", ".png")):
            continue
        try:
            caminho = os.path.join(DIR_RELATORIOS, arq)
            if agora - os.path.getmtime(caminho) > ARQ_TTL_MINUTOS * 60:
                os.remove(caminho)
                removidos += 1
        except Exception:
            pass
    if removidos:
        logger.info(f"Limpeza TTL: {removidos} arquivo(s) removido(s)")
    return removidos

def _apagar_agora(nome_arq: str) -> bool:
    """Apaga um arquivo específico, com proteção contra path traversal."""
    if not nome_arq or ".." in nome_arq or "/" in nome_arq or "\\" in nome_arq:
        return False
    try:
        caminho = os.path.join(DIR_RELATORIOS, nome_arq)
        if os.path.isfile(caminho):
            os.remove(caminho)
            return True
    except Exception as e:
        logger.error(f"Apagar {nome_arq}: {e}")
    return False

@app.post("/api/sessao-encerrada")
async def sessao_encerrada(request: Request):
    try:
        body = await request.json()
        if _apagar_agora(body.get("arq", "")):
            logger.info(f"Apagado ao encerrar: {body.get('arq')}")
    except Exception:
        pass
    return {"ok": True}

# ===== EMAIL SIMPLES =====
def _enviar_email_api_http(destinatario, assunto, corpo):
    """API HTTP de e-mail (Resend) — porta 443, HTTPS.

    POR QUE ISTO EXISTE (09/12): o Render Free bloqueia saida nas portas 25,
    465, 587 e 2525 desde 16/09/2025. Medido: todas dao timeout, com qualquer
    senha e qualquer servidor. Nao era credencial — era a rede. A API manda
    por HTTPS na 443, que ninguem bloqueia, e o plano gratuito do Resend
    cobre 3.000 e-mails por mes (100 por dia).

    Sem RESEND_API_KEY a funcao devolve False e o envio cai no SMTP, para o
    dia em que a hospedagem mudar.
    """
    chave = os.getenv("RESEND_API_KEY", "").strip()
    if not chave:
        return False
    _rem = os.getenv("EMAIL_FROM") or FROM_EMAIL
    if "<" not in _rem:
        _rem = "A1ELOS <%s>" % _rem
    try:
        import httpx
    except Exception:
        try:
            import requests as httpx  # type: ignore
        except Exception:
            logger.error("email: nem httpx nem requests disponiveis")
            return False
    try:
        r = httpx.post(
            "https://api.resend.com/emails",
            headers={"Authorization": "Bearer " + chave,
                     "Content-Type": "application/json"},
            json={"from": _rem, "to": [destinatario],
                  "subject": assunto, "text": corpo},
            timeout=15)
        if getattr(r, "status_code", 0) in (200, 201):
            logger.info("email: entregue pela API HTTP para %s", destinatario)
            return True
        logger.error("email: API respondeu %s %s",
                     getattr(r, "status_code", "?"), str(getattr(r, "text", ""))[:200])
        return False
    except Exception as e:
        logger.error("email: falha na API HTTP: %s", e)
        return False


_ULTIMO_ERRO_EMAIL = ""


def _enviar_email_brevo(destinatario, assunto, corpo):
    """API HTTP da Brevo — painel em PORTUGUES, gratis 300 e-mails/dia.

    POR QUE A BREVO E NAO A RESEND (09/12): o Antonio nao le ingles e estava
    apanhando do painel da Resend. A Brevo tem a interface inteira traduzida e
    o mesmo caminho por HTTPS na porta 443, que o Render Free nao bloqueia.
    """
    global _ULTIMO_ERRO_EMAIL
    chave = os.getenv("BREVO_API_KEY", "").strip()
    if not chave:
        return False
    _rem = os.getenv("EMAIL_FROM") or FROM_EMAIL
    _nome = "A1ELOS"
    if "<" in _rem:
        try:
            _nome, _rem = _rem.split("<")
            _rem = _rem.replace(">", "").strip()
            _nome = _nome.strip() or "A1ELOS"
        except Exception:
            _rem = FROM_EMAIL
    try:
        import httpx
    except Exception:
        try:
            import requests as httpx  # type: ignore
        except Exception:
            logger.error("email: nem httpx nem requests disponiveis")
            return False
    try:
        r = httpx.post(
            "https://api.brevo.com/v3/smtp/email",
            headers={"api-key": chave, "accept": "application/json",
                     "Content-Type": "application/json"},
            json={"sender": {"name": _nome, "email": _rem},
                  "to": [{"email": destinatario}],
                  "subject": assunto, "textContent": corpo},
            timeout=15)
        if getattr(r, "status_code", 0) in (200, 201, 202):
            logger.info("email: entregue pela Brevo para %s", destinatario)
            return True
        _err = "Brevo %s: %s" % (getattr(r, "status_code", "?"),
                                 str(getattr(r, "text", ""))[:300])
        logger.error("email: %s", _err)
        _ULTIMO_ERRO_EMAIL = _err
        return False
    except Exception as e:
        logger.error("email: falha na Brevo: %s", e)
        _ULTIMO_ERRO_EMAIL = "%s: %s" % (type(e).__name__, e)
        return False


def _enviar_email_simples(destinatario, assunto, corpo):
    # Ordem: Brevo (painel em portugues) -> Resend -> SMTP. Os dois primeiros
    # vao por HTTPS na 443, que o Render Free nao bloqueia; o SMTP fica de
    # reserva para o dia em que a hospedagem liberar as portas.
    if os.getenv("BREVO_API_KEY", "").strip():
        if _enviar_email_brevo(destinatario, assunto, corpo):
            return True
    if os.getenv("RESEND_API_KEY", "").strip():
        if _enviar_email_api_http(destinatario, assunto, corpo):
            return True

    # 1) API HTTP primeiro, quando configurada: e o caminho que funciona em
    #    hospedagem que bloqueia SMTP (o caso do Render Free).
    if os.getenv("RESEND_API_KEY", "").strip():
        if _enviar_email_api_http(destinatario, assunto, corpo):
            return True
    try:
        msg = MIMEMultipart()
        _from = FROM_EMAIL
        # display name amigavel sem quebrar a autenticacao do Gmail
        if "@" in _from and "<" not in _from:
            _from = "A1ELOS <%s>" % _from
        msg["From"] = _from
        msg["To"] = destinatario
        msg["Subject"] = assunto
        msg.attach(MIMEText(corpo, "plain", "utf-8"))
        # SMTP — mantido para quando a hospedagem liberar as portas.
        _senha = os.getenv("SMTP_PASS") or os.getenv("SMTP_PASSWORD")
        _usuario = os.getenv("SMTP_USER") or os.getenv("SMTP_USERNAME")
        _host = os.getenv("SMTP_HOST") or "email-ssl.com.br"
        _porta = int(os.getenv("SMTP_PORT") or "465")
        # UMA tentativa so: com varias alternativas cada envio gastava 90 s em
        # timeouts (medido em 09/12) e a pagina do cliente nunca terminava.
        _cands = [(_host, _porta)]
        if os.getenv("SMTP_FALLBACK", "") == "1":
            for _h, _p in (("email-ssl.com.br", 465),
                           ("smtp.locaweb.com.br", 587),
                           ("smtplw.com.br", 587)):
                if (_h, _p) not in _cands:
                    _cands.append((_h, _p))
        _erro = None
        for _h, _p in _cands:
            try:
                # 465 = SSL implicito; 587/25 = starttls
                if _p == 465:
                    with smtplib.SMTP_SSL(_h, _p, timeout=8) as s:
                        s.login(_usuario, _senha)
                        s.send_message(msg)
                else:
                    with smtplib.SMTP(_h, _p, timeout=8) as s:
                        s.starttls()
                        s.login(_usuario, _senha)
                        s.send_message(msg)
                logger.info("SMTP: entregue via %s:%s", _h, _p)
                return True
            except Exception as _e:
                _erro = _e
                logger.warning("SMTP %s:%s falhou: %s", _h, _p, _e)
        raise _erro if _erro else RuntimeError("SMTP sem configuracao")
    except Exception as e:
        logger.error(f"SMTP: {e}")
        return False


# ONG em 14 idiomas (08/12). Antes o PDF inteiro saia em PORTUGUES em
# qualquer idioma: "VALIDACAO DE NOME DE ENTIDADE", "Natureza:", "Recomendacao:".
ONG_TXT = {
 "pt": {"t": "VALIDAÇÃO DE NOME DE ENTIDADE", "nat": "Natureza", "tip": "Tipo",
        "esc": "Escopo", "en": "Energia pesquisada", "rec": "Recomendação",
        "item": "Item", "nome": "Nome", "sigla": "Sigla", "melhor": "Melhor"},
 "en": {"t": "ENTITY NAME VALIDATION", "nat": "Nature", "tip": "Type",
        "esc": "Scope", "en": "Researched energy", "rec": "Recommendation",
        "item": "Item", "nome": "Name", "sigla": "Acronym", "melhor": "Best"},
 "es": {"t": "VALIDACIÓN DE NOMBRE DE ENTIDAD", "nat": "Naturaleza", "tip": "Tipo",
        "esc": "Alcance", "en": "Energía investigada", "rec": "Recomendación",
        "item": "Ítem", "nome": "Nombre", "sigla": "Sigla", "melhor": "Mejor"},
 "it": {"t": "VALIDAZIONE NOME DELL'ENTE", "nat": "Natura", "tip": "Tipo",
        "esc": "Ambito", "en": "Energia ricercata", "rec": "Raccomandazione",
        "item": "Voce", "nome": "Nome", "sigla": "Sigla", "melhor": "Migliore"},
 "fr": {"t": "VALIDATION DU NOM DE L'ENTITÉ", "nat": "Nature", "tip": "Type",
        "esc": "Portée", "en": "Énergie recherchée", "rec": "Recommandation",
        "item": "Élément", "nome": "Nom", "sigla": "Sigle", "melhor": "Meilleur"},
 "de": {"t": "VALIDIERUNG DES ORGANISATIONSNNAMENS", "nat": "Art", "tip": "Typ",
        "esc": "Umfang", "en": "Untersuchte Energie", "rec": "Empfehlung",
        "item": "Eintrag", "nome": "Name", "sigla": "Kürzel", "melhor": "Beste"},
 "ja": {"t": "団体名の検証", "nat": "性質", "tip": "種類", "esc": "範囲",
        "en": "調査エネルギー", "rec": "推奨", "item": "項目", "nome": "名前",
        "sigla": "略称", "melhor": "最適"},
 "zh": {"t": "机构名称验证", "nat": "性质", "tip": "类型", "esc": "范围",
        "en": "研究能量", "rec": "建议", "item": "项目", "nome": "名称",
        "sigla": "简称", "melhor": "最佳"},
 "ru": {"t": "ПРОВЕРКА НАЗВАНИЯ ОРГАНИЗАЦИИ", "nat": "Характер", "tip": "Тип",
        "esc": "Масштаб", "en": "Исследуемая энергия", "rec": "Рекомендация",
        "item": "Пункт", "nome": "Название", "sigla": "Аббревиатура", "melhor": "Лучший"},
 "he": {"t": "אימות שם הארגון", "nat": "אופי", "tip": "סוג", "esc": "היקף",
        "en": "אנרגיה נחקרת", "rec": "המלצה", "item": "פריט", "nome": "שם",
        "sigla": "ראשי תיבות", "melhor": "הטוב ביותר"},
 "ar": {"t": "التحقق من اسم المؤسسة", "nat": "الطبيعة", "tip": "النوع",
        "esc": "النطاق", "en": "الطاقة المدروسة", "rec": "التوصية",
        "item": "البند", "nome": "الاسم", "sigla": "الاختصار", "melhor": "الأفضل"},
 "id": {"t": "VALIDASI NAMA ENTITAS", "nat": "Sifat", "tip": "Jenis",
        "esc": "Cakupan", "en": "Energi yang diteliti", "rec": "Rekomendasi",
        "item": "Butir", "nome": "Nama", "sigla": "Singkatan", "melhor": "Terbaik"},
 "tr": {"t": "KURUM ADI DOĞRULAMA", "nat": "Niteli", "tip": "Tür",
        "esc": "Kapsam", "en": "Araştırılan enerji", "rec": "Öneri",
        "item": "Öğe", "nome": "Ad", "sigla": "Kısaltma", "melhor": "En iyi"},
 "vi": {"t": "XÁC THỰC TÊN TỔ CHỨC", "nat": "Bản chất", "tip": "Loại",
        "esc": "Phạm vi", "en": "Năng lượng nghiên cứu", "rec": "Khuyến nghị",
        "item": "Mục", "nome": "Tên", "sigla": "Viết tắt", "melhor": "Tốt nhất"},
}


def gerar_pdf_ong(dados, lang="pt", nome_exib=""):
    path = os.path.join(tempfile.gettempdir(), f"p_ong_{uuid.uuid4().hex[:8]}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=50, rightMargin=50,
                            topMargin=40, bottomMargin=30)
    e = []
    e.append(Spacer(1, 15))
    _o = ONG_TXT.get(lang) or ONG_TXT["pt"]
    e.append(Paragraph(_o["t"], estilo(16, True, GOLD, TA_CENTER, 0, 6, lang=lang)))
    nat = (dados.get("natureza") or "ong").upper()
    tip = (dados.get("tipo") or "").replace("_", " ").upper()
    esc = (dados.get("escopo") or "nacional").upper()
    e.append(Paragraph(f"{_o['nat']}: {nat}  |  {_o['tip']}: {tip}  |  {_o['esc']}: {esc}",
                       estilo(9, False, GRAY, TA_CENTER, 0, 4, lang=lang)))
    e.append(Paragraph(f"{_o['en']}: {dados.get('energia_alvo', 6)}  |  "
                       f"Ideal do produto: {dados.get('energia_ideal', 6)} ★",
                       estilo(10, True, DARK, TA_CENTER, 0, 10, lang=lang)))
    linhas = [["Item", "Nome", "E. Nome", "Sigla", "E. Sigla", "Melhor"]]
    for i, it in enumerate(dados.get("nomes", []), 1):
        linhas.append([
            str(i),
            it.get("nome") or "-",
            str(it.get("energia_nome") or "-"),
            it.get("sigla") or "-",
            str(it.get("energia_sigla") or "-"),
            (it.get("melhor") or "-").upper(),
        ])
    for i, it in enumerate(dados.get("sugestoes", []), 1):
        linhas.append([
            f"IA {i}",
            it.get("nome") or "-",
            str(it.get("energia_nome") or "-"),
            it.get("sigla") or "-",
            str(it.get("energia_sigla") or "-"),
            "SUGESTÃO",
        ])
    tbl = Table(linhas, colWidths=[45, 185, 60, 90, 60, 85])
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GOLD),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.grey),
        ("BACKGROUND", (0, 1), (-1, -1), LGRAY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    e.append(tbl)

    # ---- TEXTO DAS ENERGIAS: curto para cada opcao, longo para a atingida ----
    # Antes o PDF da ONG tinha so a tabela: o cliente pagava e recebia numeros
    # sem nenhuma explicacao. Agora cada nome e cada sigla recebem uma linha
    # curta, e o nome que ATINGE a energia alvo recebe o paragrafo completo.
    try:
        from referencia.textos_energia import (curto as _curto_ong,
                                               longo as _longo_ong)
        alvo_n = dados.get("energia_alvo", 6)
        alvo_i = dados.get("energia_ideal", 6)

        blocos = []
        for it in (dados.get("nomes") or []):
            nome = (it.get("nome") or "").strip()
            en = it.get("energia_nome")
            sg = (it.get("sigla") or "").strip()
            en_sg = it.get("energia_sigla")
            if nome:
                if str(en) == str(alvo_n):
                    t = _longo_ong(en, lang, "nome_ong")
                    if t:
                        blocos.append("<b>%s — %s</b><br/>%s" % (nome, en, t))
                    else:
                        c = _curto_ong(en, lang, "nome_ong")
                        blocos.append("<b>%s — %s</b> — %s" % (nome, en, c))
                else:
                    c = _curto_ong(en, lang, "nome_ong")
                    if c:
                        blocos.append("<b>%s — %s</b> — %s" % (nome, en, c))
            if sg:
                c2 = _curto_ong(en_sg, lang, "nome_ong")
                if c2:
                    blocos.append("<b>Sigla %s — %s</b> — %s" % (sg, en_sg, c2))
        for i, it in enumerate(dados.get("sugestoes") or [], 1):
            nome = (it.get("nome") or "").strip()
            en = it.get("energia_nome")
            sg = (it.get("sigla") or "").strip()
            if nome:
                if str(en) == str(alvo_i):
                    t = _longo_ong(en, lang, "nome_ong")
                    if t:
                        blocos.append("<b>Sugestão %d: %s — %s</b><br/>%s"
                                      % (i, nome, en, t))
                    else:
                        c = _curto_ong(en, lang, "nome_ong")
                        blocos.append("<b>Sugestão %d: %s — %s</b> — %s"
                                      % (i, nome, en, c))
                else:
                    c = _curto_ong(en, lang, "nome_ong")
                    if c:
                        blocos.append("<b>Sugestão %d: %s — %s</b> — %s"
                                      % (i, nome, en, c))
            if sg:
                c2 = _curto_ong(en_sg, lang, "nome_ong")
                if c2:
                    blocos.append("<b>Sigla %s — %s</b> — %s" % (sg, en_sg, c2))

        if blocos:
            e.append(Spacer(1, 10))
            for b in blocos:
                e.append(Paragraph(b, estilo(9, False, DARK, TA_LEFT, 0, 4, lang=lang)))
    except Exception as _e_ong:
        logger.error("ONG: texto das energias falhou: %s", _e_ong)

    # A biblioteca do livro tem positivo/negativo/licao por numero; a ONG
    # mostrava so a tabela e uma linha por nome (12 linhas num A4). Entra
    # aqui o mesmo bloco dos outros produtos (Antonio, 09/12).
    try:
        from dicionarios import get_sig_full as _sig_ong
        _vistos = set()
        for it in (dados.get("nomes") or []) + (dados.get("sugestoes") or []):
            _en = it.get("energia_nome")
            try:
                _en = int(_en)
            except (TypeError, ValueError):
                continue
            if _en in _vistos:
                continue
            _vistos.add(_en)
            try:
                _nm, _pos, _neg, _lic = _sig_ong(_en, lang)
            except Exception:
                continue
            _p = []
            if _pos:
                _p.append("<b>%s:</b> %s" % (t("positivo", lang), _pos))
            if _neg:
                _p.append("<b>%s:</b> %s" % (t("negativo", lang), _neg))
            if _lic:
                _p.append("<b>%s:</b> %s" % (t("licao", lang), _lic))
            if _p:
                e.append(Paragraph("<b>Energia %s — %s</b>" % (_en, _nm),
                                   estilo(9, True, GOLD, TA_LEFT, 0, 2, lang=lang)))
                e.append(Paragraph(" ".join(_p),
                                   estilo(9, False, DARK, TA_JUSTIFY, 0, 5, lang=lang)))
    except Exception:
        pass

    if dados.get("recomendacao"):
        e.append(Spacer(1, 10))
        e.append(Paragraph("<b>%s:</b> " % _o["rec"] + dados["recomendacao"],
                           estilo(10, False, DARK, lang=lang)))
    e.append(Spacer(1, 10))
    e.append(Paragraph("(c) A1ELOS", estilo(7, False, GRAY, TA_CENTER, lang=lang)))
    doc.build(e)
    return path

def gerar_sugestao_ia(produto, energia, lang="pt"):
    """Gera 1 nome de bônus cuja energia bate com a escolhida."""
    BASES = {
        "nome_pet": ["Luna", "Thor", "Mel", "Bidu", "Nina", "Aiko"],
        "nickname": ["Nova", "Zyon", "Kira", "Aura", "Lux", "Vega"],
        "nome_dominio": ["Nova", "Prime", "Aura", "Vera", "Zen", "Core"],
        "nome_canal": ["Vibe", "Flow", "Pulse", "Echo", "Lume", "Nexo"],
        "nome_equipe": ["Nexo", "Vetta", "Alfa", "Core", "Sintra", "Orbe"],
        "nome_projeto": ["Aurora", "Horizonte", "Lume", "Raiz", "Prisma", "Vetta"],
        "nome_evento": ["Gala", "Festa", "Lume", "Viva", "Aurora", "Pulse"],
        "artistico": ["Aurora", "Lume", "Vega", "Nina", "Aiko", "Zyon"],
        "bebe": ["Luna", "Aurora", "Nina", "Aiko", "Vega", "Lux"],
        "assinatura": ["Vega", "Core", "Alfa", "Nexo", "Lux", "Orbe"],
        "negocio": ["Prime", "Core", "Vetta", "Alfa", "Zen", "Nexo"],
    }
    alvo = int(energia or 0)
    base = BASES.get(produto, ["A1ELOS"])
    for nome in base:
        if energia_texto(nome) == alvo:
            return {"nome": nome, "energia": energia_texto(nome), "bonus": True}
    return {"nome": base[0], "energia": energia_texto(base[0]), "bonus": True}

def energia_texto(texto):
    """Fonte única: usa a tabela e a redução de referencia/cissay.py."""
    if not texto:
        return None
    soma = energia_nome(texto)
    if soma == 0:
        return None
    return reduzir(soma)

# ===== PRODUTOS DA PESQUISA IA (7 — Card da IA) =====
PRODUTOS_IA = ["pet", "dominio", "canal", "equipe", "projeto", "evento", "nickname"]

def _criar_sessao(produto, lang="pt", email="", nome="", birth="", meta_extra=None):
    if lang not in PRICE_IDS or produto not in PRICE_IDS[lang]:
        raise HTTPException(status_code=400, detail="Idioma ou produto invalido")
    price_id = PRICE_IDS[lang].get(produto, "")
    nome_prod = PRODUTOS.get(lang, PRODUTOS["pt"]).get(produto, produto)
    meta = {"tipo": produto, "lang": lang, "nome": nome, "birth": birth, "email": email}
    if meta_extra:
        meta.update(meta_extra)
    # Energia padrão: ideal (★) se existir; senão fixa; senão mantém a escolhida
    if produto in IDEAL_ENERGIA and not meta.get("energia"):
        meta["energia"] = IDEAL_ENERGIA[produto]
    elif produto in ENERGIA_FIXA and not meta.get("energia"):
        meta["energia"] = ENERGIA_FIXA[produto]
    locale = lang if lang in ["pt", "en", "es", "fr", "de", "it", "ja", "zh", "ru", "he", "ar", "id", "tr", "vi"] else "auto"

    if produto == "urna":
        success_url = f"{BASE_URL}/api/pay/urna-success?session_id={{CHECKOUT_SESSION_ID}}"
    elif produto == "eleitoral":
        success_url = f"{BASE_URL}/api/pay/eleitoral-success?session_id={{CHECKOUT_SESSION_ID}}"
    else:
        success_url = f"{BASE_URL}/api/pay/success?session_id={{CHECKOUT_SESSION_ID}}"

    try:
        if price_id and price_id.startswith("price_"):
            session = stripe.checkout.Session.create(
                mode="payment", 
                line_items=[{"price": price_id, "quantity": 1}],
                customer_email=email or None,
                locale=locale, metadata=meta,
                payment_method_options={"card": {"installments": {"enabled": True}}} if MOEDA.get(lang, "brl") == "brl" else None,
                success_url=success_url,
                cancel_url=f"{BASE_URL}/api/pay/cancel")
        else:
            session = stripe.checkout.Session.create(
                mode="payment",
                line_items=[{"price_data": {"currency": MOEDA.get(lang, "brl"),
                    "product_data": {"name": nome_prod},
                    "unit_amount": preco_local(produto, lang)}, "quantity": 1}],
                customer_email=email or None,
                locale=locale, metadata=meta,
                payment_method_options={"card": {"installments": {"enabled": True}}} if MOEDA.get(lang, "brl") == "brl" else None,
                success_url=success_url,
                cancel_url=f"{BASE_URL}/api/pay/cancel")
        return {"id": session.id, "url": session.url}
    except Exception as e:
        logger.error(f"Stripe: {e}")
        raise HTTPException(500, "Erro ao criar pagamento")

# ===== ROTA GENERICA /pay/{produto} =====
_ALIAS_PRODUTO = {"complete": "completo"}

@app.post("/pay/{produto}")
def pay_produto(produto: str, req: PayReq):
    if not stripe.api_key:
        raise HTTPException(503, "Stripe nao configurado")
    produto = _ALIAS_PRODUTO.get(produto, produto)
    lang = req.lang or "pt"
    return _criar_sessao(produto, lang, req.email, req.nome, req.nascimento)

# ===== CHECKOUT NOME DE URNA =====
@app.post("/pay/urna")
def pay_urna(req: UrnaPayReq):
    if not STRIPE_KEY:
        raise HTTPException(503, "Stripe nao configurado")
    if len(req.nome_completo.strip()) < 3:
        raise HTTPException(400, "Nome obrigatorio")
    nomes = [n.strip() for n in [req.nome1, req.nome2, req.nome3, req.nome4, req.nome5] if n.strip()]
    if not nomes:
        raise HTTPException(400, "Pelo menos 1 nome")

    # meta criada FORA do if, no corpo da função (correção do bug)
    energia = getattr(req, "energia", "") or "8"
    meta = {"tipo": "urna", "lang": req.lang or "pt", "nome_completo": req.nome_completo,
            "cargo": req.cargo, "genero": req.genero, "energia": energia,
            "email": req.email, "nome": req.nome_completo}
    for i, n in enumerate(nomes, 1):
        meta[f"nome{i}"] = n
    return _criar_sessao("urna", req.lang or "pt", req.email, req.nome_completo, "", meta)
    
# ===== CHECKOUT NUMERO ELEITORAL =====
@app.post("/pay/eleitoral")
def pay_eleitoral(req: EleitoralPayReq):
    if not STRIPE_KEY:
        raise HTTPException(503, "Stripe nao configurado")
    if not req.numero or len(req.numero) < 2:
        raise HTTPException(400, "Numero obrigatorio")
    meta = {"tipo": "eleitoral", "lang": req.lang or "pt", "sigla": req.numero,
            "cargo": req.cargo, "email": req.email, "numero_existente": "",
            "nome_completo": req.nome_completo}
    return _criar_sessao("eleitoral", req.lang or "pt", req.email, req.nome_completo, "", meta)

# ============================================================
# ROTAS DE APRESENTAÇÃO (PDF por idioma — sob demanda)
# ============================================================
IDIOMAS_APRES = ["pt", "en", "es", "it", "fr", "de", "ja", "zh",
                 "ru", "id", "tr", "vi", "he", "ar"]

def _gerar_apresentacao(lang="pt", modo="texto"):
    try:
        import apresentacao_textos as ap
        if modo == "slides":
            caminho = ap.gerar_pdf_slides(lang)
        else:
            caminho = ap.gerar_pdf_texto(lang)
        if caminho and os.path.exists(caminho):
            with open(caminho, "rb") as f:
                return f.read(), os.path.basename(caminho)
        logger.error(f"Apresentacao {lang}/{modo}: caminho invalido: {caminho!r}")
        raise HTTPException(status_code=500,
                            detail=f"Nao foi possivel gerar a apresentacao em {lang} ({modo}).")
    except HTTPException:
        raise
    except Exception:
        logger.exception("Erro ao gerar apresentacao %s/%s", lang, modo)
        raise HTTPException(status_code=500, detail="Erro ao gerar a apresentacao.")

@app.get("/api/apresentacao")
async def api_apresentacao(lang: str = "pt"):
    dados, nome = _gerar_apresentacao(lang, "texto")
    return Response(content=dados, media_type="application/pdf",
                    headers={"Content-Disposition": f'attachment; filename="{nome}"',
                             "Cache-Control": "no-store"})

from fastapi.responses import FileResponse, JSONResponse
from apresentacao_slides_v2 import gerar_apresentacao_slides

@app.get("/api/apresentacao-slides")
async def apresentacao_slides(lang: str = "pt"):
    try:
        # A rota chamava o gerador antigo direto (17 paginas de tabela e
        # paragrafo, 8,8 MB, 17s). Agora passa por apresentacao_textos, que
        # entrega a versao visual em paisagem e cai no antigo so se falhar.
        try:
            import apresentacao_textos as _ap
            caminho = _ap.gerar_pdf_slides(lang)
        except Exception:
            caminho = gerar_apresentacao_slides(lang)
        return FileResponse(caminho, media_type="application/pdf",
                            filename="apresentacao_slides_%s.pdf" % lang)
    except Exception as e:
        import traceback
        logging.getLogger("uvicorn.error").error(traceback.format_exc())
        return JSONResponse(status_code=500,
                            content={"detail": "Erro ao gerar slides: %s" % e})
  
# ===== CHECKOUT COLETIVO (desconto progressivo) =====
@app.get("/criar-checkout-coletivo")
async def criar_checkout_coletivo(lang: str = "pt", items: str = "[]"):
    if not stripe.api_key:
        raise HTTPException(503, "Stripe nao configurado")
    try:
        itens = json.loads(items)
    except Exception:
        raise HTTPException(400, "items invalidos")
    if not itens:
        raise HTTPException(400, "Nenhum item")
    qtd_total = sum(int(it.get("qtd", 0)) for it in itens if it.get("qtd"))
    # A trava antiga (teto_automatico = 2.000) ficava AQUI e recusava 3.000
    # antes de chegar na faixa empresarial. Removida: o limite agora e
    # decidido uma vez so, logo abaixo.
    # DEFEITO CORRIGIDO (11/12): o teto automatico do desconto e 2.000 unidades,
    # e `desconto_bc` so passa de 50% a partir de 2.000 (60%) e 3.000 (70%).
    # Ou seja: o desconto empresarial de ate 70% que o Antonio definiu no modelo
    # de negocio era INALCANCAVEL — quem chegava a 2.000 recebia 50%, e quem
    # pedia 3.000 era recusado pelo teto. Agora a faixa empresarial entra antes
    # do teto: de 2.000 a 2.999 sao 60%, e 3.000 ou mais, 70%.
    teto_qtd = CONFIG_DESCONTO["teto_automatico"]
    limite_negociacao = int(CONFIG_DESCONTO.get("limite_negociacao", 3000))
    if qtd_total > max(teto_qtd, limite_negociacao):
        raise HTTPException(400, "Quantidade acima do limite automatico de desconto. "
                                 "Entre em contato para negociar condicoes especiais.")
    desc = desconto_bc(qtd_total, empresarial=True)
    if desc is None:
        desc = 0
    else:
        desc = min(desc, CONFIG_DESCONTO["pct_teto_negociacao"] / 100.0)
    line_items = []
    for it in itens:
        pid = it.get("id")
        qtd = int(it.get("qtd", 0))
        if not pid or qtd <= 0 or pid == "coletivo":
            continue
        unit = preco_local(pid, lang)
        if desc > 0:
            unit = int(round(unit * (1 - desc)))
        line_items.append({"price_data": {"currency": MOEDA.get(lang, "brl"),
            "product_data": {"name": PRODUCT_NAMES.get(lang, PRODUCT_NAMES["pt"]).get(pid, pid)},
            "unit_amount": unit}, "quantity": qtd})
    if not line_items:
        raise HTTPException(400, "Itens invalidos")
    locale = lang if lang in ["pt", "en", "es", "fr", "de", "it", "ja", "zh", "id", "tr", "vi"] else "auto"
    session = stripe.checkout.Session.create(
        mode="payment", 
        line_items=line_items,
        locale=locale,
        metadata={"tipo": "coletivo", "lang": lang, "desconto": str(int(desc * 100)),
                  "itens": json.dumps(itens)},
        success_url=BASE_URL + "/static/sucesso.html?session_id={CHECKOUT_SESSION_ID}&lang=" + lang,
        cancel_url=BASE_URL + "/static/cancelado.html")
    return RedirectResponse(url=session.url)

@app.get("/api/precos")
async def api_precos():
    return {
        "valores": VALORES,
        "simbolo": SIMBOLO,
        "display": PRECO_DISPLAY,
        "faixa": PRODUTO_FAIXA,
        "casas": CASAS,
        "nomes": PRODUTOS,
        "energia_ideal": IDEAL_ENERGIA,
        "desconto": CONFIG_DESCONTO,
    }

# ===== REDIRECIONADOR CURTO PARA O QR CODE =====
@app.get("/r/{sid}")
def r_curto(sid: str, download: int = 0):
    return RedirectResponse(url=f"/api/relatorio/{sid}?download={download}")


# ===== LINK PERMANENTE DO RELATORIO (regenera sob demanda) =====
@app.get("/api/relatorio/{session_id}")
def api_relatorio(session_id: str, download: int = 0):
    try:
        s = stripe.checkout.Session.retrieve(session_id)
        meta = getattr(s, "metadata", {}) or {}
        if hasattr(meta, "to_dict"):
            meta = meta.to_dict()
        if getattr(s, "payment_status", "") != "paid":
            return HTMLResponse("Pagamento nao confirmado", status_code=403)

        prod = meta.get("tipo", "express")
        lang = meta.get("lang", "pt")

        pf = None
        try:
            pf = regenerar_pdf_por_meta(meta)
        except Exception as e:
            logger.error(f"regenerar_pdf_por_meta({prod}): {e}")
            pf = None

        conteudo = None
        if pf and os.path.exists(pf):
            with open(pf, "rb") as f:
                conteudo = f.read()
            try:
                os.remove(pf)
            except Exception:
                pass

        if not conteudo:
            return HTMLResponse("Documento indisponivel", status_code=404)

        disp = "attachment" if download else "inline"
        return Response(content=conteudo, media_type="application/pdf",
                        headers={"Content-Disposition": f'{disp}; filename="A1ELOS_{prod}_{lang}.pdf"',
                                 "Cache-Control": "no-store"})
    except Exception as e:
        logger.error(f"Relatorio {session_id}: {e}")
        return HTMLResponse("Documento indisponivel", status_code=404)
        
@app.get("/api/pay/success")
def pay_success(request: Request):
    sid = request.query_params.get("session_id", "")
    if not sid:
        return HTMLResponse("ERRO")
    url_rel = BASE_URL + "/r/" + sid
    try:
        s = stripe.checkout.Session.retrieve(sid)
        meta = getattr(s, "metadata", {}) or {}
        if hasattr(meta, "to_dict"):
            meta = meta.to_dict()
        nome = meta.get("nome", "Cliente")
        email = meta.get("email", "") or getattr(s, "customer_email", "") or ""
        prod = meta.get("tipo", "express")
        lang = meta.get("lang", "pt")
        dado = meta.get("dado", "")
        dado2 = meta.get("dado2", "")
        sexo = normalizar_sexo(meta.get("sexo"))

        # Data do cabeçalho: birth; se vazio, 1ª data de detalhe; senão fallback
        bd = meta.get("birth", "")
        if not bd:
            _det = meta.get("detalhe", "") or ""
            _primeira = _det.split("|")[0].strip() if _det else ""
            bd = _primeira or "2000-01-01"

        # Cabeçalho: multi-pessoa usa os nomes de "dado", não o do contratante
        if prod in ("familia", "compatibilidade_equipes", "casal"):
            _nomes = [n.strip() for n in (dado or nome).split("|") if n.strip()]
            nome_exib = " & ".join(_nomes) if _nomes else nome
        elif prod in ("calendario", "vida"):
            # VIDA/ANO (09/12): o `dado` deste produto e o ANO pedido, nao o
            # nome. Usar "nome or dado" fazia o cabecalho imprimir "2026" como
            # se fosse o nome do cliente.
            nome_exib = nome
        else:
            nome_exib = nome or dado or "Cliente"

        db = SessionLocal()
        try:
            db.add(Order(id=uuid.uuid4().hex[:12], email=email or "sem-email",
                         product=prod, price=float(getattr(s, "amount_total", 0) or 0) / 100,
                         status="paid", payment_id=sid))
            db.commit()
        except Exception:
            pass
        finally:
            db.close()

        # CODIGOS DO BONUS NA PAGINA (09/12): os codigos so existiam no e-mail.
        # Como o Render Free bloqueia SMTP, o comprador pagava e nao recebia
        # nada. Aqui eles sao buscados pelo pedido e mostrados na tela.
        _codigos_pagina = []
        _url_codigos = ""
        if prod == "coletivo":
            try:
                _lista_b = _bonus.listar_por_pedido(sid)
                _codigos_pagina = [c["codigo"] for c in _lista_b]
                # PDF PARA IMPRIMIR (Antonio, 10/12). Gerado aqui porque o
                # webhook pode ter rodado antes deste codigo existir; se ja
                # houver, reaproveita o mesmo arquivo.
                if _lista_b:
                    import glob as _g
                    _ja = sorted(_g.glob("static/relatorios/bonus_%s*.pdf" % sid[:10]))
                    if _ja:
                        _url_codigos = "/" + _ja[-1].replace("\\", "/")
                    else:
                        import pdf_bonus as _pb
                        _pf_b = _pb._code_pdf(_lista_b, pedido=sid,
                                              empresa=meta.get("empresa") or "",
                                              lang=meta.get("lang") or "pt")
                        _url_codigos = "/" + _pf_b.replace("\\", "/")
            except Exception as _e:
                logger.error("bonus: nao consegui preparar os codigos para a pagina: %s", _e)

        pn = PRODUTOS.get(lang, PRODUTOS["pt"]).get(prod, prod)
        pf = regenerar_pdf_por_meta(meta)

        qr_b64, nome_arq = "", ""
        if pf and os.path.exists(pf):
            try:
                os.makedirs(DIR_RELATORIOS, exist_ok=True)
                _limpar_expirados()
                nome_arq = f"{uuid.uuid4().hex}.pdf"
                novo = os.path.join(DIR_RELATORIOS, nome_arq)
                with open(pf, "rb") as f_orig, open(novo, "wb") as f_novo:
                    f_novo.write(f_orig.read())
                logger.info(f"QR aponta para: {url_rel}")
                qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,
                                   box_size=10, border=2)
                qr.add_data(url_rel)
                qr.make(fit=True)
                img = qr.make_image(fill_color="black", back_color="white")
                buf = io.BytesIO()
                img.save(buf, format="PNG")
                qr_b64 = base64.b64encode(buf.getvalue()).decode()
            except Exception as qe:
                logger.error(f"QRCode: {qe}")
        html = pagina_sucesso(pf, nome_exib, pn, lang, nome_arq=nome_arq,
                              url_pdf=url_rel, codigos_bonus=_codigos_pagina,
                              url_codigos=_url_codigos)
        
        # Injeta o QRCode junto do botão de download (fallback silencioso)
        if qr_b64:
            T2 = PAG_SUCESSO_TRAD.get(lang, PAG_SUCESSO_TRAD["pt"])
            aviso_qr = (
                '<p style="color:#C9A94E;font-size:0.85rem;max-width:320px;'
                'margin:8px auto;line-height:1.5">'
                '📷 Melhor leitura com o Google Lens · '
                '📷 Best scanned with Google Lens · '
                '📷 Mejor leerlo con Google Lens · '
                '📷 Am besten mit Google Lens scannen · '
                '📷 Mieux lu avec Google Lens · '
                '📷 Meglio con Google Lens · '
                '📷 Лучше считывать через Google Lens · '
                '📷 请用 Google Lens 扫描 · '
                '📷 Google Lens での読み取りがおすすめ · '
                '📷 Google Lens से स्कैन करें · '
                '📷 עדיף לסרוק עם Google Lens · '
                '📷 الأفضل القراءة عبر Google Lens · '
                '📷 Scannen met Google Lens werkt beter · '
                '📷 Google Lens ile okutun'
                '</p>'
            )
            bloco_qr = (
                '<div style="margin:25px auto;text-align:center">'
                f'<p style="color:#C9A94E;font-size:1rem">{T2["escaneie"]}</p>'
                f'<a class="btn" href="{url_rel}?download=1">{T2["baixar2"]}</a>'
                '<br>'
                f'<img src="data:image/png;base64,{qr_b64}" alt="QR Code do relatorio" '
                'style="width:220px;height:220px;border-radius:8px;margin-top:12px">'
                + aviso_qr +
                '</div>'
            )
            if "</body>" in html:
                html = html.replace("</body>", bloco_qr + "</body>")
            else:
                html = html + bloco_qr
            
        return HTMLResponse(html)

    except Exception as e:
        logger.error(f"pay_success {sid}: {e}")
        return HTMLResponse("ERRO AO PROCESSAR PAGAMENTO", status_code=500)

def _pdf_generico(meta, nome_exib, prod, lang="pt"):
    """PDF minimo garantido para produto sem gerador dedicado."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import A4

    os.makedirs(DIR_RELATORIOS, exist_ok=True)
    caminho = os.path.join(DIR_RELATORIOS, f"{uuid.uuid4().hex}.pdf")

    titulo_prod = PRODUTOS.get(lang, PRODUTOS.get("pt", {})).get(prod, prod)
    energia = str(meta.get("energia", "") or "")
    dado2 = str(meta.get("dado2", "") or "")
    dado3 = str(meta.get("dado3", "") or "")

    c = canvas.Canvas(caminho, pagesize=A4)
    larg, alt = A4
    y = alt - 90

    c.setFont("Helvetica-Bold", 18)
    c.drawString(50, y, "A1ELOS")
    y -= 26
    c.setFont("Helvetica-Bold", 15)
    c.drawString(50, y, str(titulo_prod))
    y -= 34

    c.setFont("Helvetica", 11)
    linhas = [
        f"Nome: {nome_exib}",
        f"Idioma: {lang}",
        f"Produto: {prod}",
    ]
    if energia:
        linhas.append(f"Energia desejada: {energia}")
    if dado2:
        linhas.append(f"Opcao 2: {dado2}")
    if dado3:
        linhas.append(f"Opcao 3: {dado3}")

    for linha in linhas:
        c.drawString(50, y, linha)
        y -= 20

    y -= 16
    c.setFont("Helvetica-Oblique", 9)
    c.drawString(50, y, "Documento gerado automaticamente. Conteudo completo em atualizacao.")

    c.showPage()
    c.save()
    return caminho

# ===== GERAÇÃO REUTILIZÁVEL DE PDF A PARTIR DOS METADADOS =====
def _data_iso(bruta):
    """Normaliza qualquer data para AAAA-MM-DD, ou devolve "" se não der.

    POR QUE EXISTE (09/12): a sessão de pagamento do produto `vida` chegou
    com birth="05081966". O cálculo passava isso ao dateutil, que estourava
    com "month must be in 1..12, not 19" — e o cliente, que já havia PAGO,
    via a página de erro. A trava aqui garante que o defeito do front nunca
    mais chegue ao cliente como prejuízo.
    """
    if not bruta:
        return ""
    s = str(bruta).strip()
    if not s:
        return ""
    # já ISO
    if len(s) == 10 and s[4] == "-" and s[7] == "-":
        return s
    # DD/MM/AAAA, DD-MM-AAAA, DD.MM.AAAA
    import re as _re
    m = _re.match(r"^(\d{1,2})[\/\-.]{1}(\d{1,2})[\/\-.]{1}(\d{2,4})$", s)
    if m:
        d, mes, a = m.group(1), m.group(2), m.group(3)
        d = d.zfill(2); mes = mes.zfill(2)
        if len(a) == 2:
            n = int(a); a = str(1900 + n if n > 30 else 2000 + n)
        return "%s-%s-%s" % (a, mes, d)
    # 8 dígitos puros: DDMMAAAA
    dig = "".join(ch for ch in s if ch.isdigit())
    if len(dig) == 8:
        return "%s-%s-%s" % (dig[4:8], dig[2:4], dig[0:2])
    return ""


def regenerar_pdf_por_meta(meta):
    pf = None
    """Gera o PDF do produto a partir dos metadados da sessão Stripe.
    Reutilizada pelo pay_success e pela rota permanente /api/relatorio/{session_id}."""
    meta = dict(meta or {})
    nome = meta.get("nome", "Cliente")
    bd = _data_iso(meta.get("birth", "")) or _data_iso(meta.get("nascimento", ""))
    prod = meta.get("tipo", "express")
    lang = meta.get("lang", "pt")
    dado = meta.get("dado", "")
    # VIDA/ANO: o ano pesquisado pode chegar so em ano_ref (quando o
    # formulario manda o campo separado). Sem isso o PDF do vida recebia
    # dado vazio e imprimia o ano do relogio do servidor (2026).
    if prod == "vida" and not str(dado or "").strip():
        dado = meta.get("ano_ref", "") or ""
    dado2 = meta.get("dado2", "")
    dado3 = meta.get("dado3", "")
    energia = meta.get("energia", "")
    sexo = (meta.get("sexo") or "").strip()
    if not bd:
        bd = "2000-01-01"
    # VIDA/ANO: `dado` e o ANO; o nome vem de `nome`. Nos demais, `dado` e o
    # dado do produto (nome, endereco...) e serve de exibicao.
    nome_exib = nome if prod in ("calendario", "vida") else (dado or nome)

    def _analisar_imoveis():
        """TRES IMOVEIS (Antonio, 09/12): cada um com a sua energia, e o
        primeiro e o que ganha a leitura completa no PDF."""
        from produtos.imovel import comparar_imoveis as _cmp
        _lista = [x for x in (dado, dado2, dado3) if str(x or "").strip()]
        _r = _cmp(_lista, lang)
        _base = analisar_imovel(dado, "", "", lang)
        if _r:
            _base = dict(_base or {})
            _base["comparativo"] = _r
            _base["energia_ideal"] = 8
        return _base

    def _analisar_nome_duplo():
        alvo = int(energia) if str(energia).isdigit() else 0
        # DEFEITO (09/12): o front manda os nomes UNIDOS por "|" dentro de
        # `dado` (dado="Lobo|Nova|Kira"), nao em dado/dado2/dado3. O codigo
        # tratava a string inteira como UM nome — o PDF avaliava
        # "Lobo|Nova|Kira" como se fosse um nome so, com 1 linha de tabela
        # e sem os outros dois. Por isso os 7 cards de nome saiam com
        # 9 a 15 linhas: nao era so espaco, era conteudo faltando.
        _bruto = []
        for _x in (dado, dado2, dado3):
            if _x:
                _bruto.extend([n.strip() for n in str(_x).split("|") if n.strip()])
        lista = _bruto or ([nome] if nome else [])
        detalhe = [analisar_nome(n, alvo or None) for n in lista]
        res = dict(detalhe[0]) if detalhe else {}
        res["nomes"] = lista
        res["nomes_detalhe"] = detalhe
        if alvo:
            res["energia_desejada"] = alvo
            res["match"] = any(d.get("match") for d in detalhe)
        # PET NAO SUGERE NOME (Antonio, 08/12): "deixe o cliente escolher, so
        # faca a medicao". Nos outros produtos de nome a sugestao continua.
        if prod != "nome_pet":
            res["sugestao_ia"] = gerar_sugestao_ia(prod, alvo, lang)
        return res

    def _analisar_casal_com_datas():
        nomes = [x.strip() for x in (dado or nome).split("|")[:2]]
        partes = [x.strip() for x in (meta.get("detalhe", "") or "").split("|")[:2]]
        datas = [p.split(";")[0] for p in partes]
        n1 = nomes[0] if len(nomes) > 0 else ""
        n2 = nomes[1] if len(nomes) > 1 else ""
        d1 = datas[0] if len(datas) > 0 else ""
        d2 = datas[1] if len(datas) > 1 else ""
        a1 = partes[0].split(";")[1] if len(partes) > 0 and ";" in partes[0] else ""
        a2 = partes[1].split(";")[1] if len(partes) > 1 and ";" in partes[1] else ""
        return analisar_casal(n1, d1, n2, d2, apelido1=a1, apelido2=a2, lang=lang)
        
    def _analisar_multi_com_datas(fn, dado, detalhe, nome, d2="", d3=""):
        """Monta as linhas de N membros para familia e equipe.

        DEFEITO CORRIGIDO (08/12): a funcao so olhava `dado`. O front manda
        3 nomes em dado/dado2/dado3, entao equipe e familia recebiam UM nome so
        — e o PDF saia sem resultado: 1 membro, 0 pares, nenhuma compatibilidade.
        Agora junta os tres, e usa o `detalhe` (datas) quando existir.
        """
        nomes = [x.strip() for x in (dado or "").split("|")]
        nomes += [x.strip() for x in (d2 or "").split("|")]
        nomes += [x.strip() for x in (d3 or "").split("|")]
        nomes = [n for n in nomes if n]
        if not nomes and nome:
            nomes = [nome.strip()]
        nomes = nomes[:3]
        datas = [x.strip() for x in (detalhe or "").split("|")]
        datas = [d for d in datas if d][:3]
        linhas = []
        for i, n in enumerate(nomes):
            d = datas[i] if i < len(datas) else ""
            linhas.append(f"{n}; {d}" if d else n)
        return fn("\n".join(linhas))
        
    CALC_ESPECIFICO = {
        "imovel": lambda: _analisar_imoveis(),
        "casal":     lambda: _analisar_casal_com_datas(),
        "familia": lambda: _analisar_multi_com_datas(analisar_familia, dado, meta.get("detalhe",""), nome, dado2, dado3),
        "compatibilidade_equipes": lambda: _analisar_multi_com_datas(analisar_equipe, dado, meta.get("detalhe",""), nome, dado2, dado3),
        "nome_pet":  _analisar_nome_duplo,
        "nickname":  _analisar_nome_duplo,
        "nome_dominio": _analisar_nome_duplo,
        "nome_canal": _analisar_nome_duplo,
        "nome_equipe": _analisar_nome_duplo,
        "nome_projeto": _analisar_nome_duplo,
        "nome_evento": _analisar_nome_duplo,
        "artistico": _analisar_nome_duplo,
        "bebe":      _analisar_nome_duplo,
        "assinatura": _analisar_nome_duplo,
        "negocio":   _analisar_nome_duplo,
        "nome_ong":  lambda: analisar_ong({
            "nome1": meta.get("nome1") or meta.get("dado", ""),
            "sigla1": meta.get("sigla1", ""),
            "nome2": meta.get("nome2", ""),
            "sigla2": meta.get("sigla2", ""),
            "nome3": meta.get("nome3", ""),
            "sigla3": meta.get("sigla3", ""),
            "natureza": meta.get("natureza", "ong"),
            "tipo_entidade": meta.get("tipo_entidade", ""),
            "escopo": meta.get("escopo", "nacional"),
            "energia": energia,
        }),
    }

    # DISPATCH: usa o cálculo específico quando existir
    if prod in CALC_ESPECIFICO:
        try:
            data = CALC_ESPECIFICO[prod]()
        except Exception as e:
            logger.error(f"calc {prod}: {e}")
            data = calc_mapa(nome, bd)
        data["dado"] = dado or ""
    elif prod == "calendario":
        try:
            _d = (dado or "").strip()
            if len(_d) >= 7 and _d[4] == "-":
                _d = _d[:7]                          # '2026-10-28' → '2026-10'
            res_cal = analisar_calendario(nome, _d, bd)
            data = dict(res_cal)
            data["titulo"] = "Calendário Mensal Energético"
            data["nascimento"] = bd or ""
        except Exception as e:
            logger.error(f"Calendario calc: {e}")
            data = {"titulo": "Calendário Mensal Energético", "nascimento": dado or ""}
    else:                                    
        data = calc_mapa(nome, bd)           
        data["dado"] = dado or ""           
    logger.info(f"PDF dados {prod}: {list((data or {}).keys())}")
    if prod == "calendario":
        try:
            from pdf_service import pdf_produto as _pdf_produto
            pf = _pdf_produto("calendario", data, nome_exib, bd, lang, dado)
        except Exception as _e_cal:
            logger.error("calendario traduzido falhou (%s); usando rota antiga", _e_cal)
            pf = gerar_pdf_calendario(data, lang, nome_exib)
    elif prod == "nome_ong":
        pf = gerar_pdf_ong(data, lang, nome_exib)
    elif prod == "casal":
        pf = gerar_pdf(prod, data, lang, nome_exib, bd, dado=dado)
    # ===== URNA E ELEITORAL =====
    # DEFEITO (08/12): estas duas nao tinham tratamento aqui. Quem PAGAVA por
    # urna recebia um PDF de 21 caracteres (so o nome) e por eleitoral um PDF
    # com "Cargo: | Numero:" vazios. A rota do BONUS ja tratava; a do pagamento
    # nao. Agora usa o mesmo caminho.
    elif prod == "urna":
        try:
            _nc = meta.get("nome_completo") or nome or dado or ""
            # TRES GRAFIAS (Antonio, 09/12): o cliente digita ate 3 grafias e
            # o produto deriva as 5 do nome completo. Antes as extras
            # (grafia2/grafia3) nunca eram lidas e o PDF so avaliava uma.
            _nomes = [str(meta.get(k) or "").strip()
                      for k in ("grafia1", "grafia2", "grafia3")]
            _nomes = [n for n in _nomes if n]
            if not _nomes:
                _nomes = [str(meta.get(k) or "").strip()
                          for k in ("nome1", "nome2", "nome3", "nome4", "nome5")]
                _nomes = [n for n in _nomes if n]
            # O form novo manda dado/dado2/dado3 (10/12). Sem isso o PDF da
            # urna so mostrava a 1a grafia mesmo com 3 preenchidas.
            if not _nomes:
                _nomes = [str(meta.get(k) or "").strip()
                          for k in ("dado", "dado2", "dado3")]
                _nomes = [n for n in _nomes if n]
            if not _nomes:
                _nomes = [_nc] if _nc else []
            if not _nomes:
                raise ValueError("sem nomes para validar")
            _cargo = meta.get("cargo") or "vereador"
            from produtos.urna import validar_nomes_urna as _vnu
            res, ideal, sugs = _vnu(_nomes, _cargo, lang=lang,
                                    genero=(sexo or "masculino"),
                                    nome_base=_nc or nome_exib)
            cl = CARGO_INFO.get(_cargo, {}).get("label", _cargo)
            pf = gerar_pdf("urna", {"nome_completo": _nc or nome_exib,
                                    "cargo_label": cl, "resultados": res,
                                    "sugestoes": sugs, "ideal": ideal},
                           lang, _nc or nome_exib, bd)
        except Exception as _e:
            logger.error("pdf urna: %s", _e)
            pf = None

    elif prod == "eleitoral":
        try:
            from produtos.eleitoral import gerar_numeros as _gn, reduzir as _red
            _sigla = str(meta.get("sigla") or meta.get("numero") or "").strip()
            _cargo = str(meta.get("cargo") or "vereador").strip()
            _exist = str(meta.get("numero_existente") or "").strip()
            if not _sigla:
                raise ValueError("sem sigla")
            _sg = int("".join(ch for ch in _sigla if ch.isdigit()) or "0")
            _cl_map = {"vereador": "Vereador", "dep_estadual": "Dep. Estadual",
                       "dep_federal": "Dep. Federal", "senador": "Senador"}
            _cl2 = _cl_map.get(_cargo, _cargo)
            _sugs = _gn(_sg, _cargo)
            # TRES NUMEROS EXISTENTES (Antonio, 09/12): o cliente informa ate
            # 3 numeros que ja usa (ou que esta considerando) e o PDF mostra a
            # energia de cada um, para comparar com as sugestoes.
            _lista_ex = []
            for _k in ("numero_existente", "numero_existente2", "numero_existente3"):
                _v = str(meta.get(_k) or "").strip()
                # NUMERO ELEITORAL TEM 2 DIGITOS (vereador) ate 5 (estadual/
                # federal) e o senador 2. Exigir 3 descartava os numeros
                # curtos que o cliente digitou na mascara nova (10/12).
                if _v and len(_v) >= 2:
                    try:
                        _lista_ex.append({"numero": _v,
                                          "energia": _red(sum(int(d) for d in _v))})
                    except Exception:
                        pass
            _ni = _lista_ex[0] if _lista_ex else None
            pf = gerar_pdf("eleitoral",
                           {"sigla": str(_sg).zfill(2), "cargo_label": _cl2,
                            "sugestoes": _sugs, "numero_existente": _ni,
                            "numeros_existentes": _lista_ex,
                            "nome_candidato": str(meta.get("nome_completo") or meta.get("nome") or ""),
                            "nomes_candidato": [n for n in [
                                str(meta.get("nome_completo") or meta.get("nome") or "").strip(),
                                str(meta.get("dado2") or "").strip(),
                                str(meta.get("dado3") or "").strip()] if n]},
                           lang, "Candidato %s" % _cl2, "")
        except Exception as _e:
            logger.error("pdf eleitoral: %s", _e)
            pf = None

    elif prod in ("familia", "compatibilidade_equipes"):
        pf = None
        try:
            import pdf_service as _ps
            _fn = _ps.pdf_familia if prod == "familia" else _ps.pdf_equipe
            pf = _fn(data, lang)
        except Exception as _e:
            logger.error("pdf_service direto %s: %s", prod, _e)
        if not (pf and os.path.exists(pf)):
            logger.error("fallback generico em %s", prod)
            pf = gerar_pdf(prod, data, lang, nome_exib, bd, dado=dado)

    else:
        try:
            pf = gerar_pdf(prod, data, lang, nome_exib, bd, dado=dado,
                           dado2=dado2, dado3=dado3, energia=energia,
                           tipo=meta.get("tipo_pet", ""), sexo=sexo)
        except Exception as e:
            logger.error(f"gerar_pdf({prod}): {e}")
            pf = None

    # ===== FALLBACK: produto sem gerador dedicado =====
    if not pf:
        try:
            pf = _pdf_generico(meta, nome_exib, prod, lang)
            logger.info(f"[pdf] fallback generico usado: prod={prod}")
        except Exception as e:
            logger.error(f"[pdf] fallback generico falhou ({prod}): {e}")
            pf = None
    return pf        
        
def _injetar_qr(html, qr_b64, lang, url_rel):
    """Insere o QR na pagina de sucesso. Extraido da rota principal para as
    tres rotas usarem o MESMO bloco — antes so /api/pay/success tinha."""
    try:
        T2 = PAG_SUCESSO_TRAD.get(lang, PAG_SUCESSO_TRAD["pt"])
        bloco_qr = (
            '<div style="margin:25px auto;text-align:center">'
            f'<p style="color:#C9A94E;font-size:1rem">{T2["escaneie"]}</p>'
            f'<a class="btn" href="{url_rel}?download=1">{T2["baixar2"]}</a>'
            '<br><br>'
            f'<img src="data:image/png;base64,{qr_b64}" alt="QR Code do relatorio" '
            'style="width:210px;height:210px;background:#fff;padding:10px;border-radius:8px">'
            f'<p style="color:#b8b8b8;font-size:.75rem;margin-top:8px">'
            'Aponte a camera do celular para o codigo.</p></div>')
        if "</body>" in html:
            html = html.replace("</body>", bloco_qr + "</body>", 1)
    except Exception as e:
        logger.error("QR na pagina: %s", e)
    return html


def _publicar_e_qr(pf, url_rel):
    """Copia o PDF para /static/relatorios e devolve (qr_b64, nome_arq).

    DEFEITO CORRIGIDO (10/12): urna e eleitoral NAO geravam QR. A rota
    /api/pay/success montava o QR inline e as outras duas chamavam a pagina
    de sucesso sem ele — o cliente desses dois produtos recebia o PDF e
    nenhum QR, embora o site prometa QRCode em todos os 24 cards.
    Agora e um caminho so, usado pelos tres.
    """
    if not (pf and os.path.exists(pf)):
        return "", ""
    try:
        os.makedirs(DIR_RELATORIOS, exist_ok=True)
        _limpar_expirados()
        nome_arq = f"{uuid.uuid4().hex}.pdf"
        with open(pf, "rb") as f_orig, open(os.path.join(DIR_RELATORIOS, nome_arq), "wb") as f_novo:
            f_novo.write(f_orig.read())
        qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H,
                           box_size=10, border=2)
        qr.add_data(url_rel)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        return base64.b64encode(buf.getvalue()).decode(), nome_arq
    except Exception as e:
        logger.error("QRCode: %s", e)
        return "", ""


@app.get("/api/pay/urna-success")
def pay_urna_success(request: Request):
    sid = request.query_params.get("session_id", "")
    if not sid:
        return HTMLResponse("ERRO")
    try:
        s = stripe.checkout.Session.retrieve(sid)
        meta = getattr(s, "metadata", {}) or {}
        if hasattr(meta, "to_dict"):
            meta = meta.to_dict()
        nc = meta.get("nome_completo", "")
        cr = meta.get("cargo", "vereador")
        nomes = [meta.get(f"nome{i}", "") for i in range(1, 6) if meta.get(f"nome{i}", "")]
        if not nomes:
            return HTMLResponse("ERRO")
        lang = meta.get("lang", "pt")
        genero = meta.get("genero", "masculino")
        res, ideal, sugs = validar_nomes_urna(nomes, cr, lang=lang, genero=genero, nome_base=nc)
        cl = CARGO_INFO.get(cr, {}).get("label", cr)
        dados_urna = {"nome_completo": nc, "cargo_label": cl,
                      "resultados": res, "sugestoes": sugs, "ideal": ideal}
        pf = gerar_pdf("urna", dados_urna, lang, nc, "")
        url_rel = BASE_URL + "/r/" + sid
        qr_b64, nome_arq = _publicar_e_qr(pf, url_rel)
        html = pagina_sucesso(pf, nc, PRODUTOS.get(lang, PRODUTOS["pt"]).get("urna", "Urna"),
                              lang, nome_arq=nome_arq, url_pdf=url_rel if nome_arq else "")
        if qr_b64:
            html = _injetar_qr(html, qr_b64, lang, url_rel)
        if pf and os.path.exists(pf):
            os.remove(pf)
        return HTMLResponse(html)
    except Exception:
        return HTMLResponse("ERRO")

@app.get("/api/pay/eleitoral-success")
def pay_eleitoral_success(request: Request):
    sid = request.query_params.get("session_id", "")
    if not sid:
        return HTMLResponse("ERRO")
    try:
        s = stripe.checkout.Session.retrieve(sid)
        meta = getattr(s, "metadata", {}) or {}
        if hasattr(meta, "to_dict"):
            meta = meta.to_dict()
        sg = int(meta.get("sigla", "0"))
        cr = meta.get("cargo", "vereador")
        ne_str = meta.get("numero_existente", "")
        ss = str(sg).zfill(2)
        cl_map = {"vereador": "Vereador", "dep_estadual": "Dep. Estadual",
                  "dep_federal": "Dep. Federal", "senador": "Senador"}
        cl2 = cl_map.get(cr, cr)
        sugs = gerar_numeros(sg, cr)
        ni = None
        if ne_str and len(ne_str) >= 3:
            try:
                ni = {"numero": ne_str, "energia": reduzir(sum(int(d) for d in ne_str))}
            except Exception:
                pass
        lang = meta.get("lang", "pt")
        dados_ele = {"sigla": ss, "cargo_label": cl2,
                     "sugestoes": sugs, "numero_existente": ni}
        pf = gerar_pdf("eleitoral", dados_ele, lang, f"Candidato {cl2}", "")
        url_rel = BASE_URL + "/r/" + sid
        qr_b64, nome_arq = _publicar_e_qr(pf, url_rel)
        html = pagina_sucesso(pf, f"Candidato {cl2}",
                              PRODUTOS.get(lang, PRODUTOS["pt"]).get("eleitoral", "Eleitoral"),
                              lang, nome_arq=nome_arq, url_pdf=url_rel if nome_arq else "")
        if qr_b64:
            html = _injetar_qr(html, qr_b64, lang, url_rel)
        if pf and os.path.exists(pf):
            os.remove(pf)
        return HTMLResponse(html)
    except Exception:
        return HTMLResponse("ERRO")

# ===== HEALTH CHECK PARA O RENDER (evita o "Timed Out") =====
@app.get("/", include_in_schema=False)
async def index():
    return RedirectResponse(url="/static/index.html")

@app.head("/", include_in_schema=False)
async def index_head():
    return Response(status_code=200)

@app.get("/health", include_in_schema=False)
async def health():
    return {"status": "ok"}

@app.head("/health", include_in_schema=False)
async def health_head():
    return Response(status_code=200)

# ===== ROTA /criar-checkout (usada pelo site) =====
@app.get("/criar-checkout")

async def criar_checkout_direto(lang: str = "pt", produto: str = "express",
                                qtd: int = 0, total: float = 0, itens: str = "",
                                nome: str = "", nascimento: str = "",
                                nome_completo: str = "", cargo: str = "vereador",
                                genero: str = "masculino",
                                numero: str = "", email: str = "",
                                nome1: str = "", nome2: str = "", nome3: str = "",
                                nome4: str = "", nome5: str = "",
                                sigla1: str = "", sigla2: str = "", sigla3: str = "",
                                natureza: str = "ong", tipo_entidade: str = "",
                                escopo: str = "nacional",
                                energia: str = "", dado: str = "", dado2: str = "", dado3: str = "",
                                tipo: str = "", numero_existente: str = "", sexo: str = "",
                                area: str = "", detalhe: str = "", apelido: str = "",
                                ano_ref: str = "", grafia1: str = "", grafia2: str = "",
                                grafia3: str = "", numero_existente2: str = "",
                                numero_existente3: str = ""):
    if not stripe.api_key:
        raise HTTPException(503, "Stripe nao configurado")
    if produto == "coletivo":
        return await criar_checkout_coletivo(lang=lang, items=itens or "[]")
    if produto not in PRODUTO_FAIXA:
        raise HTTPException(400, "Produto invalido")
    meta = {}
    # URNA E ELEITORAL (10/12): o formulario enviava dado/dado2/dado3, sexo,
    # os 3 numeros existentes e a sigla — e este bloco DESCARTAVA tudo. O PDF
    # saia sem as grafias e sem o sexo. Agora aceita as duas formas: os nomes
    # avulsos (nome1..5) e os campos genericos (dado/dado2/dado3).
    if produto == "urna":
        _g = [nome1, nome2, nome3] if (nome1 or nome2 or nome3) else [dado, dado2, dado3]
        meta = {"nome_completo": nome_completo or nome, "cargo": cargo,
                "nome": nome_completo or nome,
                "nome1": _g[0], "nome2": _g[1], "nome3": _g[2],
                "nome4": nome4, "nome5": nome5,
                "sexo": normalizar_sexo(sexo), "genero": sexo}
    elif produto == "eleitoral":
        # numero_existente2/3 e o nome: o PDF ja mostra os tres
        meta = {"sigla": numero or dado, "cargo": cargo,
                "nome_completo": nome_completo or nome,
                "nome": nome_completo or nome,
                "numero_existente": numero_existente or dado,
                "numero_existente2": numero_existente2 or dado2,
                "numero_existente3": numero_existente3 or dado3,
                "sexo": normalizar_sexo(sexo)}
    elif produto == "nome_ong":
        n_principal = nome1 or nome2 or nome3
        meta = {"nome": n_principal, "dado": n_principal,
                "nome1": nome1, "sigla1": sigla1,
                "nome2": nome2, "sigla2": sigla2,
                "nome3": nome3, "sigla3": sigla3,
                "natureza": natureza, "tipo_entidade": tipo_entidade,
                "escopo": escopo}
    else:
        meta = {"energia": energia, "dado": dado, "dado2": dado2, "dado3": dado3,
                "tipo_pet": tipo, "sexo": normalizar_sexo(sexo),
                "area": area, "detalhe": detalhe}
        if produto == "vida":
            # VIDA/ANO: `dado` guarda o ANO (para o template), `nome` guarda o
            # NOME do cliente (para o cabecalho). Antes o cabecalho imprimia o
            # ano como se fosse o nome.
            meta["nome"] = nome or nome_completo
            meta["ano_ref"] = ano_ref or dado
    
        if apelido:
            meta["nome"] = apelido          # apelido vira o nome de exibição
    if ano_ref:
        meta["ano_ref"] = ano_ref          # VIDA/ANO: o ano pesquisado
    if grafia1 or grafia2 or grafia3:
        meta["grafia1"] = grafia1
        meta["grafia2"] = grafia2
        meta["grafia3"] = grafia3
    if numero_existente2 or numero_existente3:
        meta["numero_existente2"] = numero_existente2
        meta["numero_existente3"] = numero_existente3
    meta["tipo"] = meta.get("tipo") or produto
    meta["nome"] = meta.get("nome") or nome
    meta["nascimento"] = meta.get("nascimento") or nascimento
    meta["birth"] = meta.get("birth") or nascimento   # chave lida pelo regenerar_pdf
    s = _criar_sessao(produto, lang, email, nome, nascimento, meta)
    return RedirectResponse(url=s["url"])
# ===== SUCESSO POS-PAGAMENTO =====
DADO_PRODUTOS = {"nome_pet", "nickname", "nome_dominio", "nome_canal",
                 "nome_equipe", "nome_projeto", "nome_evento"}

@app.get("/api/pay/cancel")
def pay_cancel():
    return HTMLResponse("<h1>Cancelado</h1><a href='/'>Voltar</a>")
# ===== CALCULO GRATIS =====
@app.post("/calculate")
def calculate(req: PayReq):
    db = SessionLocal()
    try:
        if len(req.nome.strip()) < 2:
            raise HTTPException(400, "Nome curto")
        if not req.nascimento:
            raise HTTPException(400, "Data obrigatoria")
        res = calc_mapa(req.nome, req.nascimento)
        cid = uuid.uuid4().hex[:8]
        # A tabela `calculations` tem colunas fixas. calc_mapa devolve campos
        # que NAO sao coluna (life_path_base, forma_cor, desc_life...) e passar
        # o dict inteiro para Calc(...) derrubava /calculate com TypeError —
        # o mapa gratis inteiro, que e o chamariz do site, respondia 500.
        _colunas = {"life_path", "expression", "soul_urge", "personality", "destiny"}
        db.add(Calc(id=cid, name=req.nome, birth_date=req.nascimento,
                    email=req.email or "",
                    **{k: v for k, v in res.items() if k in _colunas}))
        db.commit()
        res["download_pdf"] = False
        return {"id": cid, **res}
    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Falha em /calculate: %s", e)
        raise HTTPException(status_code=500, detail="Erro ao calcular o mapa. Tente novamente.")
    finally:
        db.close()

@app.post("/calculate/urna")
def calc_urna(req: UrnaPayReq):
    nomes = [n.strip() for n in [req.nome1, req.nome2, req.nome3, req.nome4, req.nome5] if n.strip()]
    res, ideal, sugs = validar_nomes_urna(nomes, req.cargo)
    return {"resultados": res, "ideal": ideal, "sugestoes": sugs}

@app.post("/calculate/eleitoral")
def calc_eleitoral(req: EleitoralPayReq):
    sigla = int(req.numero) if req.numero.isdigit() else 0
    sugs = gerar_numeros(sigla, req.cargo)
    return {"sugestoes": sugs}

# ===== ROTAS BASE =====

@app.get("/config")
def config():
    return {"stripe_pk": STRIPE_PUB}

@app.get("/api/health")
def health_api():
    """Estado do servico em linguagem util, SEM expor nenhum segredo.

    Une o diagnostico de SMTP/Stripe com o do banco. Nenhum valor de chave
    sai nesta resposta — so pronto/pendente.
    """
    def _tem(*nomes):
        return any(os.getenv(n) for n in nomes)

    db_url = _DB_ATIVO or ""
    if _DB_AVISO:
        banco = {"tipo": "sqlite-fallback", "persistente": False,
                 "alerta": _DB_AVISO + " | SQLite local e apagado no deploy."}
    elif db_url.startswith("postgres"):
        banco = {"tipo": "postgres", "persistente": True}
    elif db_url.startswith("sqlite"):
        banco = {"tipo": "sqlite", "persistente": False,
                 "alerta": "SQLite em disco efemero: as vendas e os codigos de "
                           "bonus somem a cada deploy. Configure DATABASE_URL."}
    else:
        banco = {"tipo": "desconhecido", "persistente": False}

    smtp = {
        "host": _tem("SMTP_HOST"),
        "porta": _tem("SMTP_PORT"),
        "usuario": _tem("SMTP_USER", "SMTP_USERNAME"),
        "senha": _tem("SMTP_PASS", "SMTP_PASSWORD"),
    }
    smtp["pronto"] = all(smtp.values())
    if not smtp["pronto"]:
        smtp["falta"] = [k for k in ("host", "porta", "usuario", "senha") if not smtp[k]]

    bonus = {}
    try:
        bonus = _bonus.contar()
    except NameError:
        bonus = {"disponivel": False, "nota": "modulo bonus ainda nao esta neste deploy"}
    except Exception as e:
        bonus = {"erro": str(e)[:80]}

    return {
        "status": "ok",
        "stripe": bool(STRIPE_KEY),
        # Chave restrita (rk_) e valida e e a que usamos: o diagnostico so
        # olhava sk_test/sk_live, entao com rk_live ele dizia
        # "nao_configurado" — com o site vendendo normalmente.
        "stripe_modo": ("teste" if (STRIPE_KEY or "").startswith(("sk_test", "rk_test"))
                        else "producao" if (STRIPE_KEY or "").startswith(("sk_live", "rk_live"))
                        else "nao_configurado"),
        "webhook_assinatura": bool(os.getenv("STRIPE_WEBHOOK_SECRET")),
        "banco": banco,
        "driver_pg": bool(__import__("importlib").util.find_spec("psycopg")),
        "smtp": smtp,
        "base_url": BASE_URL,
        "bonus": bonus,
    }

# ===== WEBHOOK STRIPE =====
@app.post("/stripe_webhook")
@app.post("/stripe-webhook")
async def stripe_webhook(req: Request):
    payload = await req.body()
    sig = req.headers.get("stripe-signature", "")
    whsec = os.getenv("STRIPE_WEBHOOK_SECRET", "")
    if whsec:
        try:
            event = stripe.Webhook.construct_event(payload, sig, whsec)
        except Exception:
            raise HTTPException(400, "Assinatura invalida")
    else:
        data = json.loads(payload)
        event = {"type": data.get("type", ""), "data": data.get("data", {})}

    tipo = getattr(event, "type", None) or (event.get("type") if isinstance(event, dict) else "") or ""

    # PIX (21/12): pagamento com confirmacao tardia chega como
    # checkout.session.completed com payment_status=unpaid. A confirmacao
    # real vem depois em checkout.session.async_payment_succeeded.
    # Antes deste ajuste o Pix nunca entrava no if e nada era entregue.
    if tipo in ("checkout.session.completed",
                "checkout.session.async_payment_succeeded"):
        try:
            session = event["data"]["object"]
            meta = getattr(session, "metadata", None) or {}
            if hasattr(meta, "to_dict"):
                meta = meta.to_dict()
            sid = getattr(session, "id", "") or ""
            pstatus = getattr(session, "payment_status", "") or ""
            prod = (meta.get("tipo") or "").strip().lower()
            logger.info(f"Webhook {tipo}: {sid} tipo={prod or '?'} status={pstatus}")

            if pstatus == "unpaid":
                logger.info(f"Webhook {sid}: ainda nao pago (Pix/boleto). "
                            f"Aguardando async_payment_succeeded.")
                return {"status": "pending"}

            if _ja_entregue(sid):
                logger.info(f"Webhook {sid}: ja entregue. Duplicata ignorada.")
                return {"status": "duplicate"}

            if prod == "coletivo":
                _emitir_e_enviar_bonus(session, meta, sid)
                _marcar_entregue(sid, _email_da_sessao(session, meta), prod or "coletivo",
                                 float(getattr(session, "amount_total", 0) or 0) / 100)
            else:
                _ok_envio = _entregar_por_email(session, meta, sid)
                if _ok_envio:
                    _marcar_entregue(sid, _email_da_sessao(session, meta), prod or "express",
                                     float(getattr(session, "amount_total", 0) or 0) / 100)
                else:
                    logger.error(f"Entrega {sid}: NAO entregue. Nao marcado como entregue.")
                    return JSONResponse(status_code=500,
                                        content={"status": "error", "motivo": "entrega_falhou"})
        except Exception as e:
            logger.exception(f"Webhook entrega: {e}")
            return JSONResponse(status_code=500,
                                content={"status": "error", "motivo": str(e)[:200]})
    return {"status": "success"}

# ===== ENTREGA: controle de duplicidade e envio por e-mail =====

EMAIL_ENTREGA = {
    "pt": {
        "assunto": "Seu {produto} - A1ELOS",
        "ola": "Ola, {nome}!",
        "ok": "Pagamento confirmado. Seu {produto} esta pronto.",
        "link": "Baixe aqui (link permanente): {link}",
        "guarde": "Guarde este e-mail. O link continua valido e pode ser usado sempre que precisar do documento.",
    },
    "en": {
        "assunto": "Your {produto} - A1ELOS",
        "ola": "Hello, {nome}!",
        "ok": "Payment confirmed. Your {produto} is ready.",
        "link": "Download here (permanent link): {link}",
        "guarde": "Keep this e-mail. The link stays valid and can be used whenever you need the document again.",
    },
    "es": {
        "assunto": "Su {produto} - A1ELOS",
        "ola": "Hola, {nome}!",
        "ok": "Pago confirmado. Su {produto} esta listo.",
        "link": "Descargue aqui (enlace permanente): {link}",
        "guarde": "Guarde este correo. El enlace sigue valido y puede usarlo siempre que necesite el documento.",
    },
}


def _ja_entregue(sid: str) -> bool:
    """True se este checkout ja foi entregue. Evita e-mail duplicado
    quando o Stripe reenvia o mesmo evento."""
    try:
        db = SessionLocal()
        try:
            return db.query(Order).filter(
                Order.payment_id == sid,
                Order.status == "delivered",
            ).first() is not None
        finally:
            db.close()
    except Exception as e:
        logger.error(f"_ja_entregue({sid}): {e}")
        return False


def _marcar_entregue(sid: str, email: str, produto: str, valor: float) -> None:
    try:
        db = SessionLocal()
        try:
            row = db.query(Order).filter(Order.payment_id == sid).first()
            if row:
                row.status = "delivered"
            else:
                db.add(Order(id=uuid.uuid4().hex[:12],
                             email=email or "sem-email",
                             product=produto,
                             price=valor,
                             status="delivered",
                             payment_id=sid))
            db.commit()
        finally:
            db.close()
    except Exception as e:
        logger.error(f"_marcar_entregue({sid}): {e}")


def _email_da_sessao(session, meta) -> str:
    """O e-mail do comprador pode estar em tres lugares. Verificado em 21/12
    no evento real: metadata.email vem vazio, customer_email vem null,
    e o e-mail de verdade fica em customer_details.email."""
    cand = (meta.get("email") or "").strip()
    if cand:
        return cand
    ce = getattr(session, "customer_email", None) or ""
    if str(ce).strip():
        return str(ce).strip()
    cd = getattr(session, "customer_details", None)
    if cd is not None:
        try:
            v = cd.get("email") if hasattr(cd, "get") else getattr(cd, "email", None)
        except Exception:
            v = getattr(cd, "email", None)
        if v and str(v).strip():
            return str(v).strip()
    return ""


def _entregar_por_email(session, meta, sid: str) -> None:
    """Envia o produto por e-mail com link permanente.
    O link /r/{sid} regenera o PDF sob demanda e ja valida payment_status == paid."""
    email = _email_da_sessao(session, meta)
    if not email:
        logger.error(f"Entrega {sid}: sem e-mail em metadata, customer_email nem customer_details")
        return False

    prod = (meta.get("tipo") or "express").strip().lower()
    lang = (meta.get("lang") or "pt").strip().lower()
    nome = (meta.get("nome") or "Cliente").strip()
    nome_prod = PRODUTO_NOME_BONUS.get(prod, prod)
    link = f"{BASE_URL}/r/{sid}"

    T = EMAIL_ENTREGA.get(lang) or EMAIL_ENTREGA["en"]
    corpo = "\n".join([
        T["ola"].format(nome=nome),
        "",
        T["ok"].format(produto=nome_prod),
        "",
        T["link"].format(link=link),
        "",
        T["guarde"],
        "",
        "A1ELOS Assessoria e Consultoria",
    ])
    ok = _enviar_email_simples(email, T["assunto"].format(produto=nome_prod), corpo)
    logger.info(f"Entrega {sid}: e-mail={'ok' if ok else 'FALHOU'} para {email}")
    return bool(ok)


# ===== BONUS: emissao e entrega no pagamento confirmado =====

NOME_PRODUTOS_BONUS = {
    "nome_pet", "nickname", "nome_dominio", "nome_canal",
    "nome_equipe", "nome_projeto", "nome_evento", "nome_ong",
}

PRODUTO_NOME_BONUS = {
    "express": "Mapa Express", "vida": "Qual Vida/Ano", "completo": "Mapa Completo",
    "ia": "Pesquisa IA de Nomes", "urna": "Validacao Nome de Urna",
    "eleitoral": "Numero Eleitoral", "imovel": "Numero do Imovel",
    "calendario": "Calendario Mensal Energetico", "artistico": "Validacao Nome Artistico",
    "bebe": "Planejamento Nome de Bebe", "assinatura": "Validacao de Assinaturas",
    "negocio": "Nome para Negocio/Produto", "casal": "Mapa do Casal",
    "familia": "Mapa Familia Premium", "coletivo": "Bonus Coletivo",
    "compatibilidade_equipes": "Compatibilidade de Equipes",
    "nome_pet": "Nome do Pet", "nickname": "Nickname Digital",
    "nome_dominio": "Nome do Dominio", "nome_canal": "Nome do Canal",
    "nome_equipe": "Nome da Equipe", "nome_ong": "Nome de ONG/Instituto/Fundacao",
    "nome_projeto": "Nome do Projeto", "nome_evento": "Nome do Evento",
}


def _corpo_email_bonus(empresa, codigos, pedido):
    """Texto do e-mail com os codigos. Um bloco por produto."""
    por_produto = {}
    for c in codigos:
        por_produto.setdefault(c["produto"], []).append(c["codigo"])
    L = []
    L.append(f"Ola, {empresa or 'cliente'}!")
    L.append("")
    L.append("Seu pedido de Bonus Coletivo foi confirmado. Aqui estao os codigos.")
    L.append("")
    for prod, lista in por_produto.items():
        nome = PRODUTO_NOME_BONUS.get(prod, prod)
        L.append(f"--- {nome} ({len(lista)} codigo(s)) ---")
        for cod in lista:
            L.append(f"   {cod}")
        L.append("")
    L.append("Como usar:")
    L.append("1. Entregue um codigo a cada pessoa.")
    L.append("2. Ela abre " + BASE_URL + ", vai em Bonus e digita o codigo.")
    L.append("3. O produto e liberado sem pagamento.")
    L.append("")
    L.append("Cada codigo vale uma vez. O mesmo codigo nao pode ser usado duas vezes.")
    L.append("")
    L.append(f"Pedido: {pedido}")
    L.append("")
    L.append("A1ELOS Assessoria e Consultoria")
    # DUNS no e-mail (Antonio, 10/12): reconhecido internacionalmente.
    L.append("DUNS 942242668")
    return "\n".join(L)


def _emitir_e_enviar_bonus(session, meta, sid):
    """Emite os codigos do pedido pago e manda por e-mail ao comprador.

    Idempotente: o Stripe reenvia webhooks, e emitir duas vezes daria codigos
    duplicados para o mesmo pedido. `bonus.emitir` devolve os existentes.
    """
    email = ""
    empresa = ""
    try:
        dados = getattr(session, "customer_details", None) or {}
        if hasattr(dados, "to_dict"):
            dados = dados.to_dict()
        email = (dados or {}).get("email") or ""
        empresa = (dados or {}).get("name") or ""
    except Exception:
        pass
    email = email or (meta.get("email") or "")
    empresa = empresa or (meta.get("empresa") or "")

    try:
        itens = json.loads(meta.get("itens") or "[]")
    except Exception:
        itens = []
    if not itens:
        logger.error("bonus: pedido %s sem itens no metadata", sid)
        return []

    try:
        codigos = _bonus.emitir(itens, pedido=sid, email_comprador=email, empresa=empresa)
    except Exception as e:
        logger.error("bonus: falha ao emitir para %s: %s", sid, e)
        return []

    # PDF COM OS CODIGOS (Antonio, 10/12): o comprador imprime e distribui.
    # Gerado sempre, mesmo sem e-mail — fica disponivel na pagina de sucesso.
    try:
        import pdf_bonus as _pb
        _pdf_bonus = _pb._code_pdf(codigos, pedido=sid, empresa=empresa,
                                   lang=(meta.get("lang") or "pt"))
        logger.info("bonus: pdf do pedido %s em %s", sid, _pdf_bonus)
    except Exception as _e:
        logger.error("bonus: falha ao gerar o PDF do pedido %s: %s", sid, _e)

    if codigos and email:
        corpo = _corpo_email_bonus(empresa, codigos, sid)
        ok = _enviar_email_simples(
            email, f"Seus {len(codigos)} codigos de bonus A1ELOS", corpo)
        if ok:
            try:
                _bonus.marcar_emitido([c["codigo"] for c in codigos])
            except Exception:
                pass
        else:
            logger.error("bonus: e-mail falhou para %s; codigos emitidos e reenviáveis", email)

    # avisa o admin de qualquer forma: e a venda, e o controle
    try:
        _enviar_email_simples(
            ADMIN_EMAIL,
            f"Bonus Coletivo pago: {len(codigos)} codigo(s)",
            f"Empresa: {empresa}\nE-mail: {email}\nPedido: {sid}\n"
            f"Codigos: {len(codigos)}\nItens: {json.dumps(itens)}")
    except Exception:
        pass
    return codigos


# ===== SISTEMA DE BONUS =====
ARQ_BONUS = "bonus_codes.json"

def _carregar_codigos():
    try:
        with open(ARQ_BONUS, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return {}

def _salvar_codigos(dados):
    with open(ARQ_BONUS, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)

# ===== VALIDAÇÃO DE CÓDIGOS (Opção C - base-32 + check digit) =====
COD_ALFABETO = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"

def _checksum(base):
    soma = sum(COD_ALFABETO.index(ch) for ch in base)
    return COD_ALFABETO[soma % len(COD_ALFABETO)]

def _gerar_codigo_bonus():
    base = "".join(secrets.choice(COD_ALFABETO) for _ in range(7))
    return f"A1-{base[:4]}-{base[4:]}{_checksum(base)}"

def _gerar_codigos_para_itens(itens):
    codigos = _carregar_codigos()
    gerados = []
    for item in itens:
        pid = item.get("id")
        qtd = int(item.get("qtd", 0))
        for _ in range(qtd):
            cod = _gerar_codigo_bonus()
            codigos[cod] = {"produto": pid, "usado": False}
            gerados.append({"codigo": cod, "produto": pid})
    _salvar_codigos(codigos)
    return gerados

@app.post("/ativar-bonus")
async def ativar_bonus(req: AtivarBonusReq):
    cod = _bonus.normalizar(req.codigo)
    if not _bonus.codigo_valido(cod):
        return {"ok": False, "msg": "Codigo invalido", "motivo": "formato"}
    info = _bonus.consultar(cod)
    if not info:
        return {"ok": False, "msg": "Codigo nao encontrado", "motivo": "nao_encontrado"}
    if info.get("usado"):
        return {"ok": False, "msg": "Codigo ja utilizado", "motivo": "ja_usado"}
    prod = info.get("produto") or ""
    return {"ok": True, "produto": prod, "liberacao": "gerar",
            "target": PRODUTO_TARGET.get(prod, "inicio"),
            "nome_produto": PRODUTO_NOME_BONUS.get(prod, prod),
            "msg": "Codigo ativado"}

async def gerar_codigos_coletivo(req: BonusReq):
    if not req.motivo:
        raise HTTPException(400, "Motivo obrigatorio")
    itens = [{"id": "express", "qtd": 1}]
    gerados = _gerar_codigos_para_itens(itens)
    return {"ok": True, "gerados": gerados, "motivo": req.motivo}

@app.post("/sugestao")
async def receber_sugestao(
    background: BackgroundTasks,
    nome: str = Form(...),
    email: str = Form(...),
    mensagem: str = Form(...),
    documento: UploadFile = File(None),
):
    """Recebe a sugestao do site.

    O envio do e-mail vai para BackgroundTasks: antes era sincrono dentro da
    requisicao e a resposta levava 135s (medido), acima do corte de 100s do
    Render. O cliente preenchia, enviava, e via erro sem que nada estivesse
    errado. Agora responde na hora e o e-mail sai depois.
    """
    if not email or "@" not in email:
        raise HTTPException(status_code=400, detail="E-mail obrigatório para resposta e envio do bônus.")
    anexo = None
    if documento and documento.filename:
        if not documento.filename.lower().endswith(".pdf"):
            raise HTTPException(status_code=400, detail="Apenas PDF é aceito.")
        anexo = await documento.read()
    corpo = f"Sugestão de {nome} ({email}):\n\n{mensagem}"
    if anexo:
        corpo += f"\n\n[Anexo PDF recebido: {documento.filename}, {len(anexo)} bytes]"
    logger.info("Sugestao recebida de %s (%s), %d chars", nome, email, len(mensagem))

    # Guarda no banco: e o unico jeito de, no aniversario de 2 anos, saber
    # QUAIS ideias foram aproveitadas e QUEM as enviou (o e-mail e a excecao
    # de sigilo que o Antonio autorizou para responder e premiar).
    try:
        _db = SessionLocal()
        try:
            _db.add(Sugestao(nome=(nome or "")[:200], email=(email or "")[:200],
                             mensagem=mensagem, tem_anexo=bool(anexo)))
            _db.commit()
        finally:
            _db.close()
    except Exception as _e_sug:
        logger.error("Sugestao nao gravada no banco: %s", _e_sug)

    background.add_task(_enviar_email_simples, ADMIN_EMAIL,
                        "Nova Sugestão A1ELOS", corpo)
    return {"ok": True}

@app.get("/admin/testar-email")
def admin_testar_email(token: str = "", para: str = ""):
    """Dispara um e-mail de verdade pelos caminhos de API HTTP (Brevo/Resend).

    DIAGNOSTICO (10/12): prova ponta a ponta que a chave funciona e que o
    remetente esta aceito pelo provedor. Preso ao ADMIN_TOKEN.
    """
    _adm = os.getenv("ADMIN_TOKEN") or ""
    if not _adm:
        raise HTTPException(status_code=404)
    if token != _adm:
        raise HTTPException(status_code=403)
    destino = (para or "").strip() or FROM_EMAIL
    res = {"remetente": FROM_EMAIL,
           "brevo_configurada": bool(os.getenv("BREVO_API_KEY", "").strip()),
           "resend_configurada": bool(os.getenv("RESEND_API_KEY", "").strip()),
           "destino": destino}
    if os.getenv("BREVO_API_KEY", "").strip():
        res["brevo"] = _enviar_email_brevo(
            destino, "A1ELOS — teste de envio",
            "Teste do envio pelo site global-numerology.\n\n"
            "Se esta mensagem chegou, o caminho de e-mail esta funcionando.")
    if os.getenv("RESEND_API_KEY", "").strip():
        res["resend"] = _enviar_email_api_http(
            destino, "A1ELOS — teste de envio", "Teste do envio pelo site.")
    res["sucesso"] = bool(res.get("brevo") or res.get("resend"))
    res["ultimo_erro"] = _ULTIMO_ERRO_EMAIL
    try:
        import httpx as _h
        res["ip_de_saida_do_render"] = _h.get("https://api.ipify.org", timeout=10).text.strip()
    except Exception:
        res["ip_de_saida_do_render"] = "?"
    return res


@app.get("/admin/testar-smtp")
def admin_testar_smtp(token: str = "", enviar: int = 0, para: str = "", hosts: str = ""):
    """DIAGNOSTICO (09/12): diz QUAL endpoint SMTP responde e se o login passa.
    Existe porque o sandbox de desenvolvimento bloqueia toda porta SMTP — sem
    isto eu teria que adivinhar entre email-ssl.com.br e smtplw.com.br.
    Nao envia nada por padrao (enviar=0): so conecta, faz o handshake e o
    login. Com enviar=1 manda uma mensagem de teste para `para`."""
    _adm = os.getenv("ADMIN_TOKEN") or ""
    if not _adm:
        raise HTTPException(status_code=404)
    if token != _adm:
        raise HTTPException(status_code=403)
    _senha = os.getenv("SMTP_PASS") or os.getenv("SMTP_PASSWORD")
    _usuario = os.getenv("SMTP_USER") or os.getenv("SMTP_USERNAME")
    _host = os.getenv("SMTP_HOST") or "email-ssl.com.br"
    _porta = int(os.getenv("SMTP_PORT") or "465")
    _cands = []
    # porta/host customizados por query, para eu testar sem novo deploy
    for _par in (hosts or "").split(","):
        _par = _par.strip()
        if ":" in _par:
            _hh, _pp = _par.rsplit(":", 1)
            try:
                _cands.append((_hh, int(_pp)))
            except Exception:
                pass
    for _h, _p in ((_host, _porta), ("email-ssl.com.br", 465),
                   ("smtp.locaweb.com.br", 587), ("smtp.locaweb.com.br", 465),
                   ("smtplw.com.br", 587), ("smtp.locaweb.com.br", 2525),
                   ("email-ssl.com.br", 2525), ("smtp.locaweb.com.br", 25)):
        if (_h, _p) not in _cands:
            _cands.append((_h, _p))
    res = []
    for _h, _p in _cands:
        item = {"host": _h, "porta": _p, "conectou": False, "login": False,
                "enviou": False, "erro": None}
        try:
            if _p == 465:
                srv = smtplib.SMTP_SSL(_h, _p, timeout=15)
            else:
                srv = smtplib.SMTP(_h, _p, timeout=15)
            item["conectou"] = True
            if _p != 465:
                try:
                    srv.starttls()
                except Exception:
                    pass
            srv.login(_usuario, _senha)
            item["login"] = True
            if enviar and para:
                from email.message import EmailMessage as _EM
                em = _EM()
                em["From"] = FROM_EMAIL
                em["To"] = para
                em["Subject"] = "A1ELOS - teste de SMTP"
                em.set_content("Teste do envio pelo site. Endpoint: %s:%s" % (_h, _p))
                srv.send_message(em)
                item["enviou"] = True
            srv.quit()
            res.append(item)
            break
        except Exception as _e:
            item["erro"] = "%s: %s" % (type(_e).__name__, str(_e)[:160])
            res.append(item)
    return {"remetente": FROM_EMAIL, "usuario": _usuario,
            "tentativas": res, "funcionou": any(r["login"] for r in res)}


@app.get("/admin/sugestoes")
async def admin_sugestoes(request: Request, token: str = "", so_aproveitadas: int = 0):
    """Lista as sugestoes para a curadoria.

    Protegida por ADMIN_TOKEN (env). Sem a variavel configurada a rota responde
    404 — nao fica aberta. O Antonio precisa dela no aniversario de 2 anos para
    saber quais ideias foram aproveitadas e quem premiar.
    """
    esperado = os.getenv("ADMIN_TOKEN")
    if not esperado:
        raise HTTPException(status_code=404)
    if token != esperado:
        raise HTTPException(status_code=403)
    db = SessionLocal()
    try:
        q = db.query(Sugestao).order_by(Sugestao.criada_em.desc())
        if so_aproveitadas:
            q = q.filter(Sugestao.aproveitada == True)  # noqa: E712
        return {"total": q.count(),
                "itens": [{"id": x.id, "nome": x.nome, "email": x.email,
                           "mensagem": x.mensagem,
                           "aproveitada": x.aproveitada,
                           "premiada": x.premiada,
                           "em": x.criada_em.isoformat() if x.criada_em else None}
                          for x in q.limit(500).all()]}
    finally:
        db.close()


@app.post("/admin/sugestoes/{sid}")
async def admin_marcar(sid: int, request: Request, token: str = "",
                       aproveitada: int = 0, premiada: int = 0):
    """Marca uma sugestao como aproveitada (e/ou premiada)."""
    esperado = os.getenv("ADMIN_TOKEN")
    if not esperado:
        raise HTTPException(status_code=404)
    if token != esperado:
        raise HTTPException(status_code=403)
    db = SessionLocal()
    try:
        x = db.query(Sugestao).filter(Sugestao.id == sid).first()
        if not x:
            raise HTTPException(status_code=404, detail="Sugestao nao encontrada")
        x.aproveitada = bool(aproveitada)
        x.premiada = bool(premiada)
        x.avaliada_em = datetime.utcnow()
        db.commit()
        return {"ok": True, "id": sid}
    finally:
        db.close()


def _cod_valido(codigo: str) -> bool:
    c = "".join(ch for ch in (codigo or "").upper() if ch.isalnum())
    if len(c) != 10 or c[:2] != "A1": return False
    return _checksum(c[2:9]) == c[9]

def _entregar_pdf_bonus(pf, nome_exib, produto, lang):
    """Copia o PDF para /static/relatorios e devolve a pagina de sucesso."""
    if not (pf and os.path.exists(pf)):
        raise HTTPException(500, "Relatorio indisponivel")
    os.makedirs(DIR_RELATORIOS, exist_ok=True)
    _limpar_expirados()
    nome_arq = f"{uuid.uuid4().hex}.pdf"
    with open(pf, "rb") as fo, open(os.path.join(DIR_RELATORIOS, nome_arq), "wb") as fn:
        fn.write(fo.read())
    try:
        os.remove(pf)
    except Exception:
        pass
    pn = PRODUTOS.get(lang, PRODUTOS["pt"]).get(produto, produto)
    return pagina_sucesso(None, nome_exib, pn, lang, nome_arq=nome_arq,
                          url_pdf=f"/static/relatorios/{nome_arq}")

@app.get("/bonus/gerar")
async def bonus_gerar(lang: str = "pt", produto: str = "", bonus: str = "",
                      dado: str = "", dado2: str = "", dado3: str = "",
                      nome: str = "", nascimento: str = "", energia: str = "",
                      tipo: str = "", sexo: str = ""):
    """Gera o produto liberado por um código de bônus, sem cobrar.

    O consumo acontece AQUI, não em /ativar-bonus. A ativação apenas confere
    e anuncia o produto; o código só é gasto quando o PDF é realmente pedido,
    senão quem fecha a aba antes de gerar perde o bônus.
    """
    cod = _bonus.normalizar(bonus or "")
    if not _bonus.codigo_valido(cod):
        raise HTTPException(400, "Codigo invalido")

    info = _bonus.consultar(cod)
    if not info:
        raise HTTPException(404, "Codigo nao encontrado")
    if info.get("produto") != produto:
        raise HTTPException(400, "Este codigo libera outro produto")
    if info.get("usado"):
        raise HTTPException(400, "Este codigo ja foi utilizado")

    # Consumo atômico: se dois cliques chegarem juntos, só um passa daqui.
    r = _bonus.resgatar(cod)
    if not r.get("ok"):
        motivo = r.get("motivo")
        if motivo == "ja_usado":
            raise HTTPException(400, "Este codigo ja foi utilizado")
        raise HTTPException(400, "Codigo invalido")

    # monta os dados como o fluxo pago faz
    nome_exib = nome or dado or "Cliente"

    # urna e eleitoral nao passam pelo gerar_pdf generico: precisam dos nomes
    # (urna) ou da sigla (eleitoral) e tem rota propria. Sem isto o bonus
    # entregava um PDF de 13 caracteres para quem resgatou urna.
    if produto == "urna":
        nomes = [n.strip() for n in (dado, dado2, dado3) if n and n.strip()]
        if not nomes:
            raise HTTPException(400, "Informe o nome para validar")
        try:
            res, ideal, sugs = validar_nomes_urna(
                nomes, tipo or "vereador", lang=lang,
                genero=(sexo or "masculino"), nome_base=nome_exib)
            cl = CARGO_INFO.get(tipo or "vereador", {}).get("label", tipo)
            dados_urna = {"nome_completo": nome_exib, "cargo_label": cl,
                          "resultados": res, "sugestoes": sugs, "ideal": ideal}
            pf = gerar_pdf("urna", dados_urna, lang, nome_exib, "")
        except HTTPException:
            raise
        except Exception as e:
            logger.error("bonus/gerar urna: %s", e)
            raise HTTPException(500, "Falha ao gerar o relatorio")
        return _entregar_pdf_bonus(pf, nome_exib, produto, lang)

    try:
        # produtos de NOME nao usam data de nascimento: calc_mapa estoura
        # ("String does not contain a date") se receber string vazia
        if produto in NOME_PRODUTOS_BONUS:
            data = {"dado": dado or "", "dado2": dado2 or "", "dado3": dado3 or "",
                    "energia": energia or "", "tipo": tipo or "",
                    "sexo": sexo or "", "nome": nome_exib}
        else:
            data = calc_mapa(nome_exib, nascimento)
            data["dado"] = dado or ""
        pf = gerar_pdf(produto, data, lang, nome_exib, nascimento, dado=dado,
                       dado2=dado2, dado3=dado3, energia=energia, tipo=tipo, sexo=sexo)
    except Exception as e:
        logger.error("bonus/gerar %s: %s", produto, e)
        raise HTTPException(500, "Falha ao gerar o relatorio")

    return _entregar_pdf_bonus(pf, nome_exib, produto, lang)


@app.post("/api/bonus/reenviar")
async def reenviar_bonus(req: ReenviarBonusReq):
    """Reenvia os codigos de um pedido. Para quando o e-mail nao chegou."""
    codigos = _bonus.listar_por_pedido(req.pedido)
    if not codigos:
        return {"ok": False, "msg": "Pedido nao encontrado"}
    corpo = _corpo_email_bonus(req.empresa or "", codigos, req.pedido)
    ok = _enviar_email_simples(req.email, "Seus codigos de bonus A1ELOS", corpo)
    if ok:
        try:
            _bonus.marcar_emitido([c["codigo"] for c in codigos])
        except Exception:
            pass
    # SE O E-MAIL NAO SAI, OS CODIGOS VAO NA RESPOSTA (09/12). Antes o reenvio
    # devolvia ok:false e nada mais: com o SMTP bloqueado pelo Render Free, o
    # comprador ficava sem os codigos por qualquer caminho. Agora, quando o
    # envio falha, a propria resposta os entrega para a tela.
    resp = {"ok": bool(ok), "quantidade": len(codigos)}
    if not ok:
        resp["codigos"] = [c["codigo"] for c in codigos]
        resp["aviso"] = "O e-mail nao pode ser enviado; guarde os codigos abaixo."
    return resp


@app.get("/api/bonus/painel")
async def painel_bonus(token: str = ""):
    """Numeros do sistema de bonus. Protegido por um token simples."""
    esperado = os.getenv("BONUS_PAINEL_TOKEN", "")
    if not esperado or token != esperado:
        raise HTTPException(403, "Token invalido")
    try:
        return {"ok": True, "numeros": _bonus.contar()}
    except Exception as e:
        return {"ok": False, "msg": str(e)}


@app.post("/api/negociacao")
async def negociar_bonus(req: NegociacaoReq, background: BackgroundTasks):
    """Pedido de proposta para grandes volumes (acima de 2.000 unidades).

    Esse era o unico caminho do empresario que nao deixava rastro nenhum:
    dependia so do e-mail, e se o SMTP falhasse o pedido sumia. Agora grava
    no banco primeiro (a mesma tabela de sugestoes, marcada pela origem) e
    responde ok mesmo se o e-mail atrasar.
    """
    corpo = (f"PEDIDO SOB CONSULTA — BÔNUS COLETIVO (desconto progressivo)\n\n"
             f"Nome: {req.nome}\nEmpresa: {req.empresa}\nE-mail: {req.email}\n"
             f"Quantidade estimada: {req.quantidade}\n\n"
             f"Mensagem: {req.mensagem or '-'}")
    logger.info("Negociacao coletivo: %s / %s / %s un.", req.nome, req.empresa, req.quantidade)
    try:
        _db = SessionLocal()
        try:
            _db.add(Sugestao(nome=("NEGOCIAÇÃO — " + (req.empresa or req.nome or ""))[:200],
                             email=(req.email or "")[:200],
                             mensagem=("[coletivo] %s unidades — %s | %s"
                                       % (req.quantidade, req.empresa or "-",
                                          req.mensagem or "-"))))
            _db.commit()
        finally:
            _db.close()
    except Exception as _e_neg:
        logger.error("Negociacao nao gravada: %s", _e_neg)
    background.add_task(_enviar_email_simples, ADMIN_EMAIL,
                        "Novo pedido sob consulta - Bônus Coletivo A1ELOS", corpo)
    return {"ok": True}

# ===== SISTEMA DE PUBLICIDADE GEOLOCALIZADA (resgatado do main anterior) =====
ARQ_BANNERS = "static/banners.json"
PAIS_CONTINENTE = {
    "BR":"SA","AR":"SA","CL":"SA","CO":"SA","PE":"SA","UY":"SA","PY":"SA","BO":"SA","EC":"SA","VE":"SA",
    "US":"NA","CA":"NA","MX":"NA",
    "PT":"EU","ES":"EU","FR":"EU","DE":"EU","IT":"EU","GB":"EU","RU":"EU","NL":"EU","BE":"EU","CH":"EU","AT":"EU","IE":"EU",
    "CN":"AS","JP":"AS","IN":"AS","KR":"AS","SA":"AS","AE":"AS","IL":"AS","TR":"AS","ID":"AS","PK":"AS","BD":"AS",
    "EG":"AF","NG":"AF","ZA":"AF","KE":"AF","MA":"AF",
    "AU":"OC","NZ":"OC"
}
def _carregar_banners():
    try:
        with open(ARQ_BANNERS, "r", encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return []
def _salvar_banners(banners):
    with open(ARQ_BANNERS, "w", encoding="utf-8") as f:
        json.dump(banners, f, ensure_ascii=False, indent=2)

@app.get("/api/banner")
async def get_banner(posicao: str = "topo", pais: str = "BR"):
    banners = _carregar_banners()
    if not banners:
        return {"ok": False, "banners": []}
    continente = PAIS_CONTINENTE.get(pais.upper(), "")
    hoje = date.today().isoformat()
    ativos = []
    for b in banners:
        if not b.get("ativo") or b.get("posicao") != posicao:
            continue
        if b.get("tipo") == "temporario":
            if b.get("data_fim") and hoje > b["data_fim"]:
                continue
            if b.get("data_inicio") and hoje < b["data_inicio"]:
                continue
        ativos.append(b)
    if not ativos:
        return {"ok": False, "banners": []}
    def grau(b):
        if b.get("escopo") == "pais":
            return 3 if b.get("pais") == pais.upper() else 0
        if b.get("escopo") == "continente":
            return 2 if b.get("continente") == continente else 0
        return 1
    ativos.sort(key=grau, reverse=True)
    grau_max = grau(ativos[0])
    ativos = [b for b in ativos if grau(b) == grau_max]
    return {"ok": True, "banners": ativos, "banner": ativos[0]}

# ===== VIS LEVE =====
# Integracao leve: o painel roda no navegador do visitante. O servidor so
# entrega o cliente (static/vis-leve.js) e o JSON com os textos. Nenhuma
# fonte CJK no Render: quando o idioma exige, o navegador busca a fonte no
# GitHub Pages do VIS.
try:
    from vis_leve.api import registrar as _registrar_vis
    _registrar_vis(app, produto_padrao="Mapa Numerologico")
    logger.info("VIS leve registrado em /api/vis")
except Exception as _e_vis:
    logger.warning("VIS leve nao registrado: %s", _e_vis)


@app.get("/api/vis/painel.js")
def vis_painel_js():
    """O cliente do VIS, servido pelo proprio site.

    `fontes` aponta para o GitHub Pages do VIS: as fontes de japones e
    chines ficam la, nao no Render. Assim o plano free nao carrega 4,7 MB
    que quase ninguem pede.
    """
    aqui = os.path.dirname(os.path.abspath(__file__))
    caminho = os.path.join(aqui, "static", "vis-leve.js")
    try:
        with open(caminho, "r", encoding="utf-8") as f:
            corpo = f.read()
    except FileNotFoundError:
        raise HTTPException(status_code=404, detail="vis-leve.js ausente")
    corpo = corpo.replace('var SOBERANO = "https://arvigne-a1elos.github.io/VIS/";',
                          'var SOBERANO = "/static/";')
    return Response(content=corpo, media_type="application/javascript",
                    headers={"Cache-Control": "public, max-age=3600"})


# ===== CONTADOR DE VISITAS (10/12) =====
# Por que aqui e nao num servico de terceiro: nao existe geolocalizacao por IP
# gratuita que aguente um contador, e o site ja esta atras do Cloudflare, que
# entrega pais e cidade no cabecalho sem custo. Os 6 sites usam este mesmo
# contador por uma linha de <script>.
try:
    if Visita is not None:
        import contador_rotas as _cont_rotas
        _cont_rotas.registrar(app, SessionLocal, Visita)

        @app.get("/api/visitas.js")
        def __visitas_js():
            from fastapi.responses import FileResponse
            _aqui = os.path.dirname(os.path.abspath(__file__))
            return FileResponse(os.path.join(_aqui, "static", "visitas.js"),
                                media_type="application/javascript",
                                headers={"Cache-Control": "public, max-age=3600"})
except Exception as _e_rot:
    logger.error(f"rotas do contador nao ligadas: {_e_rot}")
