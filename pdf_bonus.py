# -*- coding: utf-8 -*-
"""PDF de códigos do Bônus Coletivo — para o comprador imprimir e distribuir.

Pedido do Antonio (10/12): o comprador precisa RECEBER os códigos em PDF,
com identificação interna por produto, para saber quantos de cada foram
solicitados e conferir a entrega.

Formato:
  - página 1: resumo do pedido (quantos códigos, por produto, lote interno)
  - páginas seguintes: os códigos, em colunas, com o produto de cada um
  - se o pedido tem UM produto só, sai a LISTA LIMPA: só os códigos, para
    imprimir e cortar, sem nada que ajude a saber de onde vieram.
"""
import os
import uuid
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.lib import colors

# Nomes de exibicao dos produtos (o main tambem tem; repetido aqui para nao
# criar import circular main <-> pdf_bonus).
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

GOLD = colors.HexColor("#C9A94E")
DARK = colors.HexColor("#1A1A1A")
GRAY = colors.HexColor("#8A8A8A")
LGRAY = colors.HexColor("#F4F1E8")

_CAMINHOS = ["static/fonts/DejaVuSans.ttf", "fonts/DejaVuSans.ttf",
             "static/fonts/DejaVuSans.ttf"]
_CAMINHOS_B = ["static/fonts/DejaVuSans-Bold.ttf", "fonts/DejaVuSans-Bold.ttf",
               "static/fonts/DejaVuSans-Bold.ttf"]


def _fonte(nome, caminhos):
    for p in caminhos:
        try:
            if os.path.exists(p):
                pdfmetrics.registerFont(TTFont(nome, p))
                return nome
        except Exception:
            continue
    return "Helvetica"


COD_TXT = {
 "pt": {"titulo":"A1ELOS — Códigos de Bônus","lista":"%d códigos — imprima, recorte e entregue um a cada pessoa.",
        "lista2":"Registre sempre em CAIXA ALTA. Os símbolos fazem parte do código.",
        "pedido":"Pedido %s · Lote %s","resumo":"Resumo do pedido",
        "col_prod":"Produto","col_cod":"Código interno","col_qtd":"Quantidade","total":"TOTAL",
        "interno":"O código interno (A1-LOTE-PRODUTO) identifica o que foi comprado sem revelar o código de resgate. Cada código vale uma vez, em qualquer produto do site.",
        "aviso":"<b>REGISTRE O CÓDIGO EM CAIXA ALTA.</b> O código usa só letras maiúsculas, números e símbolos. Escreva sempre em MAIÚSCULAS na sua lista ou cadastro — é o formato que não gera dúvida no papel e ao passar por telefone. O site também aceita minúscula, mas a sua lista precisa ser confiável.",
        "simbolos":"Os símbolos (! @ $ % * + - _ = : ; . , ~) fazem parte do código e devem ser repassados: são eles que impedem a cópia.",
        "grupo":"%s — %d código(s)"},
 "en": {"titulo":"A1ELOS — Bonus Codes","lista":"%d codes — print, cut out and give one to each person.",
        "lista2":"Always record in UPPERCASE. The symbols are part of the code.",
        "pedido":"Order %s · Batch %s","resumo":"Order summary",
        "col_prod":"Product","col_cod":"Internal code","col_qtd":"Quantity","total":"TOTAL",
        "interno":"The internal code (A1-BATCH-PRODUCT) identifies what was purchased without revealing the redemption code. Each code is valid once, on any product on the site.",
        "aviso":"<b>RECORD THE CODE IN UPPERCASE.</b> The code uses only capital letters, numbers and symbols. Always write in UPPERCASE in your list or register — it is the format that leaves no doubt on paper or over the phone. The site also accepts lowercase, but your list must be reliable.",
        "simbolos":"The symbols (! @ $ % * + - _ = : ; . , ~) are part of the code and must be passed on: they are what prevents copying.",
        "grupo":"%s — %d code(s)"},
 "es": {"titulo":"A1ELOS — Códigos de Bono","lista":"%d códigos — imprima, recorte y entregue uno a cada persona.",
        "lista2":"Registre siempre en MAYÚSCULAS. Los símbolos forman parte del código.",
        "pedido":"Pedido %s · Lote %s","resumo":"Resumen del pedido",
        "col_prod":"Producto","col_cod":"Código interno","col_qtd":"Cantidad","total":"TOTAL",
        "interno":"El código interno (A1-LOTE-PRODUCTO) identifica lo comprado sin revelar el código de canje. Cada código vale una vez, en cualquier producto del sitio.",
        "aviso":"<b>REGISTRE EL CÓDIGO EN MAYÚSCULAS.</b> El código usa solo letras mayúsculas, números y símbolos. Escriba siempre en MAYÚSCULAS en su lista o registro — es el formato que no genera dudas en papel ni por teléfono. El sitio también acepta minúsculas, pero su lista debe ser confiable.",
        "simbolos":"Los símbolos (! @ $ % * + - _ = : ; . , ~) forman parte del código y deben transmitirse: son ellos los que impiden la copia.",
        "grupo":"%s — %d código(s)"},
 "it": {"titulo":"A1ELOS — Codici Bonus","lista":"%d codici — stampa, ritaglia e consegna uno a ciascuna persona.",
        "lista2":"Registra sempre in MAIUSCOLO. I simboli fanno parte del codice.",
        "pedido":"Ordine %s · Lotto %s","resumo":"Riepilogo dell'ordine",
        "col_prod":"Prodotto","col_cod":"Codice interno","col_qtd":"Quantità","total":"TOTALE",
        "interno":"Il codice interno (A1-LOTTO-PRODOTTO) identifica ciò che è stato acquistato senza rivelare il codice di riscatto. Ogni codice vale una volta, su qualsiasi prodotto del sito.",
        "aviso":"<b>REGISTRA IL CODICE IN MAIUSCOLO.</b> Il codice usa solo lettere maiuscole, numeri e simboli. Scrivi sempre in MAIUSCOLO nella tua lista o registro — è il formato che non lascia dubbi sulla carta e al telefono. Il sito accetta anche il minuscolo, ma la tua lista deve essere affidabile.",
        "simbolos":"I simboli (! @ $ % * + - _ = : ; . , ~) fanno parte del codice e devono essere trasmessi: sono ciò che impedisce la copia.",
        "grupo":"%s — %d codice/i"},
 "fr": {"titulo":"A1ELOS — Codes Bonus","lista":"%d codes — imprimez, découpez et remettez-en un à chaque personne.",
        "lista2":"Enregistrez toujours en MAJUSCULES. Les symboles font partie du code.",
        "pedido":"Commande %s · Lot %s","resumo":"Récapitulatif de la commande",
        "col_prod":"Produit","col_cod":"Code interne","col_qtd":"Quantité","total":"TOTAL",
        "interno":"Le code interne (A1-LOT-PRODUIT) identifie ce qui a été acheté sans révéler le code d'activation. Chaque code est valable une fois, sur tout produit du site.",
        "aviso":"<b>ENREGISTREZ LE CODE EN MAJUSCULES.</b> Le code n'utilise que des lettres majuscules, des chiffres et des symboles. Écrivez toujours en MAJUSCULES dans votre liste ou registre — c'est le format qui ne laisse aucun doute sur papier et au téléphone. Le site accepte aussi les minuscules, mais votre liste doit être fiable.",
        "simbolos":"Les symboles (! @ $ % * + - _ = : ; . , ~) font partie du code et doivent être transmis : ce sont eux qui empêchent la copie.",
        "grupo":"%s — %d code(s)"},
 "de": {"titulo":"A1ELOS — Bonus-Codes","lista":"%d Codes — drucken, ausschneiden und jedem eine geben.",
        "lista2":"Immer in GROSSBUCHSTABEN erfassen. Die Symbole gehören zum Code.",
        "pedido":"Bestellung %s · Charge %s","resumo":"Zusammenfassung der Bestellung",
        "col_prod":"Produkt","col_cod":"Interner Code","col_qtd":"Menge","total":"GESAMT",
        "interno":"Der interne Code (A1-CHARGE-PRODUKT) kennzeichnet den Kauf, ohne den Einlösecode preiszugeben. Jeder Code gilt einmal, für jedes Produkt der Website.",
        "aviso":"<b>ERFASSEN SIE DEN CODE IN GROSSBUCHSTABEN.</b> Der Code verwendet nur Großbuchstaben, Ziffern und Symbole. Schreiben Sie in Ihrer Liste immer in GROSSBUCHSTABEN — das ist das Format, das auf Papier und am Telefon keine Zweifel lässt. Die Website akzeptiert auch Kleinbuchstaben, aber Ihre Liste muss zuverlässig sein.",
        "simbolos":"Die Symbole (! @ $ % * + - _ = : ; . , ~) gehören zum Code und müssen weitergegeben werden: sie verhindern das Kopieren.",
        "grupo":"%s — %d Code(s)"},
 "ja": {"titulo":"A1ELOS — ボーナスコード","lista":"%d 個のコード — 印刷して切り取り、一人に1枚ずつ配布してください。",
        "lista2":"必ず大文字で記録してください。記号もコードの一部です。",
        "pedido":"注文 %s · ロット %s","resumo":"注文の概要",
        "col_prod":"製品","col_cod":"内部コード","col_qtd":"数量","total":"合計",
        "interno":"内部コード（A1-ロット-製品）は、引き換えコードを明かさずに購入内容を示します。各コードはサイト上のいずれかの製品で1回のみ有効です。",
        "aviso":"<b>コードは必ず大文字で記録してください。</b>コードは大文字、数字、記号のみを使用します。一覧や台帳には必ず大文字で書いてください。紙や電話で迷いが生じない形式です。サイトは小文字も受け付けますが、一覧は信頼できるものでなければなりません。",
        "simbolos":"記号（! @ $ % * + - _ = : ; . , ~）はコードの一部であり、そのまま伝えてください。コピーを防ぐのはこれらの記号です。",
        "grupo":"%s — %d 個のコード"},
 "zh": {"titulo":"A1ELOS — 赠码","lista":"%d 个代码 — 打印、剪开，每人发一张。",
        "lista2":"务必用大写记录。符号也是代码的一部分。",
        "pedido":"订单 %s · 批次 %s","resumo":"订单摘要",
        "col_prod":"产品","col_cod":"内部代码","col_qtd":"数量","total":"合计",
        "interno":"内部代码（A1-批次-产品）标明所购内容，但不泄露兑换码。每个代码在网站任一产品上仅可使用一次。",
        "aviso":"<b>请务必用大写记录代码。</b>代码只使用大写字母、数字和符号。请在清单或台账中一律用大写书写——这种格式在纸上和电话中都不会产生疑问。网站也接受小写，但您的清单必须可靠。",
        "simbolos":"符号（! @ $ % * + - _ = : ; . , ~）是代码的一部分，必须随码转交：正是它们防止被复制。",
        "grupo":"%s — %d 个代码"},
 "ru": {"titulo":"A1ELOS — Бонусные коды","lista":"%d кодов — распечатайте, разрежьте и выдайте по одному каждому.",
        "lista2":"Всегда записывайте ЗАГЛАВНЫМИ буквами. Символы — часть кода.",
        "pedido":"Заказ %s · Партия %s","resumo":"Сводка заказа",
        "col_prod":"Продукт","col_cod":"Внутренний код","col_qtd":"Количество","total":"ИТОГО",
        "interno":"Внутренний код (A1-ПАРТИЯ-ПРОДУКТ) показывает, что куплено, не раскрывая код активации. Каждый код действует один раз на любом продукте сайта.",
        "aviso":"<b>ЗАПИСЫВАЙТЕ КОД ЗАГЛАВНЫМИ БУКВАМИ.</b> Код состоит только из заглавных букв, цифр и символов. Всегда пишите ЗАГЛАВНЫМИ в своём списке или реестре — это формат, который не вызывает сомнений на бумаге и по телефону. Сайт принимает и строчные, но ваш список должен быть надёжным.",
        "simbolos":"Символы (! @ $ % * + - _ = : ; . , ~) входят в код и должны передаваться: именно они защищают от копирования.",
        "grupo":"%s — %d код(ов)"},
 "he": {"titulo":"A1ELOS — קודי בונוס","lista":"%d קודים — הדפיסו, גזרו ותנו אחד לכל אדם.",
        "lista2":"תמיד לתעד באותיות גדולות. הסימנים הם חלק מהקוד.",
        "pedido":"הזמנה %s · אצווה %s","resumo":"סיכום ההזמנה",
        "col_prod":"מוצר","col_cod":"קוד פנימי","col_qtd":"כמות","total":"סה\"כ",
        "interno":"הקוד הפנימי (A1-אצווה-מוצר) מזהה את מה שנרכש בלי לחשוף את קוד המימוש. כל קוד תקף פעם אחת, בכל מוצר באתר.",
        "aviso":"<b>תעדו את הקוד באותיות גדולות.</b> הקוד משתמש רק באותיות גדולות, בספרות ובסימנים. כתבו תמיד באותיות גדולות ברשימה או במרשם — זה הפורמט שאינו מעורר ספק על הנייר ובטלפון. האתר מקבל גם אותיות קטנות, אך הרשימה שלכם חייבת להיות מהימנה.",
        "simbolos":"הסימנים (! @ $ % * + - _ = : ; . , ~) הם חלק מהקוד ויש להעביר אותם: הם שמונעים העתקה.",
        "grupo":"%s — %d קודים"},
 "ar": {"titulo":"A1ELOS — رموز المكافأة","lista":"%d رمزًا — اطبع واقطع وأعطِ رمزًا لكل شخص.",
        "lista2":"سجّل دائمًا بحروف كبيرة. الرموز جزء من الرمز.",
        "pedido":"الطلب %s · الدفعة %s","resumo":"ملخص الطلب",
        "col_prod":"المنتج","col_cod":"الرمز الداخلي","col_qtd":"الكمية","total":"الإجمالي",
        "interno":"الرمز الداخلي (A1-الدفعة-المنتج) يحدد ما تم شراؤه دون كشف رمز الاسترداد. كل رمز صالح مرة واحدة، على أي منتج في الموقع.",
        "aviso":"<b>سجّل الرمز بحروف كبيرة.</b> يستخدم الرمز حروفًا كبيرة وأرقامًا ورموزًا فقط. اكتب دائمًا بحروف كبيرة في قائمتك أو سجلك — فهذا هو التنسيق الذي لا يثير شكًا على الورق أو عبر الهاتف. الموقع يقبل الحروف الصغيرة أيضًا، لكن قائمتك يجب أن تكون موثوقة.",
        "simbolos":"الرموز (! @ $ % * + - _ = : ; . , ~) جزء من الرمز ويجب تمريرها: فهي التي تمنع النسخ.",
        "grupo":"%s — %d رمز"},
 "id": {"titulo":"A1ELOS — Kode Bonus","lista":"%d kode — cetak, potong dan berikan satu kepada setiap orang.",
        "lista2":"Selalu catat dalam HURUF BESAR. Simbol adalah bagian dari kode.",
        "pedido":"Pesanan %s · Batch %s","resumo":"Ringkasan pesanan",
        "col_prod":"Produk","col_cod":"Kode internal","col_qtd":"Jumlah","total":"TOTAL",
        "interno":"Kode internal (A1-BATCH-PRODUK) menunjukkan apa yang dibeli tanpa membocorkan kode penukaran. Setiap kode berlaku satu kali, pada produk mana pun di situs.",
        "aviso":"<b>CATAT KODE DALAM HURUF BESAR.</b> Kode hanya memakai huruf besar, angka dan simbol. Selalu tulis dalam HURUF BESAR di daftar atau register Anda — inilah format yang tidak menimbulkan keraguan di kertas maupun lewat telepon. Situs juga menerima huruf kecil, tetapi daftar Anda harus dapat dipercaya.",
        "simbolos":"Simbol (! @ $ % * + - _ = : ; . , ~) adalah bagian dari kode dan harus diteruskan: itulah yang mencegah penyalinan.",
        "grupo":"%s — %d kode"},
 "tr": {"titulo":"A1ELOS — Bonus Kodları","lista":"%d kod — yazdırın, kesin ve her kişiye bir tane verin.",
        "lista2":"Her zaman BÜYÜK HARFLE kaydedin. Semboller kodun parçasıdır.",
        "pedido":"Sipariş %s · Parti %s","resumo":"Sipariş özeti",
        "col_prod":"Ürün","col_cod":"İç kod","col_qtd":"Adet","total":"TOPLAM",
        "interno":"İç kod (A1-PARTİ-ÜRÜN) ne satın alındığını, kullanım kodunu açıklamadan gösterir. Her kod sitedeki herhangi bir üründe bir kez geçerlidir.",
        "aviso":"<b>KODU BÜYÜK HARFLE KAYDEDİN.</b> Kod yalnızca büyük harf, rakam ve sembol kullanır. Listenizde veya kaydınızda her zaman BÜYÜK HARF yazın — kağıtta ve telefonda şüphe bırakmayan biçim budur. Site küçük harfi de kabul eder, ancak listeniz güvenilir olmalıdır.",
        "simbolos":"Semboller (! @ $ % * + - _ = : ; . , ~) kodun parçasıdır ve aktarılmalıdır: kopyalamayı engelleyen onlardır.",
        "grupo":"%s — %d kod"},
 "vi": {"titulo":"A1ELOS — Mã Quà Tặng","lista":"%d mã — in ra, cắt và trao một mã cho mỗi người.",
        "lista2":"Luôn ghi bằng CHỮ HOA. Các ký hiệu là một phần của mã.",
        "pedido":"Đơn hàng %s · Lô %s","resumo":"Tóm tắt đơn hàng",
        "col_prod":"Sản phẩm","col_cod":"Mã nội bộ","col_qtd":"Số lượng","total":"TỔNG",
        "interno":"Mã nội bộ (A1-LÔ-SẢN PHẨM) cho biết đã mua gì mà không tiết lộ mã đổi. Mỗi mã có giá trị một lần, trên bất kỳ sản phẩm nào của trang.",
        "aviso":"<b>GHI MÃ BẰNG CHỮ HOA.</b> Mã chỉ dùng chữ in hoa, số và ký hiệu. Luôn viết bằng CHỮ HOA trong danh sách hoặc sổ theo dõi — đây là định dạng không gây nhầm lẫn trên giấy và qua điện thoại. Trang cũng chấp nhận chữ thường, nhưng danh sách của bạn phải đáng tin cậy.",
        "simbolos":"Các ký hiệu (! @ $ % * + - _ = : ; . , ~) là một phần của mã và phải được chuyển tiếp: chính chúng ngăn việc sao chép.",
        "grupo":"%s — %d mã"},
}


def _nome_prod(pid, lang):
    """Nome do produto no idioma da compra. Usa dicionarios.PRODUTOS, que
    ja tem os 24 nos 14 idiomas; cai no nome em portugues se faltar."""
    try:
        from dicionarios import PRODUTOS as _P
        _d = _P.get(lang) or _P.get("pt") or {}
        return _d.get(pid) or PRODUTO_NOME_BONUS.get(pid, pid)
    except Exception:
        return PRODUTO_NOME_BONUS.get(pid, pid)


def _code_pdf(codes, pedido="", empresa="", lang="pt"):
    """codes: [{"codigo":..., "produto":...}] — devolve o caminho do PDF.

    O LOTE (identificação interna) é derivado do pedido: e o mesmo em todos
    os códigos daquela compra, entao serve para conferir a entrega sem
    revelar nada a quem receber um codigo solto.
    """
    T = COD_TXT.get(lang, COD_TXT["pt"])
    # FONTE DO IDIOMA (10/12): a DejaVu nao tem glifo japones/chines, e o PDF
    # saia "\x00" (texto traduzido, glifo ausente). Usa o mapa unico do site.
    try:
        from fontes import fonte_para as _fp
        F, FB = _fp(lang)
    except Exception:
        F = _fonte("CodeDejaVu", _CAMINHOS)
        FB = _fonte("CodeDejaVuB", _CAMINHOS_B)

    path = os.path.join("static/relatorios", f"bonus_{uuid.uuid4().hex[:10]}.pdf")
    os.makedirs("static/relatorios", exist_ok=True)

    st_t = ParagraphStyle("t", fontName=FB, fontSize=17, leading=21,
                          textColor=GOLD, alignment=TA_CENTER, spaceAfter=4)
    st_s = ParagraphStyle("s", fontName=F, fontSize=9.5, leading=13,
                          textColor=DARK, alignment=TA_CENTER, spaceAfter=2)
    st_h = ParagraphStyle("h", fontName=FB, fontSize=11, leading=14,
                          textColor=GOLD, alignment=TA_LEFT, spaceAfter=4)
    st_p = ParagraphStyle("p", fontName=F, fontSize=9, leading=12.5,
                          textColor=DARK, alignment=TA_JUSTIFY)
    st_code = ParagraphStyle("c", fontName=F, fontSize=10.5, leading=14,
                             textColor=DARK, alignment=TA_LEFT)
    st_prod = ParagraphStyle("pr", fontName=F, fontSize=7, leading=9,
                             textColor=GRAY, alignment=TA_LEFT)

    # agrupa por produto, na ordem em que apareceram
    ordem, por_prod = [], {}
    for c in codes:
        p = c.get("produto") or "produto"
        if p not in por_prod:
            por_prod[p] = []
            ordem.append(p)
        por_prod[p].append(c["codigo"])

    total = len(codes)
    lote = (pedido or "")[-8:].upper() or "--------"
    um_produto = len(ordem) == 1

    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=15 * mm,
                            rightMargin=15 * mm, topMargin=14 * mm,
                            bottomMargin=14 * mm)
    e = []

    if um_produto:
        # LISTA LIMPA: so os codigos, para recortar e distribuir.
        e.append(Paragraph("A1ELOS", st_t))
        e.append(Paragraph(T["lista"] % total, st_s))
        e.append(Paragraph(T["lista2"], st_s))
        e.append(Spacer(1, 6))
        _grade(e, por_prod[ordem[0]], st_code, 3, F)
    else:
        e.append(Paragraph(T["titulo"], st_t))
        e.append(Paragraph(
            T["pedido"] % (pedido or "-", lote), st_s))
        if empresa:
            e.append(Paragraph(empresa, st_s))
        e.append(Spacer(1, 10))

        e.append(Paragraph(T["resumo"], st_h))
        linhas = [[T["col_prod"], T["col_cod"], T["col_qtd"]]]
        for p in ordem:
            linhas.append([_nome_prod(p, lang),
                           "A1-%s-%s" % (lote, p.upper()[:6]),
                           str(len(por_prod[p]))])
        linhas.append([T["total"], "", str(total)])
        tb = Table(linhas, colWidths=[95 * mm, 50 * mm, 30 * mm])
        tb.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), GOLD),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, -1), F),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.4, GRAY),
            ("BACKGROUND", (0, 1), (-1, -2), LGRAY),
            ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#EDE7D3")),
            ("FONTNAME", (0, -1), (-1, -1), FB),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]))
        e.append(tb)
        e.append(Spacer(1, 5))
        e.append(Paragraph(T["interno"], st_p))
        e.append(Spacer(1, 6))
        e.append(Paragraph(T["aviso"], st_p))
        e.append(Spacer(1, 4))
        e.append(Paragraph(T["simbolos"], st_p))
        e.append(PageBreak())

        for p in ordem:
            e.append(Paragraph(
                T["grupo"] % (_nome_prod(p, lang), len(por_prod[p])), st_h))
            _grade(e, por_prod[p], st_code, 2, F)
            e.append(PageBreak())

    # DUNS no rodape dos codigos (Antonio, 10/12): e o numero reconhecido
    # internacionalmente; o CNPJ nao diz nada a um parceiro estrangeiro.
    _rodape = "A1ELOS Assessoria e Consultoria · DUNS 942242668"

    def _pe(canvas, doc_):
        canvas.saveState()
        canvas.setFont(F, 7)
        canvas.setFillColor(GRAY)
        canvas.drawCentredString(A4[0] / 2.0, 10 * mm, _rodape)
        canvas.drawRightString(A4[0] - 15 * mm, 10 * mm, str(doc_.page))
        canvas.restoreState()

    doc.build(e, onFirstPage=_pe, onLaterPages=_pe)
    return path


def _grade(e, codigos, st_code, por_linha, fonte="CodeDejaVu"):
    """Coloca os códigos em colunas, cada um com um traço para recortar."""
    dados, linha = [], []
    for i, cod in enumerate(codigos, 1):
        linha.append(Paragraph("%d. %s" % (i, cod.replace("&", "&amp;")
                                           .replace("<", "&lt;")), st_code))
        if len(linha) == por_linha:
            dados.append(linha)
            linha = []
    if linha:
        linha += [""] * (por_linha - len(linha))
        dados.append(linha)
    if not dados:
        return
    largura = (A4[0] - 30 * mm) / por_linha
    tb = Table(dados, colWidths=[largura] * por_linha)
    tb.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, -1), fonte),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#E0DCCF")),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))
    e.append(tb)
