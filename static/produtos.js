// ===== A1ELOS GLOBAL NUMEROLOGY - PRODUTOS.JS (VERSÃO BLINDADA v3) =====
// REGRA DE OURO: NENHUMA declaração var/let/const em nível de topo.
// Todos os dados globais usam window.NOME — IMPOSSÍVEL dar
// "Identifier has already been declared", mesmo se colado 2x.

/* ===== PREÇOS GLOBAIS ===== */
/* Preço, exibição, faixa, casas e símbolo vêm de /api/precos.
   Fonte única: referencia/precos.py. Aqui fica apenas o mapa de símbolos
   como reserva, para o caso de a API não responder. */
window.SIMB = window.SIMB || {pt:'R$',en:'US$',es:'€',it:'€',fr:'€',de:'€',ja:'¥',zh:'¥',ru:'₽',id:'Rp',tr:'₺',vi:'₫',he:'₪',ar:'﷼'};
window.BC_QUANTIDADES = window.BC_QUANTIDADES || {};

/* ===== CONF_COLETA ===== */
window.CONF_COLETA = window.CONF_COLETA || {
  nome_canal:   { labelTipo:"f_tipo_canal",   tipos:["youtube","podcast","tiktok","twitch"],        temArea:true,  areas:["esporte","noticias","politica","beleza"], temDetalhe:false },
  nickname:     { labelTipo:"f_tipo_nickname", tipos:["gamer","profissional","criador","artista"],  temArea:false, areas:[], temDetalhe:false },
  nome_evento:  { labelTipo:"f_tipo_evento",   tipos:["show","congresso","festa","curso","palestra"],temArea:true,  areas:["musica","esporte","cultura","politica","beleza"], temDetalhe:false },
  nome_projeto: { labelTipo:"f_tipo_projeto",  tipos:["pessoal","social","empresarial","cultural"], temArea:false, areas:[], temDetalhe:false },
  nome_equipe:  { labelTipo:"f_tipo_equipe",   tipos:["empresarial","projeto","esportiva","banda"], temArea:false, areas:[], temDetalhe:false },
  nome_dominio: { labelTipo:"f_tipo_site",     tipos:["loja","empresa","blog","portfolio"],         temArea:true,  areas:["comercio","industria","servicos","pessoal"], temDetalhe:false },
  nome_pet:     { labelTipo:"f_tipo_pet",      tipos:["cao","gato","passaro","reptil"],             temArea:false, areas:[], temDetalhe:true }
};

/* ===== PESQUISAR (scroll/abertura por produto — 8 novos produtos) ===== */
function pesquisar(produto) {
  if (produto === "express" || produto === "completo" || produto === "vida") {
    var sec = document.getElementById("calculadora") || document.getElementById("calcSection");
    if (sec) sec.scrollIntoView({ behavior: "smooth", block: "center" });
    return;
  }
  if (CONF_COLETA && CONF_COLETA[produto]) {
    if (typeof comprar === "function") { comprar(produto); return; }
    return;
  }
  var alvo = document.getElementById("form-" + produto);
  if (alvo) {
    if (typeof toggleForm === "function" && alvo.style.display === "none") toggleForm(produto);
    alvo.scrollIntoView({ behavior: "smooth", block: "center" });
    alvo.style.transition = "box-shadow .5s";
    alvo.style.boxShadow = "0 0 0 3px var(--gold)";
    setTimeout(function(){ alvo.style.boxShadow = ""; }, 2000);
    return;
  }
  var calc = document.getElementById("calculadora") || document.getElementById("calcSection");
  if (calc) calc.scrollIntoView({ behavior: "smooth" });
}

function precoUnitarioBC(id) {
  var lang = (typeof getLang === 'function') ? getLang() : 'pt';
  if (typeof PRODUTO_FAIXA === 'undefined' || PRODUTO_FAIXA[id] === undefined) return 0;
  var faixa = PRODUTO_FAIXA[id];
  var base = (typeof PRECO_VALORES !== 'undefined' && PRECO_VALORES[lang]) ? PRECO_VALORES[lang] : null;
  if (!base) return 0;
  // app.js já converte respeitando as casas da moeda. Usar a dele quando existir.
  if (typeof valorMaior === 'function') return valorMaior(lang, base[faixa]);
  var casas = (typeof casasMoeda === 'function') ? casasMoeda(lang)
            : ((window.PRECO_CASAS && typeof window.PRECO_CASAS[lang] === 'number') ? window.PRECO_CASAS[lang] : 2);
  var n = parseInt(base[faixa], 10) || 0;
  return casas === 0 ? n : Math.round(n / Math.pow(10, casas));
}

function atualizarResumoBC() {
  var lang = (typeof getLang === 'function') ? getLang() : 'pt';
  var simbolo = (typeof SIMBOLO !== 'undefined' && SIMBOLO[lang]) ? SIMBOLO[lang]
              : ((typeof SIMB !== 'undefined' && SIMB[lang]) ? SIMB[lang]
              : ((typeof MOEDAS !== 'undefined' && MOEDAS[lang]) ? MOEDAS[lang] : 'R$'));
  var servidor = (typeof PRECO_VALORES !== 'undefined' && PRECO_VALORES[lang]);
  var base = servidor ? PRECO_VALORES[lang]
           : (typeof PRECO_BASE !== 'undefined' ? (PRECO_BASE[lang] || PRECO_BASE.pt) : null);
  if (!base) return;
  ordenarTabelaBC();
  var qtdTotal = 0, total = 0;
  var inps = document.querySelectorAll('#bcTabelaCorpo input[data-prod]');
  for (var i = 0; i < inps.length; i++) {
    var q = parseInt(inps[i].value, 10) || 0;
    if (q <= 0) continue;
    var prod = inps[i].getAttribute('data-prod');
    var unit = precoUnitarioBC(prod);
    if (!unit) continue;
    total += unit * q;
    qtdTotal += q;
  }
  if (typeof aplicarEstadoBC === 'function') aplicarEstadoBC(qtdTotal);
  var descPct = (typeof descontoBC === 'function') ? descontoBC(qtdTotal) : 0;
  var desc = Math.round(total * descPct / 100);
  var final = total - desc;
  var fmt = function(v){ return String(v).replace(/\B(?=(\d{3})+(?!\d))/g, '.'); };
  var elB = document.getElementById('bcTotalBruto'); if (elB) elB.textContent = simbolo + ' ' + fmt(total);
  var elD = document.getElementById('bcDesconto');  if (elD) elD.textContent = simbolo + ' ' + fmt(desc);
  var elF = document.getElementById('bcTotalFinal'); if (elF) elF.textContent = simbolo + ' ' + fmt(final);
  var elI = document.getElementById('bcFaixaInfo');
  if (elI) {
    var rotulo = (MONTAR_TRAD && MONTAR_TRAD[lang] && MONTAR_TRAD[lang].desconto)
               ? MONTAR_TRAD[lang].desconto : 'Desconto';
    elI.textContent = rotulo + ': ' + descPct + '%';
  }
}

/* ===== PRODUTOS_TRAD (24 produtos, 14 idiomas) ===== */
window.PRODUTOS_TRAD = window.PRODUTOS_TRAD || {
 pt:{express:"Mapa Express",vida:"Qual Vida/Ano",completo:"Mapa Completo",ia:"Pesquisa IA de Nomes",urna:"Validação Nome de Urna",eleitoral:"Número Eleitoral",imovel:"Número do Imóvel",calendario:"Calendário Mensal Energético",artistico:"Validação Nome Artístico",bebe:"Planejamento Nome de Bebê",assinatura:"Validação de Assinaturas",negocio:"Nome para Negócio/Produto",casal:"Mapa do Casal",familia:"Mapa Família Premium",coletivo:"Bônus Coletivo/Empresarial", nome_pet:"Nome do Pet",nickname:"Nickname Digital",nome_dominio:"Nome do Domínio",nome_canal:"Nome do Canal",nome_equipe:"Nome da Equipe",nome_ong:"Nome de ONG, Associação, Instituto ou Fundação",nome_projeto:"Nome do Projeto",nome_evento:"Nome do Evento", compatibilidade_equipes: "Compatibilidade de Equipes"},
 en:{express:"Express Map",vida:"Life Phase & Year",completo:"Complete Map",ia:"AI Name Search",urna:"Ballot Name Validation",eleitoral:"Electoral Number",imovel:"Property Number",calendario:"Monthly Energy Calendar",artistico:"Artistic Name Validation",bebe:"Baby Name Planning",assinatura:"Signature Validation",negocio:"Business & Product Name",casal:"Couple Map",familia:"Premium Family Map",coletivo:"Corporate Bonus",nome_pet:"Pet Name",nickname:"Digital Nickname",nome_dominio:"Domain Name",nome_canal:"Channel Name",nome_equipe:"Team Name",nome_ong:"NGO, Association, Institute or Foundation Name",nome_projeto:"Project Name",nome_evento:"Event Name", compatibilidade_equipes: "Team Compatibility"},
 es:{express:"Mapa Exprés",vida:"Ciclo de Vida y Año",completo:"Mapa Completo",ia:"Búsqueda IA de Nombres",urna:"Validación Nombre de Urna",eleitoral:"Número Electoral",imovel:"Número de la Propiedad",calendario:"Calendario Mensual Energético",artistico:"Validación Nombre Artístico",bebe:"Planificación Nombre de Bebé",assinatura:"Validación de Firmas",negocio:"Nombre para Negocio/Producto",casal:"Mapa de Pareja",familia:"Mapa Familiar Premium",coletivo:"Bono Corporativo",nome_pet:"Nombre de la Mascota",nickname:"Apodo Digital",nome_dominio:"Nombre de Dominio",nome_canal:"Nombre del Canal",nome_equipe:"Nombre del Equipo",nome_ong:"Nombre de ONG, Asociacion, Instituto o Fundacion",nome_projeto:"Nombre del Proyecto",nome_evento:"Nombre del Evento", compatibilidade_equipes: "Compatibilidad de Equipos"},
 it:{express:"Mappa Espressa",vida:"Fase di Vita e Anno",completo:"Mappa Completa",ia:"Ricerca IA Nomi",urna:"Validazione Nome della Scheda",eleitoral:"Numero Elettorale",imovel:"Numero dell'Immobile",calendario:"Calendario Mensile Energetico",artistico:"Validazione Nome d'Arte",bebe:"Pianificazione Nome del Bambino",assinatura:"Validazione delle Firme",negocio:"Nome per Business/Prodotto",casal:"Mappa di Coppia",familia:"Mappa Famiglia Premium",coletivo:"Bonus Aziendale",nome_pet:"Nome dell'Animale",nickname:"Nickname Digitale",nome_dominio:"Nome del Dominio",nome_canal:"Nome del Canale",nome_equipe:"Nome del Team",nome_ong:"Nome di ONG, Associazione, Istituto o Fondazione",nome_projeto:"Nome del Progetto",nome_evento:"Nome dell'Evento", compatibilidade_equipes: "Compatibilità di Squadra"},
 fr:{express:"Carte Express",vida:"Phase de Vie et Année",completo:"Carte Complète",ia:"Recherche IA de Noms",urna:"Validation Nom du Bulletin",eleitoral:"Numéro Électoral",imovel:"Numéro du Bien",calendario:"Calendrier Mensuel Énergétique",artistico:"Validation Nom de Scène",bebe:"Planification Prénom de Bébé",assinatura:"Validation des Signatures",negocio:"Nom pour Entreprise/Produit",casal:"Carte du Couple",familia:"Carte Famille Premium",coletivo:"Bonus d'Entreprise",nome_pet:"Nom de l'Animal",nickname:"Pseudo Numerique",nome_dominio:"Nom de Domaine",nome_canal:"Nom de la Chaine",nome_equipe:"Nom de l'Equipe",nome_ong:"Nom d'ONG, Association, Institut ou Fondation",nome_projeto:"Nom du Projet",nome_evento:"Nom de l'Evenement", compatibilidade_equipes: "Compatibilité d'Équipe"},
 de:{express:"Express-Karte",vida:"Lebensphase & Jahr",completo:"Vollständige Karte",ia:"KI-Namenssuche",urna:"Stimmzettelname-Validierung",eleitoral:"Wahlnummer",imovel:"Immobiliennummer",calendario:"Monatlicher Energiekalender",artistico:"Künstlername-Validierung",bebe:"Babynamen-Planung",assinatura:"Unterschrifts-Validierung",negocio:"Name für Unternehmen/Produkt",casal:"Paar-Karte",familia:"Premium-Familien-Karte",coletivo:"Unternehmensbonus",nome_pet:"Haustiername",nickname:"Digitaler Spitzname",nome_dominio:"Domainname",nome_canal:"Kanalname",nome_equipe:"Teamname",nome_ong:"Name von NGO, Verein, Institut oder Stiftung",nome_projeto:"Projektname",nome_evento:"Veranstaltungsname", compatibilidade_equipes: "Team-Kompatibilität"},
 ja:{express:"エクスプレスマップ",vida:"ライフステージと年",completo:"完全マップ",ia:"AI名前検索",urna:"投票用紙名の検証",eleitoral:"選挙番号",imovel:"不動産番号",calendario:"月間エネルギーカレンダー",artistico:"芸名の検証",bebe:"赤ちゃんの名前計画",assinatura:"署名の検証",negocio:"ビジネス・商品名",casal:"カップルマップ",familia:"プレミアム家族マップ",coletivo:"法人ボーナス",nome_pet:"ペットの名前",nickname:"デジタルニックネーム",nome_dominio:"ドメイン名",nome_canal:"チャンネル名",nome_equipe:"チーム名",nome_ong:"NGO・協会・研究所・財団の名前",nome_projeto:"プロジェクト名",nome_evento:"イベント名", compatibilidade_equipes: "チーム相性診断"},
 zh:{express:"快速地图",vida:"生命阶段与年份",completo:"完整地图",ia:"AI名字搜索",urna:"选票名称验证",eleitoral:"选举号码",imovel:"房产号码",calendario:"每月能量日历",artistico:"艺名验证",bebe:"宝宝取名规划",assinatura:"签名验证",negocio:"企业/产品名称",casal:"情侣地图",familia:"高级家庭地图",coletivo:"企业奖励",nome_pet:"宠物名字",nickname:"数字昵称",nome_dominio:"域名",nome_canal:"频道名称",nome_equipe:"团队名称",nome_ong:"非政府组织、协会、研究所或基金会名称",nome_projeto:"项目名称",nome_evento:"活动名称", compatibilidade_equipes: "团队兼容性"},
 ru:{express:"Экспресс-карта",vida:"Жизненный этап и год",completo:"Полная карта",ia:"ИИ-поиск имён",urna:"Проверка названия бюллетеня",eleitoral:"Избирательный номер",imovel:"Номер недвижимости",calendario:"Ежемесячный энергетический календарь",artistico:"Проверка сценического имени",bebe:"Планирование имени ребёнка",assinatura:"Проверка подписей",negocio:"Название для бизнеса/продукта",casal:"Карта пары",familia:"Премиальная семейная карта",coletivo:"Корпоративный бонус",nome_pet:"Имя питомца",nickname:"Цифровой никнейм",nome_dominio:"Имя домена",nome_canal:"Название канала",nome_equipe:"Название команды",nome_ong:"Название НКО, ассоциации, института или фонда",nome_projeto:"Название проекта",nome_evento:"Название события", compatibilidade_equipes: "Совместимость команды" },
 id:{express:"Peta Ekspres",vida:"Fase Kehidupan & Tahun",completo:"Peta Lengkap",ia:"Pencarian Nama AI",urna:"Validasi Nama Surat Suara",eleitoral:"Nomor Elektoral",imovel:"Nomor Properti",calendario:"Kalender Energi Bulanan",artistico:"Validasi Nama Artistik",bebe:"Perencanaan Nama Bayi",assinatura:"Validasi Tanda Tangan",negocio:"Nama untuk Bisnis/Produk",casal:"Peta Pasangan",familia:"Peta Keluarga Premium",coletivo:"Bonus Kolektif/Perusahaan",nome_pet:"Nama Hewan Peliharaan",nickname:"Nama Panggilan Digital",nome_dominio:"Nama Domain",nome_canal:"Nama Kanal",nome_equipe:"Nama Tim",nome_ong:"Nama LSM, Asosiasi, Lembaga atau Yayasan",nome_projeto:"Nama Proyek",nome_evento:"Nama Acara", compatibilidade_equipes: "Kompatibilitas Tim"},
 tr:{express:"Ekspres Harita",vida:"Yaşam Evresi ve Yıl",completo:"Tam Harita",ia:"AI İsim Arama",urna:"Oy Pusulası İsim Doğrulama",eleitoral:"Seçim Numarası",imovel:"Mülk Numarası",calendario:"Aylık Enerji Takvimi",artistico:"Sahne Adı Doğrulama",bebe:"Bebek İsmi Planlama",assinatura:"İmza Doğrulama",negocio:"İşletme/Ürün Adı",casal:"Çift Haritası",familia:"Premium Aile Haritası",coletivo:"Kurumsal Bonus",nome_pet:"Evcil Hayvan Adı",nickname:"Dijital Takma Ad",nome_dominio:"Alan Adı",nome_canal:"Kanal Adı",nome_equipe:"Ekip Adı",nome_ong:"STK, Dernek, Enstitü veya Vakıf Adı",nome_projeto:"Proje Adı",nome_evento:"Etkinlik Adı", compatibilidade_equipes: "Ekip Uyumu"},
 vi:{express:"Bản Đồ Nhanh",vida:"Giai Đoạn Cuộc Đời & Năm",completo:"Bản Đồ Đầy Đủ",ia:"Tìm Kiếm Tên AI",urna:"Xác Minh Tên Phiếu Bầu",eleitoral:"Số Bầu Cử",imovel:"Số Bất Động Sản",calendario:"Lịch Năng Lượng Hàng Tháng",artistico:"Xác Minh Nghệ Danh",bebe:"Lên Kế Hoạch Tên Cho Bé",assinatura:"Xác Minh Chữ Ký",negocio:"Tên Cho Doanh Nghiệp/Sản Phẩm",casal:"Bản Đồ Cặp Đôi",familia:"Bản Đồ Gia Đình Cao Cấp",coletivo:"Thưởng Tập Thể/Doanh Nghiệp",nome_pet:"Tên Thú Cưng",nickname:"Biệt Danh Kỹ Thuật Số",nome_dominio:"Tên Miền",nome_canal:"Tên Kênh",nome_equipe:"Tên Đội Nhóm",nome_ong:"Tên Tổ Chức, Hiệp Hội, Viện hoặc Quỹ",nome_projeto:"Tên Dự Án",nome_evento:"Tên Sự Kiện", compatibilidade_equipes: "Khả năng Tương thích Đội nhóm"},
 he:{express:"מפה מהירה",vida:"שלב חיים ושנה",completo:"מפה מלאה",ia:"חיפוש שמות AI",urna:"אימות שם פתק",eleitoral:"מספר בחירות",imovel:"מספר נכס",calendario:"לוח אנרגיה חודשי",artistico:"אימות שם במה",bebe:"תכנון שם לתינוק",assinatura:"אימות חתימות",negocio:"שם לעסק/מוצר",casal:"מפת זוג",familia:"מפת משפחה פרימיום",coletivo:"בונוס ארגוני",nome_pet:"שם חיית המחמד",nickname:"כינוי דיגיטלי",nome_dominio:"שם דומיין",nome_canal:"שם הערוץ",nome_equipe:"שם הצוות",nome_ong:"שם עמותה, ארגון, מכון או קרן",nome_projeto:"שם הפרויקט",nome_evento:"שם האירוע", compatibilidade_equipes: "תאימות צוות"},
 ar:{express:"خريطة سريعة",vida:"مرحلة الحياة والسنة",completo:"خريطة كاملة",ia:"بحث الأسماء بالذكاء الاصطناعي",urna:"التحقق من اسم الاقتراع",eleitoral:"الرقم الانتخابي",imovel:"رقم العقار",calendario:"التقويم الشهري للطاقة",artistico:"التحقق من الاسم الفني",bebe:"تخطيط اسم الطفل",assinatura:"التحقق من التوقيعات",negocio:"اسم للأعمال/المنتج",casal:"خريطة الزوجين",familia:"خريطة العائلة المميزة",coletivo:"مكافأة الشركات",nome_pet:"اسم الحيوان الأليف",nickname:"اللقب الرقمي",nome_dominio:"اسم النطاق",nome_canal:"اسم القناة",nome_equipe:"اسم الفريق",nome_ong:"اسم منظمة أو جمعية أو معهد أو مؤسسة",nome_projeto:"اسم المشروع",nome_evento:"اسم الفعالية", compatibilidade_equipes: "توافق الفريق"}
};

/* ===== PRODUTO_FAIXA (24 produtos — sincronizado com referencia/precos.py) ===== */
window.PRODUTO_FAIXA = window.PRODUTO_FAIXA || {
  express: 0, vida: 0, completo: 1, ia: 0,
  urna: 2, eleitoral: 2, imovel: 2, calendario: 2,
  artistico: 3, bebe: 3, assinatura: 3, nome_ong: 3,
  negocio: 4, casal: 4,
  familia: 5, coletivo: 5, compatibilidade_equipes: 5,
  nome_pet: 0, nickname: 0, nome_dominio: 0, nome_canal: 0,
  nome_equipe: 0, nome_projeto: 0, nome_evento: 0
};

/* ===== FEAT_TRAD v1 — FEATURES DOS 24 CARDS EM 14 IDIOMAS ===== */
window.FEAT_TRAD = window.FEAT_TRAD || {};
if (!window.FEAT_TRAD.pt) {
  (function () {
    var F = {
      pt: {
        cam_vida:"✅ Caminho da Vida", expr_alma_pers:"✅ Expressão, Alma, Personalidade", destino:"✅ Destino",
        fase_atual:"✅ Fase de Vida atual", ano_pessoal:"✅ Ano Pessoal", tendencias:"✅ Tendências do ciclo",
        n5_detalhados:"✅ 5 números detalhados", ciclos3:"✅ 3 Ciclos de Vida", desafios_real:"✅ Desafios e Realizações",
        grade_inclusao:"✅ Grade de Inclusão", sug_ia:"✅ Sugestões com IA", analise_energ_nomes:"✅ Análise energética de nomes",
        comparativo:"✅ Comparativo de opções", n5_nomes_test:"✅ 3 nomes testados", sug_energia8:"✅ Sugestões com energia 8",
        calc_letra:"✅ Cálculo letra a letra", n5_sugeridos:"✅ 5 números sugeridos", prior_energia8:"✅ Prioridade energia 8 (Poder)",
        calc_completo:"✅ Cálculo completo", imovel_anal:"✅ Número do imóvel analisado", energia_ambiente:"✅ Energia do ambiente",
        sug_harmon:"✅ Sugestões de harmonização", vibracao_diaria:"✅ Vibração diária", dias_favoraveis:"✅ Dias favoráveis",
        orient_mensal:"✅ Orientação mensal", nomes_testados:"✅ Nomes testados", sug_palco:"✅ Sugestões de palco",
        energia_nome:"✅ Energia do nome", sug_nomes:"✅ Sugestões de nomes", analise_energ:"✅ Análise energética",
        comp_sobrenome:"✅ Compatibilidade com sobrenome", assin_atual:"✅ Assinatura atual analisada", variacoes:"✅ Variações sugeridas",
        energia_assin:"✅ Energia da assinatura", sug_empresariais:"✅ Sugestões empresariais", compatibilidade:"✅ Compatibilidade",
        pontos_fortes:"✅ Pontos fortes do casal", desafios_relacao:"✅ Desafios da relação", todos_membros:"✅ Todos os membros",
        sinergia:"✅ Sinergia familiar", orient_membro:"✅ Orientação por membro", planos_prontos:"✅ Planos prontos",
        sob_medida:"✅ Sob medida", descontos_prog:"✅ Descontos progressivos", codigos_presente:"✅ Códigos de presente",
        pet_anal:"✅ Nome do pet analisado", sintonia_familia:"✅ Sintonia com a família", nick_anal:"✅ Nickname analisado",
        imagem_online:"✅ Imagem no mundo online", dominio_anal:"✅ Domínio analisado", forca_marca:"✅ Força para a marca",
        canal_anal:"✅ Canal analisado", conexao_audiencia:"✅ Conexão com a audiência", equipe_anal:"✅ Equipe analisada",
        uniao_membros:"✅ União entre os membros", ong_anal:"✅ ONG analisada", causa_potencial:"✅ Causa potencializada",
        projeto_anal:"✅ Projeto analisado", impulso_sucesso:"✅ Impulso para o sucesso", evento_anal:"✅ Evento analisado",
        atmosfera:"✅ Atmosfera para os participantes", 
        chefe_membros:"✅ Chefe × membros", membros_membros:"✅ Membros × membros", compat_cissay:"✅ Compatibilidade de pares", pdf:"📲 PDF + QRCode",
      },
      en: {
        cam_vida:"✅ Life Path", expr_alma_pers:"✅ Expression, Soul, Personality", destino:"✅ Destiny",
        fase_atual:"✅ Current Life Phase", ano_pessoal:"✅ Personal Year", tendencias:"✅ Cycle Trends",
        n5_detalhados:"✅ 5 detailed numbers", ciclos3:"✅ 3 Life Cycles", desafios_real:"✅ Challenges and Achievements",
        grade_inclusao:"✅ Inclusion Grid", sug_ia:"✅ AI Suggestions", analise_energ_nomes:"✅ Energy analysis of names",
        comparativo:"✅ Options comparison", n5_nomes_test:"✅ 3 names tested", sug_energia8:"✅ Suggestions with energy 8",
        calc_letra:"✅ Letter-by-letter calculation", n5_sugeridos:"✅ 5 suggested numbers", prior_energia8:"✅ Energy 8 priority (Power)",
        calc_completo:"✅ Complete calculation", imovel_anal:"✅ Property number analyzed", energia_ambiente:"✅ Environment energy",
        sug_harmon:"✅ Harmonization suggestions", vibracao_diaria:"✅ Daily vibration", dias_favoraveis:"✅ Favorable days",
        orient_mensal:"✅ Monthly guidance", nomes_testados:"✅ Names tested", sug_palco:"✅ Stage suggestions",
        energia_nome:"✅ Name energy", sug_nomes:"✅ Name suggestions", analise_energ:"✅ Energy analysis",
        comp_sobrenome:"✅ Last name compatibility", assin_atual:"✅ Current signature analyzed", variacoes:"✅ Suggested variations",
        energia_assin:"✅ Signature energy", sug_empresariais:"✅ Business suggestions", compatibilidade:"✅ Compatibility",
        pontos_fortes:"✅ Couple's strengths", desafios_relacao:"✅ Relationship challenges", todos_membros:"✅ All members",
        sinergia:"✅ Family synergy", orient_membro:"✅ Per-member guidance", planos_prontos:"✅ Ready-made plans",
        sob_medida:"✅ Custom-made", descontos_prog:"✅ Progressive discounts", codigos_presente:"✅ Gift codes",
        pet_anal:"✅ Pet name analyzed", sintonia_familia:"✅ Family connection", nick_anal:"✅ Nickname analyzed",
        imagem_online:"✅ Online image", dominio_anal:"✅ Domain analyzed", forca_marca:"✅ Brand strength",
        canal_anal:"✅ Channel analyzed", conexao_audiencia:"✅ Audience connection", equipe_anal:"✅ Team analyzed",
        uniao_membros:"✅ Unity among members", ong_anal:"✅ NGO analyzed", causa_potencial:"✅ Amplified cause",
        projeto_anal:"✅ Project analyzed", impulso_sucesso:"✅ Success boost", evento_anal:"✅ Event analyzed",
        atmosfera:"✅ Atmosphere for participants", 
        chefe_membros:"✅ Manager × members", membros_membros:"✅ Members × members", compat_cissay:"✅ Pair compatibility", pdf:"📲 PDF + QRCode",
      },
      es: {
        cam_vida:"✅ Camino de Vida", expr_alma_pers:"✅ Expresión, Alma, Personalidad", destino:"✅ Destino",
        fase_atual:"✅ Fase de Vida actual", ano_pessoal:"✅ Año Personal", tendencias:"✅ Tendencias del ciclo",
        n5_detalhados:"✅ 5 números detallados", ciclos3:"✅ 3 Ciclos de Vida", desafios_real:"✅ Desafíos y Realizaciones",
        grade_inclusao:"✅ Cuadrícula de Inclusión", sug_ia:"✅ Sugerencias con IA", analise_energ_nomes:"✅ Análisis energético de nombres",
        comparativo:"✅ Comparativo de opciones", n5_nomes_test:"✅ 3 nombres probados", sug_energia8:"✅ Sugerencias con energía 8",
        calc_letra:"✅ Cálculo letra a letra", n5_sugeridos:"✅ 5 números sugeridos", prior_energia8:"✅ Prioridad energía 8 (Poder)",
        calc_completo:"✅ Cálculo completo", imovel_anal:"✅ Número de la propiedad analizado", energia_ambiente:"✅ Energía del ambiente",
        sug_harmon:"✅ Sugerencias de armonización", vibracao_diaria:"✅ Vibración diaria", dias_favoraveis:"✅ Días favorables",
        orient_mensal:"✅ Orientación mensual", nomes_testados:"✅ Nombres probados", sug_palco:"✅ Sugerencias de escenario",
        energia_nome:"✅ Energía del nombre", sug_nomes:"✅ Sugerencias de nombres", analise_energ:"✅ Análisis energético",
        comp_sobrenome:"✅ Compatibilidad con apellido", assin_atual:"✅ Firma actual analizada", variacoes:"✅ Variaciones sugeridas",
        energia_assin:"✅ Energía de la firma", sug_empresariais:"✅ Sugerencias empresariales", compatibilidade:"✅ Compatibilidad",
        pontos_fortes:"✅ Fortalezas de la pareja", desafios_relacao:"✅ Desafíos de la relación", todos_membros:"✅ Todos los miembros",
        sinergia:"✅ Sinergia familiar", orient_membro:"✅ Orientación por miembro", planos_prontos:"✅ Planos listos",
        sob_medida:"✅ A medida", descontos_prog:"✅ Descuentos progresivos", codigos_presente:"✅ Códigos de regalo",
        pet_anal:"✅ Nombre de la mascota analizado", sintonia_familia:"✅ Conexión con la familia", nick_anal:"✅ Apodo analizado",
        imagem_online:"✅ Imagen en el mundo online", dominio_anal:"✅ Dominio analizado", forca_marca:"✅ Fuerza para la marca",
        canal_anal:"✅ Canal analizado", conexao_audiencia:"✅ Conexión con la audiencia", equipe_anal:"✅ Equipo analizado",
        uniao_membros:"✅ Unión entre los miembros", ong_anal:"✅ ONG analizada", causa_potencial:"✅ Causa potenciada",
        projeto_anal:"✅ Proyecto analizado", impulso_sucesso:"✅ Impulso para el éxito", evento_anal:"✅ Evento analizado",
        atmosfera:"✅ Ambiente para los participantes", 
        chefe_membros:"✅ Jefe × miembros", membros_membros:"✅ Miembros × miembros", compat_cissay:"✅ Compatibilidad de pares", pdf:"📲 PDF + QRCode",
      },
      it: {
        cam_vida:"✅ Percorso di Vita", expr_alma_pers:"✅ Espressione, Anima, Personalità", destino:"✅ Destino",
        fase_atual:"✅ Fase di Vita attuale", ano_pessoal:"✅ Anno Personale", tendencias:"✅ Tendenze del ciclo",
        n5_detalhados:"✅ 5 numeri dettagliati", ciclos3:"✅ 3 Cicli di Vita", desafios_real:"✅ Sfide e Realizzazioni",
        grade_inclusao:"✅ Griglia di Inclusione", sug_ia:"✅ Suggerimenti con IA", analise_energ_nomes:"✅ Analisi energetica dei nomi",
        comparativo:"✅ Confronto di opzioni", n5_nomes_test:"✅ 3 nomi testati", sug_energia8:"✅ Suggerimenti con energia 8",
        calc_letra:"✅ Calcolo lettera per lettera", n5_sugeridos:"✅ 5 numeri suggeriti", prior_energia8:"✅ Priorità energia 8 (Potere)",
        calc_completo:"✅ Calcolo completo", imovel_anal:"✅ Numero dell'immobile analizzato", energia_ambiente:"✅ Energia dell'ambiente",
        sug_harmon:"✅ Suggerimenti di armonizzazione", vibracao_diaria:"✅ Vibrazione giornaliera", dias_favoraveis:"✅ Giorni favorevoli",
        orient_mensal:"✅ Orientamento mensile", nomes_testados:"✅ Nomi testati", sug_palco:"✅ Suggerimenti di palcoscenico",
        energia_nome:"✅ Energia del nome", sug_nomes:"✅ Suggerimenti di nomi", analise_energ:"✅ Analisi energetica",
        comp_sobrenome:"✅ Compatibilità con il cognome", assin_atual:"✅ Firma attuale analizzata", variacoes:"✅ Variazioni suggerite",
        energia_assin:"✅ Energia della firma", sug_empresariais:"✅ Suggerimenti aziendali", compatibilidade:"✅ Compatibilità",
        pontos_fortes:"✅ Punti di forza della coppia", desafios_relacao:"✅ Sfide della relazione", todos_membros:"✅ Tutti i membri",
        sinergia:"✅ Sinergia familiare", orient_membro:"✅ Orientamento per membro", planos_prontos:"✅ Piani pronti",
        sob_medida:"✅ Su misura", descontos_prog:"✅ Sconti progressivi", codigos_presente:"✅ Codici regalo",
        pet_anal:"✅ Nome dell'animale analizzato", sintonia_familia:"✅ Sintonia con la famiglia", nick_anal:"✅ Nickname analizzato",
        imagem_online:"✅ Immagine nel mondo online", dominio_anal:"✅ Dominio analizzato", forca_marca:"✅ Forza per il marchio",
        canal_anal:"✅ Canale analizzato", conexao_audiencia:"✅ Connessione con il pubblico", equipe_anal:"✅ Team analizzato",
        uniao_membros:"✅ Unione tra i membri", ong_anal:"✅ ONG analizzata", causa_potencial:"✅ Causa potenziata",
        projeto_anal:"✅ Progetto analizzato", impulso_sucesso:"✅ Spinta verso il successo", evento_anal:"✅ Evento analizzato",
        atmosfera:"✅ Atmosfera per i partecipanti", 
        chefe_membros:"✅ Responsabile × membri", membros_membros:"✅ Membri × membri", compat_cissay:"✅ Compatibilità di coppie", pdf:"📲 PDF + QRCode",
      },
      fr: {
        cam_vida:"✅ Chemin de Vie", expr_alma_pers:"✅ Expression, Âme, Personnalité", destino:"✅ Destinée",
        fase_atual:"✅ Phase de Vie actuelle", ano_pessoal:"✅ Année Personnelle", tendencias:"✅ Tendances du cycle",
        n5_detalhados:"✅ 5 nombres détaillés", ciclos3:"✅ 3 Cycles de Vie", desafios_real:"✅ Défis et Réalisations",
        grade_inclusao:"✅ Grille d'Inclusion", sug_ia:"✅ Suggestions avec IA", analise_energ_nomes:"✅ Analyse énergétique des noms",
        comparativo:"✅ Comparatif d'options", n5_nomes_test:"✅ 3 noms testés", sug_energia8:"✅ Suggestions avec énergie 8",
        calc_letra:"✅ Calcul lettre par lettre", n5_sugeridos:"✅ 5 nombres suggérés", prior_energia8:"✅ Priorité énergie 8 (Pouvoir)",
        calc_completo:"✅ Calcul complet", imovel_anal:"✅ Numéro du bien analysé", energia_ambiente:"✅ Énergie de l'environnement",
        sug_harmon:"✅ Suggestions d'harmonisation", vibracao_diaria:"✅ Vibration quotidienne", dias_favoraveis:"✅ Jours favorables",
        orient_mensal:"✅ Orientation mensuelle", nomes_testados:"✅ Noms testés", sug_palco:"✅ Suggestions de scène",
        energia_nome:"✅ Énergie du nom", sug_nomes:"✅ Suggestions de noms", analise_energ:"✅ Analyse énergétique",
        comp_sobrenome:"✅ Compatibilité avec le nom de famille", assin_atual:"✅ Signature actuelle analysée", variacoes:"✅ Variations suggérées",
        energia_assin:"✅ Énergie de la signature", sug_empresariais:"✅ Suggestions commerciales", compatibilidade:"✅ Compatibilité",
        pontos_fortes:"✅ Points forts du couple", desafios_relacao:"✅ Défis de la relation", todos_membros:"✅ Tous les membres",
        sinergia:"✅ Synergie familiale", orient_membro:"✅ Orientation par membre", planos_prontos:"✅ Plans prêts",
        sob_medida:"✅ Sur mesure", descontos_prog:"✅ Remises progressives", codigos_presente:"✅ Codes cadeau",
        pet_anal:"✅ Nom de l'animal analysé", sintonia_familia:"✅ Connexion avec la famille", nick_anal:"✅ Pseudo analysé",
        imagem_online:"✅ Image dans le monde en ligne", dominio_anal:"✅ Domaine analysé", forca_marca:"✅ Force pour la marque",
        canal_anal:"✅ Chaîne analysée", conexao_audiencia:"✅ Connexion avec l'audience", equipe_anal:"✅ Équipe analysée",
        uniao_membros:"✅ Union entre les membres", ong_anal:"✅ ONG analysée", causa_potencial:"✅ Cause amplifiée",
        projeto_anal:"✅ Projet analysé", impulso_sucesso:"✅ Élan vers le succès", evento_anal:"✅ Événement analysé",
        atmosfera:"✅ Atmosphère pour les participants",
        chefe_membros:"✅ Chef × membres", membros_membros:"✅ Membres × membres", compat_cissay:"✅ Compatibilité de paires", pdf:"📲 PDF + QRCode",
      },
      de: {
        cam_vida:"✅ Lebensweg", expr_alma_pers:"✅ Ausdruck, Seele, Persönlichkeit", destino:"✅ Schicksal",
        fase_atual:"✅ Aktuelle Lebensphase", ano_pessoal:"✅ Persönliches Jahr", tendencias:"✅ Zyklustrends",
        n5_detalhados:"✅ 5 detaillierte Zahlen", ciclos3:"✅ 3 Lebenszyklen", desafios_real:"✅ Herausforderungen und Errungenschaften",
        grade_inclusao:"✅ Inklusionsraster", sug_ia:"✅ Vorschläge mit KI", analise_energ_nomes:"✅ Energieanalyse von Namen",
        comparativo:"✅ Optionsvergleich", n5_nomes_test:"✅ 3 Namen getestet", sug_energia8:"✅ Vorschläge mit Energie 8",
        calc_letra:"✅ Buchstabe für Buchstabe berechnet", n5_sugeridos:"✅ 5 vorgeschlagene Zahlen", prior_energia8:"✅ Priorität Energie 8 (Macht)",
        calc_completo:"✅ Vollständige Berechnung", imovel_anal:"✅ Immobiliennummer analysiert", energia_ambiente:"✅ Energie der Umgebung",
        sug_harmon:"✅ Harmonisierungshinweise", vibracao_diaria:"✅ Tägliche Schwingung", dias_favoraveis:"✅ Günstige Tage",
        orient_mensal:"✅ Monatliche Orientierung", nomes_testados:"✅ Namen getestet", sug_palco:"✅ Bühnennamen-Vorschläge",
        energia_nome:"✅ Namensenergie", sug_nomes:"✅ Namensvorschläge", analise_energ:"✅ Energieanalyse",
        comp_sobrenome:"✅ Kompatibilität mit Nachnamen", assin_atual:"✅ Aktuelle Unterschrift analysiert", variacoes:"✅ Vorgeschlagene Variationen",
        energia_assin:"✅ Energie der Unterschrift", sug_empresariais:"✅ Geschäftliche Vorschläge", compatibilidade:"✅ Kompatibilität",
        pontos_fortes:"✅ Stärken des Paares", desafios_relacao:"✅ Herausforderungen der Beziehung", todos_membros:"✅ Alle Mitglieder",
        sinergia:"✅ Familiensynergie", orient_membro:"✅ Orientierung pro Mitglied", planos_prontos:"✅ Fertige Pläne",
        sob_medida:"✅ Maßgeschneidert", descontos_prog:"✅ Gestaffelte Rabatte", codigos_presente:"✅ Geschenk-Codes",
        pet_anal:"✅ Haustiername analysiert", sintonia_familia:"✅ Verbindung zur Familie", nick_anal:"✅ Spitzname analysiert",
        imagem_online:"✅ Online-Image", dominio_anal:"✅ Domain analysiert", forca_marca:"✅ Stärke für die Marke",
        canal_anal:"✅ Kanal analysiert", conexao_audiencia:"✅ Verbindung zum Publikum", equipe_anal:"✅ Team analysiert",
        uniao_membros:"✅ Zusammenhalt der Mitglieder", ong_anal:"✅ NGO analysiert", causa_potencial:"✅ Verstärkte Wirkung der Sache",
        projeto_anal:"✅ Projekt analysiert", impulso_sucesso:"✅ Schub für den Erfolg", evento_anal:"✅ Veranstaltung analysiert",
        atmosfera:"✅ Atmosphäre für die Teilnehmer", 
        chefe_membros:"✅ Leitung × Mitglieder", membros_membros:"✅ Mitglieder × Mitglieder", compat_cissay:"✅ Paarkompatibilität", pdf:"📲 PDF + QRCode",
      },
      ru: {
        cam_vida:"✅ Путь Жизни", expr_alma_pers:"✅ Экспрессия, Душа, Личность", destino:"✅ Судьба",
        fase_atual:"✅ Текущий этап жизни", ano_pessoal:"✅ Персональный год", tendencias:"✅ Тенденции цикла",
        n5_detalhados:"✅ 5 подробных чисел", ciclos3:"✅ 3 жизненных цикла", desafios_real:"✅ Вызовы и достижения",
        grade_inclusao:"✅ Сетка включения", sug_ia:"✅ Рекомендации с ИИ", analise_energ_nomes:"✅ Энергетический анализ имён",
        comparativo:"✅ Сравнение вариантов", n5_nomes_test:"✅ 3 проверенных имени", sug_energia8:"✅ Рекомендации с энергией 8",
        calc_letra:"✅ Расчёт по буквам", n5_sugeridos:"✅ 5 предложенных чисел", prior_energia8:"✅ Приоритет энергии 8 (Власть)",
        calc_completo:"✅ Полный расчёт", imovel_anal:"✅ Номер недвижимости проанализирован", energia_ambiente:"✅ Энергия окружения",
        sug_harmon:"✅ Рекомендации по гармонизации", vibracao_diaria:"✅ Ежедневная вибрация", dias_favoraveis:"✅ Благоприятные дни",
        orient_mensal:"✅ Ежемесячные рекомендации", nomes_testados:"✅ Имена проверены", sug_palco:"✅ Сценические варианты",
        energia_nome:"✅ Энергия имени", sug_nomes:"✅ Варианты имён", analise_energ:"✅ Энергетический анализ",
        comp_sobrenome:"✅ Совместимость с фамилией", assin_atual:"✅ Текущая подпись проанализирована", variacoes:"✅ Предложенные варианты",
        energia_assin:"✅ Энергия подписи", sug_empresariais:"✅ Бизнес-рекомендации", compatibilidade:"✅ Совместимость",
        pontos_fortes:"✅ Сильные стороны пары", desafios_relacao:"✅ Вызовы в отношениях", todos_membros:"✅ Все члены",
        sinergia:"✅ Семейная синергия", orient_membro:"✅ Рекомендации для каждого члена", planos_prontos:"✅ Готовые планы",
        sob_medida:"✅ Индивидуально", descontos_prog:"✅ Прогрессивные скидки", codigos_presente:"✅ Подарочные коды",
        pet_anal:"✅ Имя питомца проанализировано", sintonia_familia:"✅ Связь с семьёй", nick_anal:"✅ Никнейм проанализирован",
        imagem_online:"✅ Образ в онлайн-мире", dominio_anal:"✅ Домен проанализирован", forca_marca:"✅ Сила для бренда",
        canal_anal:"✅ Канал проанализирован", conexao_audiencia:"✅ Связь с аудиторией", equipe_anal:"✅ Команда проанализирована",
        uniao_membros:"✅ Единство между членами", ong_anal:"✅ НКО проанализирована", causa_potencial:"✅ Дело усилено",
        projeto_anal:"✅ Проект проанализирован", impulso_sucesso:"✅ Импульс к успеху", evento_anal:"✅ Событие проанализировано",
        atmosfera:"✅ Атмосфера для участников", pdf:"📲 PDF + QR-код",
        chefe_membros:"✅ Руководитель × участники", membros_membros:"✅ Участники × участники", compat_cissay:"✅ Совместимость пар", pdf:"📲 PDF + QR-код",
      },
      zh: {
        cam_vida:"✅ 生命道路", expr_alma_pers:"✅ 表现、灵魂、个性", destino:"✅ 命运",
        fase_atual:"✅ 当前人生阶段", ano_pessoal:"✅ 个人年份", tendencias:"✅ 周期趋势",
        n5_detalhados:"✅ 5个详细数字", ciclos3:"✅ 3个生命周期", desafios_real:"✅ 挑战与成就",
        grade_inclusao:"✅ 包含网格", sug_ia:"✅ AI建议", analise_energ_nomes:"✅ 名字能量分析",
        comparativo:"✅ 选项比较",n5_nomes_test:"✅ 测试3个名字", sug_energia8:"✅ 能量8的建议",
        calc_letra:"✅ 逐字母计算", n5_sugeridos:"✅ 5个推荐数字", prior_energia8:"✅ 能量8优先（力量）",
        calc_completo:"✅ 完整计算", imovel_anal:"✅ 房产号码分析", energia_ambiente:"✅ 环境能量",
        sug_harmon:"✅ 协调建议", vibracao_diaria:"✅ 每日振动", dias_favoraveis:"✅ 吉日",
        orient_mensal:"✅ 月度指引", nomes_testados:"✅ 名字已测试", sug_palco:"✅ 舞台名字建议",
        energia_nome:"✅ 名字能量", sug_nomes:"✅ 名字建议", analise_energ:"✅ 能量分析",
        comp_sobrenome:"✅ 姓氏兼容性", assin_atual:"✅ 当前签名分析", variacoes:"✅ 建议变体",
        energia_assin:"✅ 签名能量", sug_empresariais:"✅ 商业建议", compatibilidade:"✅ 兼容性",
        pontos_fortes:"✅ 情侣优势", desafios_relacao:"✅ 关系挑战", todos_membros:"✅ 所有成员",
        sinergia:"✅ 家庭协同", orient_membro:"✅ 按成员指引", planos_prontos:"✅ 现成方案",
        sob_medida:"✅ 定制", descontos_prog:"✅ 阶梯折扣", codigos_presente:"✅ 礼品码",
        pet_anal:"✅ 宠物名字分析", sintonia_familia:"✅ 与家庭的连接", nick_anal:"✅ 昵称分析",
        imagem_online:"✅ 网络形象", dominio_anal:"✅ 域名分析", forca_marca:"✅ 品牌力量",
        canal_anal:"✅ 频道分析", conexao_audiencia:"✅ 与观众连接", equipe_anal:"✅ 团队分析",
        uniao_membros:"✅ 成员团结", ong_anal:"✅ 组织分析", causa_potencial:"✅ 事业增强",
        projeto_anal:"✅ 项目分析", impulso_sucesso:"✅ 成功助推", evento_anal:"✅ 活动分析",
        atmosfera:"✅ 参与者氛围", pdf:"📲 PDF + 二维码",
        chefe_membros:"✅ 管理者 × 成员", membros_membros:"✅ 成员 × 成员", compat_cissay:"✅ 两两兼容性", pdf:"📲 PDF + 二维码",
      },
      ja: {
        cam_vida:"✅ ライフパス", expr_alma_pers:"✅ 表現・魂・性格", destino:"✅ 運命",
        fase_atual:"✅ 現在のライフステージ", ano_pessoal:"✅ パーソナルイヤー", tendencias:"✅ サイクルの傾向",
        n5_detalhados:"✅ 詳細な5つの数字", ciclos3:"✅ 3つのライフサイクル", desafios_real:"✅ 課題と達成",
        grade_inclusao:"✅ インクルージョングリッド", sug_ia:"✅ AIによる提案", analise_energ_nomes:"✅ 名前のエネルギー分析",
        comparativo:"✅ 選択肢の比較",n5_nomes_test:"✅ 3つの名前をテスト", sug_energia8:"✅ エネルギー8の提案",
        calc_letra:"✅ 文字ごとの計算", n5_sugeridos:"✅ 提案された5つの数字", prior_energia8:"✅ エネルギー8優先（力）",
        calc_completo:"✅ 完全な計算", imovel_anal:"✅ 不動産番号を分析", energia_ambiente:"✅ 環境のエネルギー",
        sug_harmon:"✅ 調和の提案", vibracao_diaria:"✅ 毎日の振動", dias_favoraveis:"✅ 吉日",
        orient_mensal:"✅ 毎月のガイダンス", nomes_testados:"✅ テスト済みの名前", sug_palco:"✅ ステージ名の提案",
        energia_nome:"✅ 名前のエネルギー", sug_nomes:"✅ 名前の提案", analise_energ:"✅ エネルギー分析",
        comp_sobrenome:"✅ 姓との相性", assin_atual:"✅ 現在の署名を分析", variacoes:"✅ 提案されたバリエーション",
        energia_assin:"✅ 署名のエネルギー", sug_empresariais:"✅ ビジネス提案", compatibilidade:"✅ 相性",
        pontos_fortes:"✅ カップルの強み", desafios_relacao:"✅ 関係の課題", todos_membros:"✅ 全メンバー",
        sinergia:"✅ 家族のシナジー", orient_membro:"✅ メンバー別ガイダンス", planos_prontos:"✅ 既製プラン",
        sob_medida:"✅ カスタムメイド", descontos_prog:"✅ 段階的割引", codigos_presente:"✅ ギフトコード",
        pet_anal:"✅ ペット名を分析", sintonia_familia:"✅ 家族とのつながり", nick_anal:"✅ ニックネームを分析",
        imagem_online:"✅ オンライン上のイメージ", dominio_anal:"✅ ドメインを分析", forca_marca:"✅ ブランドの力",
        canal_anal:"✅ チャンネルを分析", conexao_audiencia:"✅ 視聴者とのつながり", equipe_anal:"✅ チームを分析",
        uniao_membros:"✅ メンバー間の結束", ong_anal:"✅ NGOを分析", causa_potencial:"✅ 活動を強化",
        projeto_anal:"✅ プロジェクトを分析", impulso_sucesso:"✅ 成功への後押し", evento_anal:"✅ イベントを分析",
        atmosfera:"✅ 参加者のための雰囲気", pdf:"📲 PDF + QRコード",
        chefe_membros:"✅ 上司 × メンバー", membros_membros:"✅ メンバー × メンバー", compat_cissay:"✅ ペアの相性", pdf:"📲 PDF + QRコード",
      },
      id: {
        cam_vida:"✅ Jalan Hidup", expr_alma_pers:"✅ Ekspresi, Jiwa, Kepribadian", destino:"✅ Takdir",
        fase_atual:"✅ Fase Kehidupan Saat Ini", ano_pessoal:"✅ Tahun Pribadi", tendencias:"✅ Tren Siklus",
        n5_detalhados:"✅ 5 angka terperinci", ciclos3:"✅ 3 Siklus Kehidupan", desafios_real:"✅ Tantangan dan Pencapaian",
        grade_inclusao:"✅ Grid Inklusi", sug_ia:"✅ Saran dengan AI", analise_energ_nomes:"✅ Analisis energi nama",
        comparativo:"✅ Perbandingan opsi",n5_nomes_test:"✅ 3 nama diuji", sug_energia8:"✅ Saran dengan energi 8",
        calc_letra:"✅ Perhitungan huruf demi huruf", n5_sugeridos:"✅ 5 angka yang disarankan", prior_energia8:"✅ Prioritas energi 8 (Kekuatan)",
        calc_completo:"✅ Perhitungan lengkap", imovel_anal:"✅ Nomor properti dianalisis", energia_ambiente:"✅ Energi lingkungan",
        sug_harmon:"✅ Saran harmonisasi", vibracao_diaria:"✅ Getaran harian", dias_favoraveis:"✅ Hari-hari baik",
        orient_mensal:"✅ Panduan bulanan", nomes_testados:"✅ Nama diuji", sug_palco:"✅ Saran panggung",
        energia_nome:"✅ Energi nama", sug_nomes:"✅ Saran nama", analise_energ:"✅ Analisis energi",
        comp_sobrenome:"✅ Kecocokan dengan nama keluarga", assin_atual:"✅ Tanda tangan saat ini dianalisis", variacoes:"✅ Variasi yang disarankan",
        energia_assin:"✅ Energi tanda tangan", sug_empresariais:"✅ Saran bisnis", compatibilidade:"✅ Kecocokan",
        pontos_fortes:"✅ Kekuatan pasangan", desafios_relacao:"✅ Tantangan hubungan", todos_membros:"✅ Semua anggota",
        sinergia:"✅ Sinergi keluarga", orient_membro:"✅ Panduan per anggota", planos_prontos:"✅ Paket siap pakai",
        sob_medida:"✅ Sesuai permintaan", descontos_prog:"✅ Diskon bertingkat", codigos_presente:"✅ Kode hadiah",
        pet_anal:"✅ Nama hewan peliharaan dianalisis", sintonia_familia:"✅ Koneksi dengan keluarga", nick_anal:"✅ Nama panggilan dianalisis",
        imagem_online:"✅ Citra di dunia online", dominio_anal:"✅ Domain dianalisis", forca_marca:"✅ Kekuatan untuk merek",
        canal_anal:"✅ Kanal dianalisis", conexao_audiencia:"✅ Koneksi dengan audiens", equipe_anal:"✅ Tim dianalisis",
        uniao_membros:"✅ Persatuan antar anggota", ong_anal:"✅ LSM dianalisis", causa_potencial:"✅ Penyebab diperkuat",
        projeto_anal:"✅ Proyek dianalisis", impulso_sucesso:"✅ Dorongan menuju sukses", evento_anal:"✅ Acara dianalisis",
        atmosfera:"✅ Atmosfer untuk peserta", pdf:"📲 PDF + Kode QR",
        chefe_membros:"✅ Manajer × anggota tim", membros_membros:"✅ Anggota × anggota", compat_cissay:"✅ Kompatibilitas antar-pasangan", pdf:"📲 PDF + kode QR",
      },
      tr: {
        cam_vida:"✅ Yaşam Yolu", expr_alma_pers:"✅ İfade, Ruh, Kişilik", destino:"✅ Kader",
        fase_atual:"✅ Mevcut Yaşam Evresi", ano_pessoal:"✅ Kişisel Yıl", tendencias:"✅ Döngü eğilimleri",
        n5_detalhados:"✅ 5 ayrıntılı sayı", ciclos3:"✅ 3 Yaşam Döngüsü", desafios_real:"✅ Zorluklar ve Başarılar",
        grade_inclusao:"✅ Dahil Etme Izgarası", sug_ia:"✅ Yapay zekâ ile öneriler", analise_energ_nomes:"✅ İsimlerin enerji analizi",
        comparativo:"✅ Seçenek karşılaştırması",n5_nomes_test:"✅ 3 isim test edildi", sug_energia8:"✅ 8 enerjisiyle öneriler",
        calc_letra:"✅ Harf harf hesaplama", n5_sugeridos:"✅ 5 önerilen sayı", prior_energia8:"✅ 8 enerjisi önceliği (Güç)",
        calc_completo:"✅ Eksiksiz hesaplama", imovel_anal:"✅ Mülk numarası analiz edildi", energia_ambiente:"✅ Ortam enerjisi",
        sug_harmon:"✅ Uyum önerileri", vibracao_diaria:"✅ Günlük titreşim", dias_favoraveis:"✅ Uğurlu günler",
        orient_mensal:"✅ Aylık yönlendirme", nomes_testados:"✅ İsimler test edildi", sug_palco:"✅ Sahne ismi önerileri",
        energia_nome:"✅ İsim enerjisi", sug_nomes:"✅ İsim önerileri", analise_energ:"✅ Enerji analizi",
        comp_sobrenome:"✅ Soyadı uyumu", assin_atual:"✅ Mevcut imza analiz edildi", variacoes:"✅ Önerilen varyasyonlar",
        energia_assin:"✅ İmzanın enerjisi", sug_empresariais:"✅ İş önerileri", compatibilidade:"✅ Uyum",
        pontos_fortes:"✅ Çiftin güçlü yönleri", desafios_relacao:"✅ İlişkinin zorlukları", todos_membros:"✅ Tüm üyeler",
        sinergia:"✅ Aile sinerjisi", orient_membro:"✅ Üye başına yönlendirme", planos_prontos:"✅ Hazır planlar",
        sob_medida:"✅ Özel yapım", descontos_prog:"✅ Kademeli indirimler", codigos_presente:"✅ Hediye kodları",
        pet_anal:"✅ Evcil hayvan adı analiz edildi", sintonia_familia:"✅ Aileyle bağ", nick_anal:"✅ Takma ad analiz edildi",
        imagem_online:"✅ Çevrimiçi imaj", dominio_anal:"✅ Alan adı analiz edildi", forca_marca:"✅ Marka gücü",
        canal_anal:"✅ Kanal analiz edildi", conexao_audiencia:"✅ İzleyiciyle bağ", equipe_anal:"✅ Ekip analiz edildi",
        uniao_membros:"✅ Üyeler arası birlik", ong_anal:"✅ STK analiz edildi", causa_potencial:"✅ Dava güçlendirildi",
        projeto_anal:"✅ Proje analiz edildi", impulso_sucesso:"✅ Başarı için itici güç", evento_anal:"✅ Etkinlik analiz edildi",
        atmosfera:"✅ Katılımcılar için atmosfer", pdf:"📲 PDF + QR Kod",
        chefe_membros:"✅ Yönetici × ekip üyeleri", membros_membros:"✅ Üyeler × üyeler", compat_cissay:"✅ Çiftler arası uyum", pdf:"📲 PDF + QR kod",
      },
      vi: {
        cam_vida:"✅ Đường Đời", expr_alma_pers:"✅ Biểu Đạt, Tâm Hồn, Tính Cách", destino:"✅ Định Mệnh",
        fase_atual:"✅ Giai Đoạn Cuộc Sống Hiện Tại", ano_pessoal:"✅ Năm Cá Nhân", tendencias:"✅ Xu Hướng Chu Kỳ",
        n5_detalhados:"✅ 5 con số chi tiết", ciclos3:"✅ 3 Chu Kỳ Cuộc Đời", desafios_real:"✅ Thử Thách và Thành Tựu",
        grade_inclusao:"✅ Lưới Bao Gồm", sug_ia:"✅ Gợi ý bằng AI", analise_energ_nomes:"✅ Phân tích năng lượng tên",
        comparativo:"✅ So sánh lựa chọn",n5_nomes_test:"✅ 3 tên đã thử", sug_energia8:"✅ Gợi ý với năng lượng 8",
        calc_letra:"✅ Tính từng chữ cái", n5_sugeridos:"✅ 5 con số gợi ý", prior_energia8:"✅ Ưu tiên năng lượng 8 (Quyền Lực)",
        calc_completo:"✅ Tính toán đầy đủ", imovel_anal:"✅ Số bất động sản được phân tích", energia_ambiente:"✅ Năng lượng môi trường",
        sug_harmon:"✅ Gợi ý hài hòa", vibracao_diaria:"✅ Rung động hàng ngày", dias_favoraveis:"✅ Ngày thuận lợi",
        orient_mensal:"✅ Hướng dẫn hàng tháng", nomes_testados:"✅ Tên đã thử", sug_palco:"✅ Gợi ý nghệ danh",
        energia_nome:"✅ Năng lượng tên", sug_nomes:"✅ Gợi ý tên", analise_energ:"✅ Phân tích năng lượng",
        comp_sobrenome:"✅ Tương hợp với họ", assin_atual:"✅ Chữ ký hiện tại được phân tích", variacoes:"✅ Các biến thể gợi ý",
        energia_assin:"✅ Năng lượng chữ ký", sug_empresariais:"✅ Gợi ý kinh doanh", compatibilidade:"✅ Sự tương hợp",
        pontos_fortes:"✅ Điểm mạnh của cặp đôi", desafios_relacao:"✅ Thử thách của mối quan hệ", todos_membros:"✅ Tất cả thành viên",
        sinergia:"✅ Sự cộng hưởng gia đình", orient_membro:"✅ Hướng dẫn theo thành viên", planos_prontos:"✅ Gói có sẵn",
        sob_medida:"✅ Theo yêu cầu", descontos_prog:"✅ Giảm giá theo bậc", codigos_presente:"✅ Mã quà tặng",
        pet_anal:"✅ Tên thú cưng được phân tích", sintonia_familia:"✅ Kết nối với gia đình", nick_anal:"✅ Biệt danh được phân tích",
        imagem_online:"✅ Hình ảnh trên thế giới trực tuyến", dominio_anal:"✅ Tên miền được phân tích", forca_marca:"✅ Sức mạnh cho thương hiệu",
        canal_anal:"✅ Kênh được phân tích", conexao_audiencia:"✅ Kết nối với khán giả", equipe_anal:"✅ Đội nhóm được phân tích",
        uniao_membros:"✅ Đoàn kết giữa các thành viên", ong_anal:"✅ Tổ chức được phân tích", causa_potencial:"✅ Sứ mệnh được khuếch đại",
        projeto_anal:"✅ Dự án được phân tích", impulso_sucesso:"✅ Động lực cho thành công", evento_anal:"✅ Sự kiện được phân tích",
        atmosfera:"✅ Không khí cho người tham dự", pdf:"📲 PDF + Mã QR",
        chefe_membros:"✅ Quản lý × thành viên", membros_membros:"✅ Thành viên × thành viên", compat_cissay:"✅ Tương hợp theo cặp", pdf:"📲 PDF + mã QR",
      },
      he: {
        cam_vida:"✅ מסלול חיים", expr_alma_pers:"✅ ביטוי, נשמה, אישיות", destino:"✅ גורל",
        fase_atual:"✅ שלב חיים נוכחי", ano_pessoal:"✅ שנה אישית", tendencias:"✅ מגמות המחזור",
        n5_detalhados:"✅ 5 מספרים מפורטים", ciclos3:"✅ 3 מחזורי חיים", desafios_real:"✅ אתגרים והישגים",
        grade_inclusao:"✅ רשת הכללה", sug_ia:"✅ הצעות עם AI", analise_energ_nomes:"✅ ניתוח אנרגטי של שמות",
        comparativo:"✅ השוואת אפשרויות",n5_nomes_test:"✅ 3 שמות שנבדקו", sug_energia8:"✅ הצעות עם אנרגיה 8",
        calc_letra:"✅ חישוב אות אחר אות", n5_sugeridos:"✅ 5 מספרים מוצעים", prior_energia8:"✅ עדיפות אנרגיה 8 (כוח)",
        calc_completo:"✅ חישוב מלא", imovel_anal:"✅ מספר הנכס נותח", energia_ambiente:"✅ אנרגיית הסביבה",
        sug_harmon:"✅ הצעות להרמוניה", vibracao_diaria:"✅ רטט יומי", dias_favoraveis:"✅ ימים מועדפים",
        orient_mensal:"✅ הדרכה חודשית", nomes_testados:"✅ שמות שנבדקו", sug_palco:"✅ הצעות לבמה",
        energia_nome:"✅ אנרגיית השם", sug_nomes:"✅ הצעות לשמות", analise_energ:"✅ ניתוח אנרגטי",
        comp_sobrenome:"✅ התאמה לשם משפחה", assin_atual:"✅ החתימה הנוכחית נותחה", variacoes:"✅ וריאציות מוצעות",
        energia_assin:"✅ אנרגיית החתימה", sug_empresariais:"✅ הצעות עסקיות", compatibilidade:"✅ תאימות",
        pontos_fortes:"✅ נקודות החוזק של הזוג", desafios_relacao:"✅ אתגרי הקשר", todos_membros:"✅ כל החברים",
        sinergia:"✅ סינרגיה משפחתית", orient_membro:"✅ הדרכה לכל חבר", planos_prontos:"✅ תוכניות מוכנות",
        sob_medida:"✅ בהתאמה אישית", descontos_prog:"✅ הנחות מדורגות", codigos_presente:"✅ קודי מתנה",
        pet_anal:"✅ שם חיית המחמד נותח", sintonia_familia:"✅ קשר עם המשפחה", nick_anal:"✅ הכינוי נותח",
        imagem_online:"✅ התדמית בעולם המקוון", dominio_anal:"✅ הדומיין נותח", forca_marca:"✅ כוח למותג",
        canal_anal:"✅ הערוץ נותח", conexao_audiencia:"✅ קשר עם הקהל", equipe_anal:"✅ הצוות נותח",
        uniao_membros:"✅ אחדות בין החברים", ong_anal:"✅ הארגון נותח", causa_potencial:"✅ המטרה מוגברת",
        projeto_anal:"✅ הפרויקט נותח", impulso_sucesso:"✅ דחיפה להצלחה", evento_anal:"✅ האירוע נותח",
        atmosfera:"✅ אווירה למשתתפים", pdf:"📲 PDF + קוד QR",
        chefe_membros:"✅ מנהל × חברי צוות", membros_membros:"✅ חברי צוות × חברי צוות", compat_cissay:"✅ תאימות בין זוגות", pdf:"📲 PDF + קוד QR",
      },
      ar: {
        cam_vida:"✅ مسار الحياة", expr_alma_pers:"✅ التعبير والروح والشخصية", destino:"✅ القدر",
        fase_atual:"✅ مرحلة الحياة الحالية", ano_pessoal:"✅ السنة الشخصية", tendencias:"✅ اتجاهات الدورة",
        n5_detalhados:"✅ 5 أرقام مفصلة", ciclos3:"✅ 3 دورات حياة", desafios_real:"✅ التحديات والإنجازات",
        grade_inclusao:"✅ شبكة الإدماج", sug_ia:"✅ اقتراحات بالذكاء الاصطناعي", analise_energ_nomes:"✅ تحليل طاقة الأسماء",
        comparativo:"✅ مقارنة الخيارات",n5_nomes_test:"✅ 3 أسماء مختبرة", sug_energia8:"✅ اقتراحات بطاقة 8",
        calc_letra:"✅ حساب حرف بحرف", n5_sugeridos:"✅ 5 أرقام مقترحة", prior_energia8:"✅ أولوية الطاقة 8 (القوة)",
        calc_completo:"✅ حساب كامل", imovel_anal:"✅ تم تحليل رقم العقار", energia_ambiente:"✅ طاقة البيئة",
        sug_harmon:"✅ اقتراحات الانسجام", vibracao_diaria:"✅ الاهتزاز اليومي", dias_favoraveis:"✅ الأيام المواتية",
        orient_mensal:"✅ توجيه شهري", nomes_testados:"✅ أسماء مختبرة", sug_palco:"✅ اقتراحات للمسرح",
        energia_nome:"✅ طاقة الاسم", sug_nomes:"✅ اقتراحات أسماء", analise_energ:"✅ تحليل الطاقة",
        comp_sobrenome:"✅ التوافق مع اسم العائلة", assin_atual:"✅ تم تحليل التوقيع الحالي", variacoes:"✅ صيغ مقترحة",
        energia_assin:"✅ طاقة التوقيع", sug_empresariais:"✅ اقتراحات تجارية", compatibilidade:"✅ التوافق",
        pontos_fortes:"✅ نقاط قوة الثنائي", desafios_relacao:"✅ تحديات العلاقة", todos_membros:"✅ جميع الأعضاء",
        sinergia:"✅ التآزر العائلي", orient_membro:"✅ توجيه لكل عضو", planos_prontos:"✅ خطط جاهزة",
        sob_medida:"✅ حسب الطلب", descontos_prog:"✅ خصومات تصاعدية", codigos_presente:"✅ أكواد هدايا",
        pet_anal:"✅ تم تحليل اسم الحيوان الأليف", sintonia_familia:"✅ الارتباط بالعائلة", nick_anal:"✅ تم تحليل اللقب",
        imagem_online:"✅ الصورة في العالم الرقمي", dominio_anal:"✅ تم تحليل النطاق", forca_marca:"✅ قوة للعلامة التجارية",
        canal_anal:"✅ تم تحليل القناة", conexao_audiencia:"✅ التواصل مع الجمهور", equipe_anal:"✅ تم تحليل الفريق",
        uniao_membros:"✅ الوحدة بين الأعضاء", ong_anal:"✅ تم تحليل المنظمة", causa_potencial:"✅ تعزيز القضية",
        projeto_anal:"✅ تم تحليل المشروع", impulso_sucesso:"✅ دفع نحو النجاح", evento_anal:"✅ تم تحليل الحدث",
        atmosfera:"✅ أجواء للمشاركين", pdf:"📲 PDF + رمز QR",
        chefe_membros:"✅ المدير × أعضاء الفريق", membros_membros:"✅ الأعضاء × الأعضاء", compat_cissay:"✅ التوافق بين الأزواج", pdf:"📲 PDF + رمز QR",
      },   
     };
    var M = {
      express:["cam_vida","expr_alma_pers","destino","pdf"],
      vida:["fase_atual","ano_pessoal","tendencias","pdf"],
      ia:["sug_ia","analise_energ_nomes","comparativo","pdf"],
      nome_pet:["pet_anal","energia_nome","sintonia_familia","pdf"],
      nickname:["nick_anal","energia_nome","imagem_online","pdf"],
      nome_dominio:["dominio_anal","energia_nome","forca_marca","pdf"],
      nome_canal:["canal_anal","energia_nome","conexao_audiencia","pdf"],
      nome_equipe:["equipe_anal","energia_nome","uniao_membros","pdf"],
      nome_projeto:["projeto_anal","energia_nome","impulso_sucesso","pdf"],
      nome_evento:["evento_anal","energia_nome","atmosfera","pdf"],
      completo:["n5_detalhados","ciclos3","desafios_real","grade_inclusao","pdf"],
      urna:["n5_nomes_test","sug_energia8","calc_letra","pdf"],
      eleitoral:["n5_sugeridos","prior_energia8","calc_completo","pdf"],
      imovel:["imovel_anal","energia_ambiente","sug_harmon","pdf"],
      calendario:["vibracao_diaria","dias_favoraveis","orient_mensal","pdf"],
      artistico:["nomes_testados","sug_palco","energia_nome","pdf"],
      bebe:["sug_nomes","analise_energ","comp_sobrenome","pdf"],
      assinatura:["assin_atual","variacoes","energia_assin","pdf"],
      nome_ong:["ong_anal","energia_nome","causa_potencial","pdf"],
      negocio:["nomes_testados","sug_empresariais","energia_nome","pdf"],
      casal:["compatibilidade","pontos_fortes","desafios_relacao","pdf"],
      familia:["todos_membros","sinergia","orient_membro","pdf"],
      compatibilidade_equipes:["chefe_membros","membros_membros","compat_cissay","pdf"],
      coletivo:["planos_prontos","sob_medida","descontos_prog","codigos_presente"]
    };
    
    Object.keys(F).forEach(function (lang) {
      var f = F[lang];
      window.FEAT_TRAD[lang] = {};
      Object.keys(M).forEach(function (prod) {
      window.FEAT_TRAD[lang][prod] = M[prod].map(function (k) { return f[k] || F.pt[k]; });
      });
    });
  })();
}

/* ===== CARDS_TRAD (8 produtos, 14 idiomas) ===== */
window.CARDS_TRAD = window.CARDS_TRAD || {
  pt:{ nome_pet:"Nome do Pet", nome_pet_desc:"A energia do nome do seu animal de estimação.", nickname:"Nickname Digital", nickname_desc:"A vibração do seu nickname nas redes.", nome_dominio:"Nome do Domínio", nome_dominio_desc:"A energia do nome do seu domínio.", nome_canal:"Nome do Canal", nome_canal_desc:"A energia do nome do seu canal.", nome_equipe:"Nome da Equipe", nome_equipe_desc:"A vibração do nome da sua equipe.", nome_ong:"Nome de ONG", nome_ong_desc:"A energia do nome da sua organização.", nome_projeto:"Nome do Projeto", nome_projeto_desc:"A energia do nome do seu projeto.", nome_evento:"Nome do Evento", nome_evento_desc:"A vibração do nome do seu evento.", buscar:"Buscar" },
  en:{ nome_pet:"Pet Name", nome_pet_desc:"The energy of your pet's name.", nickname:"Digital Nickname", nickname_desc:"The vibration of your nickname online.", nome_dominio:"Domain Name", nome_dominio_desc:"The energy of your domain name.", nome_canal:"Channel Name", nome_canal_desc:"The energy of your channel name.", nome_equipe:"Team Name", nome_equipe_desc:"The vibration of your team's name.", nome_ong:"NGO Name", nome_ong_desc:"The energy of your organization's name.", nome_projeto:"Project Name", nome_projeto_desc:"The energy of your project name.", nome_evento:"Event Name", nome_evento_desc:"The vibration of your event's name.", buscar:"Search" },
  es:{ nome_pet:"Nombre de la Mascota", nome_pet_desc:"La energía del nombre de tu mascota.", nickname:"Apodo Digital", nickname_desc:"La vibración de tu apodo en redes.", nome_dominio:"Nombre del Dominio", nome_dominio_desc:"La energía del nombre de tu dominio.", nome_canal:"Nombre del Canal", nome_canal_desc:"La energía del nombre de tu canal.", nome_equipe:"Nombre del Equipo", nome_equipe_desc:"La vibración del nombre de tu equipo.", nome_ong:"Nombre de la ONG", nome_ong_desc:"La energía del nombre de tu organización.", nome_projeto:"Nombre del Proyecto", nome_projeto_desc:"La energía del nombre de tu proyecto.", nome_evento:"Nombre del Evento", nome_evento_desc:"La vibración del nombre de tu evento.", buscar:"Buscar" },
  fr:{ nome_pet:"Nom de l'animal", nome_pet_desc:"L'énergie du nom de votre animal.", nickname:"Surnom numérique", nickname_desc:"La vibration de votre surnom en ligne.", nome_dominio:"Nom de domaine", nome_dominio_desc:"L'énergie du nom de votre domaine.", nome_canal:"Nom de la chaîne", nome_canal_desc:"L'énergie du nom de votre chaîne.", nome_equipe:"Nom de l'équipe", nome_equipe_desc:"La vibration du nom de votre équipe.", nome_ong:"Nom de l'ONG", nome_ong_desc:"L'énergie du nom de votre organisation.", nome_projeto:"Nom du projet", nome_projeto_desc:"L'énergie du nom de votre projet.", nome_evento:"Nom de l'événement", nome_evento_desc:"La vibration du nom de votre événement.", buscar:"Rechercher" },
  it:{ nome_pet:"Nome dell'animale", nome_pet_desc:"L'energia del nome del tuo animale.", nickname:"Soprannome digitale", nickname_desc:"La vibrazione del tuo soprannome online.", nome_dominio:"Nome del dominio", nome_dominio_desc:"L'energia del nome del tuo dominio.", nome_canal:"Nome del canale", nome_canal_desc:"L'energia del nome del tuo canale.", nome_equipe:"Nome del team", nome_equipe_desc:"La vibrazione del nome del tuo team.", nome_ong:"Nome dell'ONG", nome_ong_desc:"L'energia del nome della tua organizzazione.", nome_projeto:"Nome del progetto", nome_projeto_desc:"L'energia del nome del tuo progetto.", nome_evento:"Nome dell'evento", nome_evento_desc:"La vibrazione del nome del tuo evento.", buscar:"Cerca" },
  de:{ nome_pet:"Haustiername", nome_pet_desc:"Die Energie des Namens Ihres Haustiers.", nickname:"Digitaler Spitzname", nickname_desc:"Die Schwingung Ihres Spitznamens online.", nome_dominio:"Domainname", nome_dominio_desc:"Die Energie Ihres Domainnamens.", nome_canal:"Kanalname", nome_canal_desc:"Die Energie Ihres Kanalnamens.", nome_equipe:"Teamname", nome_equipe_desc:"Die Schwingung des Namens Ihres Teams.", nome_ong:"NGO-Name", nome_ong_desc:"Die Energie des Namens Ihrer Organisation.", nome_projeto:"Projektname", nome_projeto_desc:"Die Energie Ihres Projektnamens.", nome_evento:"Veranstaltungsname", nome_evento_desc:"Die Schwingung des Namens Ihrer Veranstaltung.", buscar:"Suchen" },
  ru:{ nome_pet:"Имя питомца", nome_pet_desc:"Энергия имени вашего питомца.", nickname:"Цифровой никнейм", nickname_desc:"Вибрация вашего никнейма в сети.", nome_dominio:"Доменное имя", nome_dominio_desc:"Энергия вашего доменного имени.", nome_canal:"Название канала", nome_canal_desc:"Энергия названия вашего канала.", nome_equipe:"Название команды", nome_equipe_desc:"Вибрация названия вашей команды.", nome_ong:"Название НПО", nome_ong_desc:"Энергия названия вашей организации.", nome_projeto:"Название проекта", nome_projeto_desc:"Энергия названия вашего проекта.", nome_evento:"Название события", nome_evento_desc:"Вибрация названия вашего события.", buscar:"Поиск" },
  zh:{ nome_pet:"宠物名称", nome_pet_desc:"您的宠物名字的能量。", nickname:"数字昵称", nickname_desc:"您的网络昵称的振动。", nome_dominio:"域名", nome_dominio_desc:"您的域名的能量。", nome_canal:"频道名称", nome_canal_desc:"您的频道名称的能量。", nome_equipe:"团队名称", nome_equipe_desc:"您的团队名称的振动。", nome_ong:"非政府组织名称", nome_ong_desc:"您的组织名称的能量。", nome_projeto:"项目名称", nome_projeto_desc:"您的项目名称的能量。", nome_evento:"活动名称", nome_evento_desc:"您的活动名称的振动。", buscar:"搜索" },
  ja:{ nome_pet:"ペット名", nome_pet_desc:"ペットの名前のエネルギー。", nickname:"デジタルニックネーム", nickname_desc:"オンラインのニックネームの振動。", nome_dominio:"ドメイン名", nome_dominio_desc:"ドメイン名のエネルギー。", nome_canal:"チャンネル名", nome_canal_desc:"チャンネル名のエネルギー。", nome_equipe:"チーム名", nome_equipe_desc:"チーム名の振動。", nome_ong:"NGO名", nome_ong_desc:"組織名のエネルギー。", nome_projeto:"プロジェクト名", nome_projeto_desc:"プロジェクト名のエネルギー。", nome_evento:"イベント名", nome_evento_desc:"イベント名の振動。", buscar:"検索" }, 
  ar:{ nome_pet:"اسم الحيوان الأليف", nome_pet_desc:"طاقة اسم حيوانك الأليف.", nickname:"الاسم المستعار الرقمي", nickname_desc:"اهتزاز اسمك المستعار على الإنترنت.", nome_dominio:"اسم النطاق", nome_dominio_desc:"طاقة اسم النطاق الخاص بك.", nome_canal:"اسم القناة", nome_canal_desc:"طاقة اسم قناتك.", nome_equipe:"اسم الفريق", nome_equipe_desc:"اهتزاز اسم فريقك.", nome_ong:"اسم المنظمة", nome_ong_desc:"طاقة اسم مؤسستك.", nome_projeto:"اسم المشروع", nome_projeto_desc:"طاقة اسم مشروعك.", nome_evento:"اسم الفعالية", nome_evento_desc:"اهتزاز اسم فعاليتك.", buscar:"بحث" },
  he:{ nome_pet:"שם חיית המחמד", nome_pet_desc:"האנרגיה של שם חיית המחמד שלך.", nickname:"כינוי דיגיטלי", nickname_desc:"הרטט של הכינוי שלך ברשת.", nome_dominio:"שם הדומיין", nome_dominio_desc:"האנרגיה של שם הדומיין שלך.", nome_canal:"שם הערוץ", nome_canal_desc:"האנרגיה של שם הערוץ שלך.", nome_equipe:"שם הצוות", nome_equipe_desc:"הרטט של שם הצוות שלך.", nome_ong:"שם הארגון", nome_ong_desc:"האנרגיה של שם הארגון שלך.", nome_projeto:"שם הפרויקט", nome_projeto_desc:"האנרגיה של שם הפרויקט שלך.", nome_evento:"שם האירוע", nome_evento_desc:"הרטט של שם האירוע שלך.", buscar:"חיפוש" },
  id:{ nome_pet:"Nama Hewan Peliharaan", nome_pet_desc:"Energi dari nama hewan peliharaan Anda.", nickname:"Nama Panggilan Digital", nickname_desc:"Getaran nama panggilan Anda di media sosial.", nome_dominio:"Nama Domain", nome_dominio_desc:"Energi dari nama domain Anda.", nome_canal:"Nama Kanal", nome_canal_desc:"Energi dari nama kanal Anda.", nome_equipe:"Nama Tim", nome_equipe_desc:"Getaran dari nama tim Anda.", nome_ong:"Nama LSM", nome_ong_desc:"Energi dari nama organisasi Anda.", nome_projeto:"Nama Proyek", nome_projeto_desc:"Energi dari nama proyek Anda.", nome_evento:"Nama Acara", nome_evento_desc:"Getaran dari nama acara Anda.", buscar:"Cari" },
  tr:{ nome_pet:"Evcil Hayvan Adı", nome_pet_desc:"Evcil hayvanınızın adının enerjisi.", nickname:"Dijital Takma Ad", nickname_desc:"Çevrimiçi takma adınızın titreşimi.", nome_dominio:"Alan Adı", nome_dominio_desc:"Alan adınızın enerjisi.", nome_canal:"Kanal Adı", nome_canal_desc:"Kanal adınızın enerjisi.", nome_equipe:"Ekip Adı", nome_equipe_desc:"Ekip adınızın titreşimi.", nome_ong:"STK Adı", nome_ong_desc:"Kuruluşunuzun adının enerjisi.", nome_projeto:"Proje Adı", nome_projeto_desc:"Projenizin adının enerjisi.", nome_evento:"Etkinlik Adı", nome_evento_desc:"Etkinliğinizin adının titreşimi.", buscar:"Ara" },
  vi:{ nome_pet:"Tên Thú Cưng", nome_pet_desc:"Năng lượng của tên thú cưng của bạn.", nickname:"Biệt Danh Kỹ Thuật Số", nickname_desc:"Rung động của biệt danh trực tuyến của bạn.", nome_dominio:"Tên Miền", nome_dominio_desc:"Năng lượng của tên miền của bạn.", nome_canal:"Tên Kênh", nome_canal_desc:"Năng lượng của tên kênh của bạn.", nome_equipe:"Tên Đội Nhóm", nome_equipe_desc:"Rung động của tên đội nhóm của bạn.", nome_ong:"Tên Tổ Chức", nome_ong_desc:"Năng lượng của tên tổ chức của bạn.", nome_projeto:"Tên Dự Án", nome_projeto_desc:"Năng lượng của tên dự án của bạn.", nome_evento:"Tên Sự Kiện", nome_evento_desc:"Rung động của tên sự kiện của bạn.", buscar:"Tìm Kiếm" }
};

/* ===== MONTAR_TRAD ===== */
window.MONTAR_TRAD = window.MONTAR_TRAD || {
  pt:{ titulo:"Montar Sob Medida", subtitulo:"Escolha os produtos e a energia desejada.", produto:"Produto", energia:"Energia", quantidade:"Quantidade", preco:"Preço", adicionar:"Adicionar", remover:"Remover", finalizar:"Finalizar", bruto:"Valor Bruto", desconto:"Desconto Aplicado", total:"Total", vazio:"Seu carrinho está vazio" },
  en:{ titulo:"Build Custom", subtitulo:"Choose the products and desired energy.", produto:"Product", energia:"Energy", quantidade:"Quantity", preco:"Price", adicionar:"Add", remover:"Remove", finalizar:"Checkout", bruto:"Gross Amount", desconto:"Applied Discount", total:"Total", vazio:"Your cart is empty" },
  es:{ titulo:"Montar a Medida", subtitulo:"Elige los productos y la energía deseada.", produto:"Producto", energia:"Energía", quantidade:"Cantidad", preco:"Precio", adicionar:"Añadir", remover:"Eliminar", finalizar:"Finalizar", bruto:"Importe Bruto", desconto:"Descuento Aplicado", total:"Total", vazio:"Tu carrito está vacío" },
  fr:{ titulo:"Composer sur Mesure", subtitulo:"Choisissez les produits et l'énergie souhaitée.", produto:"Produit", energia:"Énergie", quantidade:"Quantité", preco:"Prix", adicionar:"Ajouter", remover:"Retirer", finalizar:"Finaliser", bruto:"Montant Brut", desconto:"Remise Appliquée", total:"Total", vazio:"Votre panier est vide" },
  it:{ titulo:"Componi su Misura", subtitulo:"Scegli i prodotti e l'energia desiderata.", produto:"Prodotto", energia:"Energia", quantidade:"Quantità", preco:"Prezzo", adicionar:"Aggiungi", remover:"Rimuovi", finalizar:"Finalizza", bruto:"Importo Lordo", desconto:"Sconto Applicato", total:"Totale", vazio:"Il tuo carrello è vuoto" },
  de:{ titulo:"Individuell Zusammenstellen", subtitulo:"Wählen Sie die Produkte und die gewünschte Energie.", produto:"Produkt", energia:"Energie", quantidade:"Menge", preco:"Preis", adicionar:"Hinzufügen", remover:"Entfernen", finalizar:"Abschließen", bruto:"Bruttobetrag", desconto:"Angewendeter Rabatt", total:"Gesamt", vazio:"Ihr Warenkorb ist leer" },
  ru:{ titulo:"Собрать на Заказ", subtitulo:"Выберите продукты и желаемую энергию.", produto:"Продукт", energia:"Энергия", quantidade:"Количество", preco:"Цена", adicionar:"Добавить", remover:"Удалить", finalizar:"Оформить", bruto:"Валовая сумма", desconto:"Примененная скидка", total:"Итого", vazio:"Ваша корзина пуста" },
  zh:{ titulo:"定制组合", subtitulo:"选择产品和所需能量。", produto:"产品", energia:"能量", quantidade:"数量", preco:"价格", adicionar:"添加", remover:"移除", finalizar:"结算", bruto:"总额", desconto:"已应用折扣", total:"总计", vazio:"您的购物车是空的" },
  ja:{ titulo:"カスタム作成", subtitulo:"製品と希望のエネルギーを選択してください。", produto:"製品", energia:"エネルギー", quantidade:"数量", preco:"価格", adicionar:"追加", remover:"削除", finalizar:"確定", bruto:"総額", desconto:"適用割引", total:"合計", vazio:"カートは空です" },
  ar:{ titulo:"تخصيص حسب الطلب", subtitulo:"اختر المنتجات والطاقة المطلوبة.", produto:"المنتج", energia:"الطاقة", quantidade:"الكمية", preco:"السعر", adicionar:"إضافة", remover:"إزالة", finalizar:"إتمام", bruto:"المبلغ الإجمالي", desconto:"الخصم المطبق", total:"الإجمالي", vazio:"سلة التسوق فارغة" },
  he:{ titulo:"הרכבה אישית", subtitulo:"בחרו את המוצרים ואת האנרגיה הרצויה.", produto:"מוצר", energia:"אנרגיה", quantidade:"כמות", preco:"מחיר", adicionar:"הוסף", remover:"הסר", finalizar:"סיים", bruto:"סכום ברוטו", desconto:"הנחה מיושמת", total:"סה״כ", vazio:"העגלה שלך ריקה" },
  id:{ titulo:"Rakit Sesuai Keinginan", subtitulo:"Pilih produk dan energi yang diinginkan.", produto:"Produk", energia:"Energi", quantidade:"Jumlah", preco:"Harga", adicionar:"Tambah", remover:"Hapus", finalizar:"Selesaikan", bruto:"Nilai Kotor", desconto:"Diskon Diterapkan", total:"Total", vazio:"Keranjang Anda kosong" },
  tr:{ titulo:"Özel Oluştur", subtitulo:"İstediğiniz ürünleri ve enerjiyi seçin.", produto:"Ürün", energia:"Enerji", quantidade:"Miktar", preco:"Fiyat", adicionar:"Ekle", remover:"Kaldır", finalizar:"Tamamla", bruto:"Brüt Değer", desconto:"Uygulanan İndirim", total:"Toplam", vazio:"Sepetiniz boş" },
  vi:{ titulo:"Tạo Theo Yêu Cầu", subtitulo:"Chọn sản phẩm và năng lượng mong muốn.", produto:"Sản Phẩm", energia:"Năng Lượng", quantidade:"Số Lượng", preco:"Giá", adicionar:"Thêm", remover:"Xóa", finalizar:"Hoàn Tất", bruto:"Tổng Thô", desconto:"Giảm Giá Áp Dụng", total:"Tổng", vazio:"Giỏ hàng của bạn trống" }
};

/* ===== ENERGIA_TRAD (9 energias, 14 idiomas) ===== */
window.ENERGIA_TRAD = window.ENERGIA_TRAD || {
  pt:{ e1:"Líder", e2:"Diplomata", e3:"Criatividade", e4:"Estrutura", e5:"Liberdade", e6:"Harmonia", e7:"Espiritualidade", e8:"Poder", e9:"Humanitarismo" },
  en:{ e1:"Leader", e2:"Diplomat", e3:"Creativity", e4:"Structure", e5:"Freedom", e6:"Harmony", e7:"Spirituality", e8:"Power", e9:"Humanitarianism" },
  es:{ e1:"Líder", e2:"Diplomático", e3:"Creatividad", e4:"Estructura", e5:"Libertad", e6:"Armonía", e7:"Espiritualidad", e8:"Poder", e9:"Humanitarismo" },
  fr:{ e1:"Leader", e2:"Diplomate", e3:"Créativité", e4:"Structure", e5:"Liberté", e6:"Harmonie", e7:"Spiritualité", e8:"Pouvoir", e9:"Humanitarisme" },
  it:{ e1:"Leader", e2:"Diplomatico", e3:"Creatività", e4:"Struttura", e5:"Libertà", e6:"Armonia", e7:"Spiritualità", e8:"Potere", e9:"Umanitarismo" },
  de:{ e1:"Führer", e2:"Diplomat", e3:"Kreativität", e4:"Struktur", e5:"Freiheit", e6:"Harmonie", e7:"Spiritualität", e8:"Macht", e9:"Humanitarismus" },
  ru:{ e1:"Лидер", e2:"Дипломат", e3:"Творчество", e4:"Структура", e5:"Свобода", e6:"Гармония", e7:"Духовность", e8:"Власть", e9:"Гуманизм" },
  zh:{ e1:"领导者", e2:"外交官", e3:"创造力", e4:"结构", e5:"自由", e6:"和谐", e7:"灵性", e8:"权力", e9:"人道主义" },
  ja:{ e1:"リーダー", e2:"外交官", e3:"創造性", e4:"構造", e5:"自由", e6:"調和", e7:"精神性", e8:"力", e9:"人道主義" },
  ar:{ e1:"قائد", e2:"دبلوماسي", e3:"إبداع", e4:"بنية", e5:"حرية", e6:"انسجام", e7:"روحانية", e8:"قوة", e9:"إنسانية" },
  he:{ e1:"מנהיג", e2:"דיפלומט", e3:"יצירתיות", e4:"מבנה", e5:"חופש", e6:"הרמוניה", e7:"רוחניות", e8:"כוח", e9:"הומניטריות" },
  id:{ e1:"Pemimpin", e2:"Diplomat", e3:"Kreativitas", e4:"Struktur", e5:"Kebebasan", e6:"Harmoni", e7:"Spiritualitas", e8:"Kekuatan", e9:"Kemanusiaan" },
  tr:{ e1:"Lider", e2:"Diplomat", e3:"Yaratıcılık", e4:"Yapı", e5:"Özgürlük", e6:"Uyum", e7:"Maneviyat", e8:"Güç", e9:"İnsaniyet" },
  vi:{ e1:"Lãnh đạo", e2:"Nhà ngoại giao", e3:"Sáng tạo", e4:"Cấu trúc", e5:"Tự do", e6:"Hòa hợp", e7:"Tâm linh", e8:"Sức mạnh", e9:"Nhân đạo" }
};
window.ENERGIA_TITULOS = window.ENERGIA_TITULOS || {};
if (!window.ENERGIA_TITULOS.pt) {
  Object.keys(ENERGIA_TRAD).forEach(function(l) {
    var src = ENERGIA_TRAD[l];
    var out = {};
    for (var k in src) { out[k.replace(/^e/, '')] = src[k]; }  // converte "e1" em "1"
    window.ENERGIA_TITULOS[l] = out;
  });
}

/* ===== ENERGIAS_DESC — descrição completa, 14 idiomas ===== */
window.ENERGIAS_DESC = window.ENERGIAS_DESC || {
  pt:{
    "1":"Iniciativa, início de ciclo, o ser ímpar, Yang.",
    "2":"Sensibilidade, cooperação, o ser par, parceria, Yin.",
    "3":"Brilho, talento, desenvoltura e liberdade.",
    "4":"Trabalho, organização, método, sistema e ordem.",
    "5":"Amor sexual e desejo, amor atrativo, envolvimento emocional.",
    "6":"Espiritualidade, auto-conhecimento, amor humanitário, altruísta e familiar.",
    "7":"Sabedoria, conhecimento, estudo e tecnologia.",
    "8":"Dinheiro, poder e liderança.",
    "9":"Maturidade, fim de ciclo, amor humanitário e social."
  },
  en:{
    "1":"Initiative, the start of a cycle, the odd being, Yang.",
    "2":"Sensitivity, cooperation, the even being, partnership, Yin.",
    "3":"Brilliance, talent, ease and freedom.",
    "4":"Work, organization, method, system and order.",
    "5":"Sexual love and desire, attraction, emotional involvement.",
    "6":"Spirituality, self-knowledge, humanitarian, altruistic and family love.",
    "7":"Wisdom, knowledge, study and technology.",
    "8":"Money, power and leadership.",
    "9":"Maturity, end of a cycle, humanitarian and social love."
  },
  es:{
    "1":"Iniciativa, inicio de ciclo, el ser impar, Yang.",
    "2":"Sensibilidad, cooperación, el ser par, la pareja, Yin.",
    "3":"Brillo, talento, desenvoltura y libertad.",
    "4":"Trabajo, organización, método, sistema y orden.",
    "5":"Amor sexual y deseo, amor atractivo, implicación emocional.",
    "6":"Espiritualidad, autoconocimiento, amor humanitario, altruista y familiar.",
    "7":"Sabiduría, conocimiento, estudio y tecnología.",
    "8":"Dinero, poder y liderazgo.",
    "9":"Madurez, fin de ciclo, amor humanitario y social."
  },
  it:{
    "1":"Iniziativa, inizio del ciclo, l'essere dispari, Yang.",
    "2":"Sensibilità, cooperazione, l'essere pari, la coppia, Yin.",
    "3":"Splendore, talento, disinvoltura e libertà.",
    "4":"Lavoro, organizzazione, metodo, sistema e ordine.",
    "5":"Amore sessuale e desiderio, attrazione, coinvolgimento emotivo.",
    "6":"Spiritualità, conoscenza di sé, amore umanitario, altruista e familiare.",
    "7":"Saggezza, conoscenza, studio e tecnologia.",
    "8":"Denaro, potere e leadership.",
    "9":"Maturità, fine del ciclo, amore umanitario e sociale."
  },
  fr:{
    "1":"Initiative, début de cycle, l'être impair, Yang.",
    "2":"Sensibilité, coopération, l'être pair, le partenariat, Yin.",
    "3":"Éclat, talent, aisance et liberté.",
    "4":"Travail, organisation, méthode, système et ordre.",
    "5":"Amour sexuel et désir, attirance, implication émotionnelle.",
    "6":"Spiritualité, connaissance de soi, amour humanitaire, altruiste et familial.",
    "7":"Sagesse, connaissance, étude et technologie.",
    "8":"Argent, pouvoir et leadership.",
    "9":"Maturité, fin de cycle, amour humanitaire et social."
  },
  de:{
    "1":"Initiative, Zyklusbeginn, das ungerade Wesen, Yang.",
    "2":"Sensibilität, Kooperation, das gerade Wesen, Partnerschaft, Yin.",
    "3":"Ausstrahlung, Talent, Leichtigkeit und Freiheit.",
    "4":"Arbeit, Organisation, Methode, System und Ordnung.",
    "5":"Sexuelle Liebe und Verlangen, Anziehung, emotionale Bindung.",
    "6":"Spiritualität, Selbsterkenntnis, humanitäre, altruistische und familiäre Liebe.",
    "7":"Weisheit, Wissen, Studium und Technologie.",
    "8":"Geld, Macht und Führung.",
    "9":"Reife, Zyklusende, humanitäre und soziale Liebe."
  },
  ru:{
    "1":"Инициатива, начало цикла, нечётное начало, Ян.",
    "2":"Чувствительность, сотрудничество, парность, партнёрство, Инь.",
    "3":"Яркость, талант, лёгкость и свобода.",
    "4":"Труд, организация, метод, система и порядок.",
    "5":"Сексуальная любовь и желание, влечение, эмоциональная вовлечённость.",
    "6":"Духовность, самопознание, гуманитарная, альтруистическая и семейная любовь.",
    "7":"Мудрость, знание, учёба и технологии.",
    "8":"Деньги, власть и лидерство.",
    "9":"Зрелость, завершение цикла, гуманитарная и социальная любовь."
  },
  zh:{
    "1":"主动，循环之始，奇数，阳。",
    "2":"敏感，合作，偶数，伙伴，阴。",
    "3":"光芒，才华，从容与自由。",
    "4":"工作，组织，方法，系统与秩序。",
    "5":"性爱与欲望，吸引，情感投入。",
    "6":"灵性，自我认知，人道之爱、利他之爱与家庭之爱。",
    "7":"智慧，知识，学习与技术。",
    "8":"金钱，权力与领导力。",
    "9":"成熟，周期终结，人道之爱与社会之爱。"
  },
  ja:{
    "1":"主導性、サイクルの始まり、奇数、陽。",
    "2":"感受性、協調、偶数、パートナーシップ、陰。",
    "3":"輝き、才能、軽やかさと自由。",
    "4":"仕事、組織、方法、システムと秩序。",
    "5":"性愛と欲望、惹きつける愛、感情的な関わり。",
    "6":"精神性、自己認識、人道愛・利他愛・家族愛。",
    "7":"知恵、知識、学びと技術。",
    "8":"お金、力、リーダーシップ。",
    "9":"成熟、サイクルの終わり、人道愛と社会愛。"
  },
  id:{
    "1":"Inisiatif, awal siklus, bilangan ganjil, Yang.",
    "2":"Sensitivitas, kerja sama, bilangan genap, kemitraan, Yin.",
    "3":"Kecerlangan, bakat, keluwesan dan kebebasan.",
    "4":"Kerja, organisasi, metode, sistem dan keteraturan.",
    "5":"Cinta seksual dan hasrat, daya tarik, keterlibatan emosional.",
    "6":"Spiritualitas, pengenalan diri, cinta kemanusiaan, altruistik dan keluarga.",
    "7":"Kebijaksanaan, pengetahuan, studi dan teknologi.",
    "8":"Uang, kekuatan dan kepemimpinan.",
    "9":"Kedewasaan, akhir siklus, cinta kemanusiaan dan sosial."
  },
  tr:{
    "1":"İnisiyatif, döngünün başlangıcı, tek olan, Yang.",
    "2":"Hassasiyet, işbirliği, çift olan, ortaklık, Yin.",
    "3":"Işıltı, yetenek, rahatlık ve özgürlük.",
    "4":"Emek, düzen, yöntem, sistem ve nizam.",
    "5":"Cinsel aşk ve arzu, çekim, duygusal bağlılık.",
    "6":"Maneviyat, öz bilgi, insani, özgecil ve aile sevgisi.",
    "7":"Bilgelik, bilgi, öğrenim ve teknoloji.",
    "8":"Para, güç ve liderlik.",
    "9":"Olgunluk, döngünün sonu, insani ve toplumsal sevgi."
  },
  vi:{
    "1":"Khởi xướng, mở đầu chu kỳ, số lẻ, Dương.",
    "2":"Nhạy cảm, hợp tác, số chẵn, đồng hành, Âm.",
    "3":"Tỏa sáng, tài năng, phóng khoáng và tự do.",
    "4":"Lao động, tổ chức, phương pháp, hệ thống và trật tự.",
    "5":"Tình yêu xác thịt và khát vọng, sức hấp dẫn, gắn kết cảm xúc.",
    "6":"Tâm linh, tự nhận thức, tình yêu nhân đạo, vị tha và gia đình.",
    "7":"Trí tuệ, tri thức, học tập và công nghệ.",
    "8":"Tiền bạc, quyền lực và lãnh đạo.",
    "9":"Trưởng thành, kết thúc chu kỳ, tình yêu nhân đạo và xã hội."
  },
  he:{
    "1":"יוזמה, תחילת מחזור, האי-זוגי, יאנג.",
    "2":"רגישות, שיתוף פעולה, הזוגי, שותפות, יין.",
    "3":"זוהר, כישרון, קלות וחופש.",
    "4":"עבודה, ארגון, שיטה, מערכת וסדר.",
    "5":"אהבה מינית ותשוקה, משיכה, מעורבות רגשית.",
    "6":"רוחניות, מודעות עצמית, אהבת האדם, אהבה אלטרואיסטית ומשפחתית.",
    "7":"חוכמה, ידע, לימוד וטכנולוגיה.",
    "8":"כסף, כוח ומנהיגות.",
    "9":"בגרות, סוף מחזור, אהבת האדם והחברה."
  },
  ar:{
    "1":"المبادرة، بداية الدورة، الفردي، اليانغ.",
    "2":"الحساسية، التعاون، الزوجي، الشراكة، الين.",
    "3":"الإشراق، الموهبة، الطلاقة والحرية.",
    "4":"العمل، التنظيم، المنهج، النظام والترتيب.",
    "5":"الحب الجسدي والرغبة، الجذب، الارتباط العاطفي.",
    "6":"الروحانية، معرفة الذات، الحب الإنساني والإيثاري والعائلي.",
    "7":"الحكمة، المعرفة، الدراسة والتقنية.",
    "8":"المال، القوة والقيادة.",
    "9":"النضج، نهاية الدورة، الحب الإنساني والاجتماعي."
  }
};

window.ENERGIAS_BTN = window.ENERGIAS_BTN || { pt:"Pesquisar", en:"Search", es:"Buscar", fr:"Rechercher", it:"Cerca", de:"Suchen", ru:"Поиск", zh:"搜索", ja:"検索", ar:"بحث", he:"חיפוש", id:"Cari", tr:"Ara", vi:"Tìm Kiếm" };

/* ===== DADO_LABEL ===== */
window.DADO_LABEL = window.DADO_LABEL || {
  pt:{nome_pet:"Nome do Pet",nickname:"Nickname Digital",nome_dominio:"Nome do Domínio",nome_canal:"Nome do Canal",nome_equipe:"Nome da Equipe",nome_ong:"Nome da ONG",nome_projeto:"Nome do Projeto",nome_evento:"Nome do Evento", compatibilidade_equipes: "Membros da equipe" },
  en:{nome_pet:"Pet Name",nickname:"Digital Nickname",nome_dominio:"Domain Name",nome_canal:"Channel Name",nome_equipe:"Team Name",nome_ong:"NGO Name",nome_projeto:"Project Name",nome_evento:"Event Name", compatibilidade_equipes: "Team members"},
  es:{nome_pet:"Nombre de Mascota",nickname:"Nickname Digital",nome_dominio:"Nombre de Dominio",nome_canal:"Nombre de Canal",nome_equipe:"Nombre del Equipo",nome_ong:"Nombre de la ONG",nome_projeto:"Nombre del Proyecto",nome_evento:"Nombre del Evento", compatibilidade_equipes: "Miembros del equipo" },
  it:{nome_pet:"Nome dell'Animale",nickname:"Nickname Digitale",nome_dominio:"Nome del Dominio",nome_canal:"Nome del Canale",nome_equipe:"Nome del Team",nome_ong:"Nome dell'ONG",nome_projeto:"Nome del Progetto",nome_evento:"Nome dell'Evento", compatibilidade_equipes: "Membri del team" },
  fr:{nome_pet:"Nom de l'Animal",nickname:"Pseudo Digital",nome_dominio:"Nom de Domaine",nome_canal:"Nom de Chaîne",nome_equipe:"Nom de l'Équipe",nome_ong:"Nom de l'ONG",nome_projeto:"Nom du Projet",nome_evento:"Nom de l'Événement", compatibilidade_equipes: "Membres de l'équipe" },
  de:{nome_pet:"Haustiername",nickname:"Digitaler Nickname",nome_dominio:"Domainname",nome_canal:"Kanalname",nome_equipe:"Teamname",nome_ong:"NGO-Name",nome_projeto:"Projektname",nome_evento:"Veranstaltungsname", compatibilidade_equipes: "Teammitglieder"},
  ja:{nome_pet:"ペットの名前",nickname:"デジタルニックネーム",nome_dominio:"ドメイン名",nome_canal:"チャンネル名",nome_equipe:"チーム名",nome_ong:"NGO名",nome_projeto:"プロジェクト名",nome_evento:"イベント名", compatibilidade_equipes: "チームメンバー"},
  zh:{nome_pet:"宠物名字",nickname:"数字昵称",nome_dominio:"域名",nome_canal:"频道名称",nome_equipe:"团队名称",nome_ong:"NGO名称",nome_projeto:"项目名称",nome_evento:"活动名称", compatibilidade_equipes: "团队成员" },
  ru:{nome_pet:"Имя питомца",nickname:"Цифровой никнейм",nome_dominio:"Имя домена",nome_canal:"Название канала",nome_equipe:"Название команды",nome_ong:"Название НКО",nome_projeto:"Название проекта",nome_evento:"Название события", compatibilidade_equipes: "Члены команды"},
  he:{nome_pet:"שם חיית המחמד",nickname:"כינוי דיגיטלי",nome_dominio:"שם דומיין",nome_canal:"שם הערוץ",nome_equipe:"שם הצוות",nome_ong:"שם העמותה",nome_projeto:"שם הפרויקט",nome_evento:"שם האירוע", compatibilidade_equipes: "חברי הצוות" },
  ar:{nome_pet:"اسم الحيوان الأليف",nickname:"اللقب الرقمي",nome_dominio:"اسم النطاق",nome_canal:"اسم القناة",nome_equipe:"اسم الفريق",nome_ong:"اسم المنظمة",nome_projeto:"اسم المشروع",nome_evento:"اسم الفعالية", compatibilidade_equipes: "أعضاء الفريق" },
  id:{nome_pet:"Nama Hewan Peliharaan",nickname:"Nama Panggilan Digital",nome_dominio:"Nama Domain",nome_canal:"Nama Kanal",nome_equipe:"Nama Tim",nome_ong:"Nama LSM",nome_projeto:"Nama Proyek",nome_evento:"Nama Acara", compatibilidade_equipes: "Anggota tim" },
  tr:{nome_pet:"Evcil Hayvan Adı",nickname:"Dijital Takma Ad",nome_dominio:"Alan Adı",nome_canal:"Kanal Adı",nome_equipe:"Ekip Adı",nome_ong:"STK Adı",nome_projeto:"Proje Adı",nome_evento:"Etkinlik Adı", compatibilidade_equipes: "Ekip üyeleri" },
  vi:{nome_pet:"Tên Thú Cưng",nickname:"Biệt Danh Kỹ Thuật Số",nome_dominio:"Tên Miền",nome_canal:"Tên Kênh",nome_equipe:"Tên Đội Nhóm",nome_ong:"Tên Tổ Chức",nome_projeto:"Tên Dự Án",nome_evento:"Tên Sự Kiện", compatibilidade_equipes: "Thành viên nhóm"}
};

/* ===== DADO_TIPOS ===== */
window.DADO_TIPOS = window.DADO_TIPOS || {
  nome_pet: { label:"Tipo de Pet", opcoes:["Gato","Cão","Pássaro","Réptil","Outro"] },
  nickname: { label:"Tipo de Perfil", opcoes:["Gamer","Criador","Profissional","Artista","Outro"] },
  nome_dominio: { label:"Tipo de Site", opcoes:["Blog","Loja","Portfólio","Empresa","Outro"] },
  nome_canal: { label:"Tipo de Canal", opcoes:["YouTube","Podcast","Twitch","TikTok","Outro"] },
  nome_equipe: { label:"Tipo de Equipe", opcoes:["Esportiva","Empresarial","Projeto","Banda","Outro"] },
  nome_ong: { label:"Tipo de Instituição", opcoes:["ONG","Associação","Instituto","Fundação","Outro"] },
  nome_projeto: { label:"Tipo de Projeto", opcoes:["Pessoal","Empresarial","Social","Cultural","Outro"] },
  nome_evento: { label:"Tipo de Evento", opcoes:["Congresso","Curso","Festa","Palestra","Outro"] }
};

/* ===== OPCOES_FALLBACK ===== */
window.OPCOES_FALLBACK = window.OPCOES_FALLBACK || {
  loja:"Loja", empresa:"Empresa", blog:"Blog", portfolio:"Portfólio",
  comercio:"Comércio", industria:"Indústria", servicos:"Serviços", pessoal:"Pessoal/Individual",
  cao:"Cão", gato:"Gato", passaro:"Pássaro", reptil:"Réptil",
  show:"Show", congresso:"Congresso", festa:"Festa", curso:"Curso", palestra:"Palestra",
  musica:"Música", esporte:"Esporte", cultura:"Cultura", politica:"Política", beleza:"Beleza",
  social:"Social", cultural:"Cultural", esportiva:"Esportiva", banda:"Banda",
  youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", noticias:"Notícias",
  gamer:"Gamer", profissional:"Profissional", criador:"Criador", artista:"Artista",
  ong:"ONG", instituto:"Instituto", associacao:"Associação", fundacao:"Fundação"
};

/* ===== OPCOES_TRAD (14 idiomas) ===== */
window.OPCOES_TRAD = window.OPCOES_TRAD || {
  pt:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Profissional", criador:"Criador", artista:"Artista", ong:"ONG", instituto:"Instituto", associacao:"Associação", fundacao:"Fundação", show:"Show", congresso:"Congresso", festa:"Festa", curso:"Curso", palestra:"Palestra", pessoal:"Pessoal", social:"Social", empresarial:"Empresarial", cultural:"Cultural", esportiva:"Esportiva", banda:"Banda", loja:"Loja", empresa:"Empresa", blog:"Blog", portfolio:"Portfólio", cao:"Cão", gato:"Gato", passaro:"Pássaro", reptil:"Réptil", projeto:"Projeto", esporte:"Esporte", noticias:"Notícias", politica:"Política", beleza:"Beleza", musica:"Música", cultura:"Cultura", comercio:"Comércio", industria:"Indústria", servicos:"Serviços", outro:"OUTRO/QUAL?" },
  en:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Professional", criador:"Creator", artista:"Artist", ong:"NGO", instituto:"Institute", associacao:"Association", fundacao:"Foundation", show:"Show", congresso:"Congress", festa:"Party", curso:"Course", palestra:"Talk", pessoal:"Personal", social:"Social", empresarial:"Business", cultural:"Cultural", esportiva:"Sports", banda:"Band", loja:"Store", empresa:"Company", blog:"Blog", portfolio:"Portfolio", cao:"Dog", gato:"Cat", passaro:"Bird", reptil:"Reptile", projeto:"Project", esporte:"Sports", noticias:"News", politica:"Politics", beleza:"Beauty", musica:"Music", cultura:"Culture", comercio:"Commerce", industria:"Industry", servicos:"Services", outro:"OTHER/WHAT?" },
  es:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Profesional", criador:"Creador", artista:"Artista", ong:"ONG", instituto:"Instituto", associacao:"Asociación", fundacao:"Fundación", show:"Show", congresso:"Congreso", festa:"Fiesta", curso:"Curso", palestra:"Charla", pessoal:"Personal", social:"Social", empresarial:"Empresarial", cultural:"Cultural", esportiva:"Deportiva", banda:"Banda", loja:"Tienda", empresa:"Empresa", blog:"Blog", portfolio:"Portafolio", cao:"Perro", gato:"Gato", passaro:"Pájaro", reptil:"Reptil", projeto:"Proyecto", esporte:"Deporte", noticias:"Noticias", politica:"Política", beleza:"Belleza", musica:"Música", cultura:"Cultura", comercio:"Comercio", industria:"Industria", servicos:"Servicios", outro:"OTRO/¿CUÁL?" },
  fr:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Professionnel", criador:"Créateur", artista:"Artiste", ong:"ONG", instituto:"Institut", associacao:"Association", fundacao:"Fondation", show:"Show", congresso:"Congrès", festa:"Fête", curso:"Cours", palestra:"Conférence", pessoal:"Personnel", social:"Social", empresarial:"Commercial", cultural:"Culturel", esportiva:"Sportive", banda:"Groupe", loja:"Boutique", empresa:"Entreprise", blog:"Blog", portfolio:"Portfolio", cao:"Chien", gato:"Chat", passaro:"Oiseau", reptil:"Reptile", projeto:"Projet", esporte:"Sport", noticias:"Actualités", politica:"Politique", beleza:"Beauté", musica:"Musique", cultura:"Culture", comercio:"Commerce", industria:"Industrie", servicos:"Services", outro:"AUTRE/QUOI?" },
  it:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Professionale", criador:"Creatore", artista:"Artista", ong:"ONG", instituto:"Istituto", associacao:"Associazione", fundacao:"Fondazione", show:"Show", congresso:"Congresso", festa:"Festa", curso:"Corso", palestra:"Conferenza", pessoal:"Personale", social:"Sociale", empresarial:"Aziendale", cultural:"Culturale", esportiva:"Sportiva", banda:"Band", loja:"Negozio", empresa:"Azienda", blog:"Blog", portfolio:"Portfolio", cao:"Cane", gato:"Gatto", passaro:"Uccello", reptil:"Rettile", projeto:"Progetto", esporte:"Sport", noticias:"Notizie", politica:"Politica", beleza:"Bellezza", musica:"Musica", cultura:"Cultura", comercio:"Commercio", industria:"Industria", servicos:"Servizi", outro:"ALTRO/COSA?" },
  de:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Professionell", criador:"Ersteller", artista:"Künstler", ong:"NGO", instituto:"Institut", associacao:"Verein", fundacao:"Stiftung", show:"Show", congresso:"Kongress", festa:"Party", curso:"Kurs", palestra:"Vortrag", pessoal:"Persönlich", social:"Sozial", empresarial:"Geschäftlich", cultural:"Kulturell", esportiva:"Sportlich", banda:"Band", loja:"Geschäft", empresa:"Unternehmen", blog:"Blog", portfolio:"Portfolio", cao:"Hund", gato:"Katze", passaro:"Vogel", reptil:"Reptil", projeto:"Projekt", esporte:"Sport", noticias:"Nachrichten", politica:"Politik", beleza:"Schönheit", musica:"Musik", cultura:"Kultur", comercio:"Handel", industria:"Industrie", servicos:"Dienstleistungen", outro:"ANDERE/WAS?" },
  ru:{ youtube:"YouTube", podcast:"Подкаст", tiktok:"TikTok", twitch:"Twitch", gamer:"Геймер", profissional:"Профессиональный", criador:"Создатель", artista:"Артист", ong:"НПО", instituto:"Институт", associacao:"Ассоциация", fundacao:"Фонд", show:"Шоу", congresso:"Конгресс", festa:"Вечеринка", curso:"Курс", palestra:"Лекция", pessoal:"Личный", social:"Социальный", empresarial:"Деловой", cultural:"Культурный", esportiva:"Спортивная", banda:"Группа", loja:"Магазин", empresa:"Компания", blog:"Блог", portfolio:"Портфолио", cao:"Собака", gato:"Кошка", passaro:"Птица", reptil:"Рептилия", projeto:"Проект", esporte:"Спорт", noticias:"Новости", politica:"Политика", beleza:"Красота", musica:"Музыка", cultura:"Культура", comercio:"Торговля", industria:"Промышленность", servicos:"Услуги", outro:"ДРУГОЕ/КАКОЕ?" },
  zh:{ youtube:"YouTube", podcast:"播客", tiktok:"TikTok", twitch:"Twitch", gamer:"玩家", profissional:"专业", criador:"创作者", artista:"艺术家", ong:"非政府组织", instituto:"研究所", associacao:"协会", fundacao:"基金会", show:"演出", congresso:"大会", festa:"派对", curso:"课程", palestra:"讲座", pessoal:"个人", social:"社交", empresarial:"商业", cultural:"文化", esportiva:"体育", banda:"乐队", loja:"商店", empresa:"公司", blog:"博客", portfolio:"作品集", cao:"狗", gato:"猫", passaro:"鸟", reptil:"爬行动物", projeto:"项目", esporte:"体育", noticias:"新闻", politica:"政治", beleza:"美容", musica:"音乐", cultura:"文化", comercio:"商业", industria:"工业", servicos:"服务", outro:"其他/什么?" },
  ja:{ youtube:"YouTube", podcast:"ポッドキャスト", tiktok:"TikTok", twitch:"Twitch", gamer:"ゲーマー", profissional:"プロフェッショナル", criador:"クリエイター", artista:"アーティスト", ong:"NGO", instituto:"研究所", associacao:"協会", fundacao:"財団", show:"ショー", congresso:"会議", festa:"パーティー", curso:"コース", palestra:"講演", pessoal:"個人", social:"ソーシャル", empresarial:"ビジネス", cultural:"文化的", esportiva:"スポーツ", banda:"バンド", loja:"店", empresa:"会社", blog:"ブログ", portfolio:"ポートフォリオ", cao:"犬", gato:"猫", passaro:"鳥", reptil:"爬虫類", projeto:"プロジェクト", esporte:"スポーツ", noticias:"ニュース", politica:"政治", beleza:"美容", musica:"音楽", cultura:"文化", comercio:"商業", industria:"産業", servicos:"サービス", outro:"その他/何?" },
  ar:{ youtube:"يوتيوب", podcast:"بودكاست", tiktok:"تيك توك", twitch:"تويتش", gamer:"لاعب", profissional:"محترف", criador:"منشئ", artista:"فنان", ong:"منظمة", instituto:"معهد", associacao:"جمعية", fundacao:"مؤسسة", show:"عرض", congresso:"مؤتمر", festa:"حفلة", curso:"دورة", palestra:"محاضرة", pessoal:"شخصي", social:"اجتماعي", empresarial:"تجاري", cultural:"ثقافي", esportiva:"رياضية", banda:"فرقة", loja:"متجر", empresa:"شركة", blog:"مدونة", portfolio:"أعمال", cao:"كلب", gato:"قطة", passaro:"طائر", reptil:"زاحف", projeto:"مشروع", esporte:"رياضة", noticias:"أخبار", politica:"سياسة", beleza:"جمال", musica:"موسيقى", cultura:"ثقافة", comercio:"تجارة", industria:"صناعة", servicos:"خدمات", outro:"آخر/ماذا؟" },
  he:{ youtube:"יוטיוב", podcast:"פודקאסט", tiktok:"טיקטוק", twitch:"טוויץ'", gamer:"גיימר", profissional:"מקצועי", criador:"יוצר", artista:"אמן", ong:"ארגון", instituto:"מכון", associacao:"עמותה", fundacao:"קרן", show:"מופע", congresso:"קונגרס", festa:"מסיבה", curso:"קורס", palestra:"הרצאה", pessoal:"אישי", social:"חברתי", empresarial:"עסקי", cultural:"תרבותי", esportiva:"ספורטיבית", banda:"להקה", loja:"חנות", empresa:"חברה", blog:"בלוג", portfolio:"תיק עבודות", cao:"כלב", gato:"חתול", passaro:"ציפור", reptil:"זוחל", projeto:"פרויקט", esporte:"ספורט", noticias:"חדשות", politica:"פוליטיקה", beleza:"יופי", musica:"מוזיקה", cultura:"תרבות", comercio:"מסחר", industria:"תעשייה", servicos:"שירותים", outro:"אחר/מה?" },
  id:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Gamer", profissional:"Profesional", criador:"Pencipta", artista:"Artis", ong:"LSM", instituto:"Lembaga", associacao:"Asosiasi", fundacao:"Yayasan", show:"Pertunjukan", congresso:"Kongres", festa:"Pesta", curso:"Kursus", palestra:"Ceramah", pessoal:"Pribadi", social:"Sosial", empresarial:"Bisnis", cultural:"Budaya", esportiva:"Olahraga", banda:"Band", loja:"Toko", empresa:"Perusahaan", blog:"Blog", portfolio:"Portofolio", cao:"Anjing", gato:"Kucing", passaro:"Burung", reptil:"Reptil", projeto:"Proyek", esporte:"Olahraga", noticias:"Berita", politica:"Politik", beleza:"Kecantikan", musica:"Musik", cultura:"Budaya", comercio:"Perdagangan", industria:"Industri", servicos:"Layanan", outro:"LAINNYA/APA?" },
  tr:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Oyuncu", profissional:"Profesyonel", criador:"İçerik Üreticisi", artista:"Sanatçı", ong:"STK", instituto:"Enstitü", associacao:"Dernek", fundacao:"Vakıf", show:"Gösteri", congresso:"Kongre", festa:"Parti", curso:"Kurs", palestra:"Konferans", pessoal:"Kişisel", social:"Sosyal", empresarial:"İş", cultural:"Kültürel", esportiva:"Spor", banda:"Müzik Grubu", loja:"Mağaza", empresa:"Şirket", blog:"Blog", portfolio:"Portfolyo", cao:"Köpek", gato:"Kedi", passaro:"Kuş", reptil:"Sürüngen", projeto:"Proje", esporte:"Spor", noticias:"Haberler", politica:"Siyaset", beleza:"Güzellik", musica:"Müzik", cultura:"Kültür", comercio:"Ticaret", industria:"Endüstri", servicos:"Hizmetler", outro:"DİĞER/NE?" },
  vi:{ youtube:"YouTube", podcast:"Podcast", tiktok:"TikTok", twitch:"Twitch", gamer:"Game thủ", profissional:"Chuyên nghiệp", criador:"Người sáng tạo", artista:"Nghệ sĩ", ong:"Tổ chức phi chính phủ", instituto:"Viện", associacao:"Hiệp hội", fundacao:"Quỹ", show:"Buổi diễn", congresso:"Đại hội", festa:"Tiệc", curso:"Khóa học", palestra:"Bài giảng", pessoal:"Cá nhân", social:"Xã hội", empresarial:"Kinh doanh", cultural:"Văn hóa", esportiva:"Thể thao", banda:"Ban nhạc", loja:"Cửa hàng", empresa:"Công ty", blog:"Blog", portfolio:"Hồ sơ năng lực", cao:"Chó", gato:"Mèo", passaro:"Chim", reptil:"Bò sát", projeto:"Dự án", esporte:"Thể thao", noticias:"Tin tức", politica:"Chính trị", beleza:"Làm đẹp", musica:"Âm nhạc", cultura:"Văn hóa", comercio:"Thương mại", industria:"Công nghiệp", servicos:"Dịch vụ", outro:"KHÁC/GÌ?" }
};

/* ===== FUNÇÕES AUXILIARES ===== */
function tradOpcao(chave) {
  var lang = (typeof getLang === 'function') ? getLang() : (localStorage.getItem('l') || 'pt');
  var trad = OPCOES_TRAD || {};
  var t = trad[lang] || trad.pt || {};
  var fb = OPCOES_FALLBACK || {};
  return t[chave] || fb[chave] || chave;
}
function tradCard(chave){ var l=getLang(); var t=CARDS_TRAD[l]||CARDS_TRAD.pt; return t[chave]||chave; }
function tradMontar(chave){ var l=getLang(); var t=MONTAR_TRAD[l]||MONTAR_TRAD.pt; return t[chave]||chave; }
function tradEnergia(n){ var l=getLang(); var t=ENERGIA_TRAD[l]||ENERGIA_TRAD.pt; return t["e"+n]||"Energia "+n; }

/* ===== BÔNUS COLETIVO (Montar Sob Medida) — ordenado por preço crescente ===== */
window.BC_PRODUTOS = window.BC_PRODUTOS || [
  // --- Faixa R$ 8 (entrada) ---
  ["express", "Mapa Express", 8, "🔮"],
  ["vida", "Qual Vida/Ano", 8, "🔢"],
  ["ia", "Pesquisa IA de Nomes", 8, "🤖"],
  ["nome_pet", "Nome do Pet", 8, "🐾"],
  ["nickname", "Nickname Digital", 8, "💬"],
  ["nome_dominio", "Nome do Domínio", 8, "🌐"],
  ["nome_canal", "Nome do Canal", 8, "📺"],
  ["nome_equipe", "Nome da Equipe", 8, "👥"],
  ["nome_projeto", "Nome do Projeto", 8, "🚀"],
  ["nome_evento", "Nome do Evento", 8, "🎉"],
  // --- Faixa R$ 17 ---
  ["completo", "Mapa Completo", 17, "📘"],
  // --- Faixa R$ 26 ---
  ["urna", "Validação Nome de Urna", 26, "🗳️"],
  ["eleitoral", "Número Eleitoral", 26, "🔢"],
  ["imovel", "Número do Imóvel", 26, "🏠"],
  ["calendario", "Calendário Mensal Energético", 26, "📅"],
  // --- Faixa R$ 35 ---
  ["artistico", "Validação Nome Artístico", 35, "🎭"],
  ["bebe", "Planejamento Nome de Bebê", 35, "👶"],
  ["assinatura", "Validação de Assinaturas", 35, "✍️"],
  ["nome_ong", "Nome de ONG", 35, "🏛️"],
  // --- Faixa R$ 44 ---
  ["negocio", "Nome para Negócio/Produto", 44, "🏪"],
  ["casal", "Mapa do Casal", 44, "💞"],
  // --- Faixa R$ 98 ---
  ["familia", "Mapa Família Premium", 98, "🌟"],
  ["compatibilidade_equipes", "Compatibilidade de Equipes", 98, "🏢"],
  ];

function montarTabelaBC() {
  var lang = (typeof getLang === 'function') ? getLang() : 'pt';
  try {
    // Moeda
    var simb = (typeof SIMBOLO !== 'undefined' && SIMBOLO[lang]) ? SIMBOLO[lang]
             : ((typeof SIMB !== 'undefined' && SIMB[lang]) ? SIMB[lang]
             : ((typeof MOEDAS !== 'undefined' && MOEDAS[lang]) ? MOEDAS[lang] : 'R$'));
    // Base de preços
    var base = (typeof PRECO_VALORES !== 'undefined' && PRECO_VALORES[lang]) ? PRECO_VALORES[lang] : null;
    if (!base) return;
    // Traduções de nomes
    var t  = (PRODUTOS_TRAD && PRODUTOS_TRAD[lang]) ? PRODUTOS_TRAD[lang] : {};
    var tp = (PRODUTOS_TRAD && PRODUTOS_TRAD.pt) ? PRODUTOS_TRAD.pt : {};
    // Ordena por preço crescente
    var lista = (typeof BC_PRODUTOS !== 'undefined' ? BC_PRODUTOS : []).slice();
    lista.sort(function(a, b) {
      var pa = parseInt(a[2], 10) || 0;
      var pb = parseInt(b[2], 10) || 0;
      return pa - pb;
    });
    // 1) Cabeçalhos traduzidos nos 14 idiomas
    var rotulos = {
      pt:{s:'Serviço',p:'Preço',q:'Quantidade'},
      en:{s:'Service',p:'Price',q:'Quantity'},
      es:{s:'Servicio',p:'Precio',q:'Cantidad'},
      it:{s:'Servizio',p:'Prezzo',q:'Quantità'},
      fr:{s:'Service',p:'Prix',q:'Quantité'},
      de:{s:'Leistung',p:'Preis',q:'Menge'},
      ja:{s:'サービス',p:'価格',q:'数量'},
      zh:{s:'服务',p:'价格',q:'数量'},
      ru:{s:'Услуга',p:'Цена',q:'Кол-во'},
      id:{s:'Layanan',p:'Harga',q:'Jumlah'},
      tr:{s:'Hizmet',p:'Fiyat',q:'Adet'},
      vi:{s:'Dịch vụ',p:'Giá',q:'Số lượng'},
      he:{s:'שירות',p:'מחיר',q:'כמות'},
      ar:{s:'الخدمة',p:'السعر',q:'الكمية'}
    };
    var rt = rotulos[lang] || rotulos.pt;
    var thS = document.querySelector('th[data-i18n-bc="servico"]'); if (thS) thS.textContent = rt.s;
    var thP = document.querySelector('th[data-i18n-bc="preco"]');   if (thP) thP.textContent = rt.p;
    var thQ = document.querySelector('th[data-i18n-bc="qtd"]');     if (thQ) thQ.textContent = rt.q;
    // 2) Linhas montadas dinamicamente — DERIVADAS do BC_PRODUTOS
    var produtos = lista.map(function(p){ return p[0]; });
    var corpo = document.getElementById('bcTabelaCorpo');
    if (!corpo) return;
    corpo.innerHTML = '';
    var qtds = window.BC_QUANTIDADES || (window.BC_QUANTIDADES = {});
    produtos.forEach(function(prod) {
      var faixa = (PRODUTO_FAIXA && PRODUTO_FAIXA[prod] !== undefined) ? PRODUTO_FAIXA[prod] : null;
      if (faixa === null) return;
      var precoUnit = precoUnitarioBC(prod);
      var nome = t[prod] || tp[prod] || prod;
      var tr = document.createElement('tr');
      tr.innerHTML = '<td>' + nome + '</td>'
        + '<td>' + simb + ' ' + String(precoUnit).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + '</td>'
        + '<td><input type="number" min="0" value="' + (qtds[prod] || 0) + '" data-prod="' + prod + '" style="width:70px;padding:4px;border:1px solid #333;border-radius:4px;background:#111;color:#fff;text-align:center"></td>';
      var inp = tr.querySelector('input');
      inp.oninput = inp.onchange = function() {
        qtds[prod] = parseInt(inp.value, 10) || 0;
        atualizarResumoBC();
      };
      corpo.appendChild(tr);
    });
    // 3) Resumo no idioma/moeda ativos
    if (typeof atualizarResumoBC === 'function') atualizarResumoBC();
  } catch (e) {
    console.error('[A1ELOS] ERRO em montarTabelaBC:', e);
  }
}

/* ===== PRODUTO_UI — FONTE ÚNICA DE CONFIGURAÇÃO DE FORMULÁRIO ===== */
/* Uma configuração por produto. As três portas (card, lista IA, lista de
   energias) leem daqui. Mudar aqui muda nas três. */
window.PRODUTO_UI = window.PRODUTO_UI || {
  /* --- 7 produtos de nome (lista IA) --- */
  nome_pet:     { nomes:3, energia:5, sexo:true,  tipo:["cao","gato","passaro","reptil"] },
  nickname:     { nomes:3, energia:8, sexo:false, tipo:["gamer","profissional","criador","artista"] },
  nome_dominio: { nomes:3, energia:8, sexo:false, tipo:["loja","empresa","blog","portfolio"] },
  nome_canal:   { nomes:3, energia:8, sexo:false, tipo:["youtube","podcast","tiktok","twitch"] },
  nome_equipe:  { nomes:3, energia:8, sexo:false, tipo:["empresarial","projeto","esportiva","banda"] },
  nome_projeto: { nomes:3, energia:8, sexo:false, tipo:["pessoal","social","empresarial","cultural"] },
  nome_evento:  { nomes:3, energia:3, sexo:false, tipo:["show","congresso","festa","curso","palestra"] },
  /* --- produtos com seletor de energia --- */
  urna:        { nomes:3, energia:8, sexo:false, tipo:null },
  /* ELEITORAL PEDE NUMERO, NAO NOME (Antonio, 10/12). O rotulo, o
     placeholder e o teclado numerico vem de `numero:true`. O valor sai como
     numero_existente/2/3, que e o campo que o servidor e o PDF ja leem. */
  eleitoral:   { nomes:3, numero:true, energia:8, sexo:false, tipo:null },
  artistico:   { nomes:3, energia:2, sexo:false, tipo:null },
  bebe:        { nomes:3, energia:8, sexo:false, tipo:null },
  assinatura:  { nomes:3, energia:8, sexo:false, tipo:null },
  negocio:     { nomes:3, energia:8, sexo:false, tipo:null },
  nome_ong:    { nomes:3, energia:6, sexo:false, tipo:["ong","associacao","instituto","fundacao"] },
  imovel:      { nomes:1, energia:null, sexo:false, tipo:null },
  compatibilidade_equipes: { nomes:3, energia:8, sexo:false, tipo:null },
  /* --- produtos de cálculo: nome + data de nascimento --- */
  express:     { nomes:1, nasc:true, energia:null, sexo:false, tipo:null },
  completo:    { nomes:1, nasc:true, energia:null, sexo:false, tipo:null },
  calendario:  { nomes:0, energia:null, sexo:false, tipo:null },

  /* --- SEM data de nascimento: o nome entra na CALCULADORA (09/12) ---
     Vida/Ano pede só o nome: a data vem da calculadora, como no Express e no
     Completo. Antes o card abria um modal com data e o cliente pagava sem
     nunca chegar ao cálculo gratuito — era o fluxo errado. */
  vida:        { nomes:1, energia:null, sexo:false, tipo:null, viaCalc:true },

  /* --- PESSOAS: nome + data de nascimento + apelido, por pessoa ---
     Casal (2), Família (até 4) e Equipe (até 3). O modal antes montava só os
     nomes: não havia onde digitar a data nem o apelido, e o servidor recebia
     um produto de compatibilidade sem data — saía sem resultado.

     POR QUE APELIDO E DATA JUNTOS (Antonio, 09/12): são duas pesquisas na
     tabela Cissay. A primeira é o nome completo com a data — a energia da
     pessoa como ela aparece em documento. A segunda é o apelido com a MESMA
     data — a energia de como a equipe a chama no dia a dia. São energias
     distintas, e no Mapa do Casal isso já existia; nos outros dois, não. */
  casal:        { pessoas:2, minPessoas:2, apelido:true, energia:null, sexo:false, tipo:null },
  familia:      { pessoas:4, minPessoas:3, apelido:true, energia:null, sexo:false, tipo:null },
  compatibilidade_equipes: { pessoas:3, minPessoas:2, apelido:true, energia:8, sexo:false, tipo:null },
};
/* ===== RENDERIZADOR ÚNICO — as três portas desembocam aqui ===== */
window.abrirColeta = window.abrirColeta || function (produto, ctx) {
  ctx = ctx || {};
  var lang = (typeof getLang === 'function') ? getLang() : 'pt';
  var ui = window.PRODUTO_UI[produto];
  if (!ui) { console.warn('[coleta] produto sem PRODUTO_UI:', produto); return; }

  var t = (typeof translations !== 'undefined' && translations[lang]) ? translations[lang] : {};
  var titulo = (window.PRODUTOS_TRAD && window.PRODUTOS_TRAD[lang] && window.PRODUTOS_TRAD[lang][produto])
             || produto;

  /* energia: a que veio do contexto vence a ideal */
  var energiaSel = ctx.energia ? parseInt(ctx.energia, 10) : (ui.energia || 0);

  /* TEXTOS DO MODAL DE COLETA (10/12): estavam fixos em portugues e o
     cliente em ingles via "Preencha e escolha a energia desejada" e "Nome 1".
     Uma linha por idioma. */
  var rotColeta = {
    pt: { sub_pre:'Preencha e escolha a energia desejada', sub_ene:'Energia selecionada',
          nome:'Nome', opc:'(opcional)', tem:'Informe até', tem2:'nomes. A IA sugere 1 bônus com a energia escolhida.',
          energia:'Energia desejada (1-9):',
          temNum:'Informe até 3 números eleitorais para comparar. Deixe em branco os que ainda não tem.' },
    en: { sub_pre:'Fill in and choose the desired energy', sub_ene:'Selected energy',
          nome:'Name', opc:'(optional)', tem:'Enter up to', tem2:'names. The AI suggests one bonus with the chosen energy.',
          temNum:"Enter up to 3 electoral numbers to compare. Leave blank the ones you don't have yet.",
          energia:'Desired energy (1-9):' },
    es: { sub_pre:'Complete y elija la energía deseada', sub_ene:'Energía seleccionada',
          nome:'Nombre', opc:'(opcional)', tem:'Informe hasta', tem2:'nombres. La IA sugiere 1 bono con la energía elegida.',
          temNum:"Informe hasta 3 números electorales para comparar. Deje en blanco los que aún no tiene.",
          energia:'Energía deseada (1-9):' },
    it: { sub_pre:'Compila e scegli l\'energia desiderata', sub_ene:'Energia selezionata',
          nome:'Nome', opc:'(facoltativo)', tem:'Inserisci fino a', tem2:'nomi. L\'IA suggerisce 1 bonus con l\'energia scelta.',
          temNum:"Inserisci fino a 3 numeri elettorali da confrontare. Lascia vuoti quelli che non hai ancora.",
          energia:'Energia desiderata (1-9):' },
    fr: { sub_pre:'Remplissez et choisissez l\'énergie souhaitée', sub_ene:'Énergie sélectionnée',
          nome:'Nom', opc:'(facultatif)', tem:'Indiquez jusqu\'à', tem2:'noms. L\'IA propose 1 bonus avec l\'énergie choisie.',
          temNum:"Indiquez jusqu'à 3 numéros électoraux à comparer. Laissez vides ceux que vous n'avez pas encore.",
          energia:'Énergie souhaitée (1-9) :' },
    de: { sub_pre:'Ausfüllen und die gewünschte Energie wählen', sub_ene:'Gewählte Energie',
          nome:'Name', opc:'(optional)', tem:'Geben Sie bis zu', tem2:'Namen ein. Die KI schlägt 1 Bonus mit der gewählten Energie vor.',
          temNum:"Geben Sie bis zu 3 Wählernummern zum Vergleich ein. Lassen Sie die leer, die Sie noch nicht haben.",
          energia:'Gewünschte Energie (1-9):' },
    ja: { sub_pre:'入力して希望のエネルギーを選んでください', sub_ene:'選択したエネルギー',
          nome:'名前', opc:'（任意）', tem:'最大', tem2:'件の名前を入力してください。AIが選んだエネルギーのボーナスを1件提案します。',
          temNum:"比較する選挙番号を最大3つ入力してください。まだお持ちでないものは空欄にしてください。",
          energia:'希望のエネルギー（1-9）:' },
    zh: { sub_pre:'请填写并选择希望的能量', sub_ene:'已选能量',
          nome:'姓名', opc:'（可选）', tem:'最多填写', tem2:'个姓名。AI 会按所选能量推荐 1 个赠品。',
          temNum:"最多填写 3 个选举号码进行对比。还没有的请留空。",
          energia:'希望的能量（1-9）：' },
    ru: { sub_pre:'Заполните и выберите желаемую энергию', sub_ene:'Выбранная энергия',
          nome:'Имя', opc:'(необязательно)', tem:'Введите до', tem2:'имён. ИИ предложит 1 бонус с выбранной энергией.',
          temNum:"Введите до 3 избирательных номеров для сравнения. Оставьте пустыми те, которых у вас ещё нет.",
          energia:'Желаемая энергия (1–9):' },
    he: { sub_pre:'מלאו ובחרו את האנרגיה הרצויה', sub_ene:'אנרגיה נבחרת',
          nome:'שם', opc:'(רשות)', tem:'הזינו עד', tem2:'שמות. ה-AI מציע בונוס אחד עם האנרגיה שנבחרה.',
          temNum:"הזינו עד 3 מספרי בחירות להשוואה. השאירו ריק את אלה שאין לכם עדיין.",
          energia:'אנרגיה רצויה (1-9):' },
    ar: { sub_pre:'املأ واختر الطاقة المطلوبة', sub_ene:'الطاقة المختارة',
          nome:'الاسم', opc:'(اختياري)', tem:'أدخل حتى', tem2:'أسماء. يقترح الذكاء الاصطناعي مكافأة واحدة بالطاقة المختارة.',
          temNum:"أدخل حتى 3 أرقام انتخابية للمقارنة. اترك فارغًا ما ليس لديك بعد.",
          energia:'الطاقة المطلوبة (1-9):' },
    id: { sub_pre:'Isi dan pilih energi yang diinginkan', sub_ene:'Energi terpilih',
          nome:'Nama', opc:'(opsional)', tem:'Masukkan hingga', tem2:'nama. AI menyarankan 1 bonus dengan energi yang dipilih.',
          temNum:"Masukkan hingga 3 nomor pemilu untuk dibandingkan. Kosongkan yang belum Anda miliki.",
          energia:'Energi yang diinginkan (1-9):' },
    tr: { sub_pre:'Doldurun ve istediğiniz enerjiyi seçin', sub_ene:'Seçilen enerji',
          nome:'Ad', opc:'(isteğe bağlı)', tem:'En fazla', tem2:'ad girin. Yapay zeka seçilen enerjiyle 1 bonus önerir.',
          temNum:"Karşılaştırmak için en fazla 3 seçim numarası girin. Henüz sahip olmadıklarınızı boş bırakın.",
          energia:'İstenen enerji (1-9):' },
    vi: { sub_pre:'Điền và chọn năng lượng mong muốn', sub_ene:'Năng lượng đã chọn',
          nome:'Tên', opc:'(tùy chọn)', tem:'Nhập tối đa', tem2:'tên. AI gợi ý 1 quà tặng theo năng lượng đã chọn.',
          temNum:"Nhập tối đa 3 số bầu cử để so sánh. Để trống những số bạn chưa có.",
          energia:'Năng lượng mong muốn (1-9):' }
  };
  var RC = rotColeta[lang] || rotColeta.pt;
  /* Numero eleitoral (10/12): o campo nao pede nome. */
  var rotNumero = {
    pt:'Número eleitoral', en:'Electoral number', es:'Número electoral',
    it:'Numero elettorale', fr:'Numéro électoral', de:'Wählernummer',
    ja:'選挙番号', zh:'选举号码', ru:'Избирательный номер',
    he:'מספר בחירות', ar:'الرقم الانتخابي', id:'Nomor pemilu',
    tr:'Seçim numarası', vi:'Số bầu cử'
  };
  var RN = rotNumero[lang] || rotNumero.pt;

  var H = [];
  /* estilos inline pelo mesmo motivo do overlay: nao depender do style.css */
  H.push('<div class="modal-box" style="max-width:560px;background:#0f0f0f;'
       + 'border:1px solid #C9A94E;border-radius:16px;padding:28px;width:100%;'
       + 'max-height:85vh;overflow-y:auto;position:relative">');
  H.push('<h3 style="color:var(--gold);margin:0 0 4px">' + titulo + '</h3>');
  H.push('<p style="color:#888;font-size:.8rem;margin:0 0 16px">'
       + (ctx.origem === 'energia' ? RC.sub_ene + ' ' + energiaSel
          : RC.sub_pre) + '</p>');

  /* --- PESSOAS: nome + data + apelido por pessoa ---
     Este bloco tem de vir ANTES do de nomes, porque um produto é ou do tipo
     "nomes" ou do tipo "pessoas". */
  if (ui.pessoas) {
    var rotP = {
      pt: { titulo:'Pessoas', nome:'Nome completo', nasc:'Data de nascimento',
            apel:'Apelido (opcional)', dica:'O apelido é pesquisado com a mesma data e traz outra energia.' },
      en: { titulo:'People', nome:'Full name', nasc:'Date of birth',
            apel:'Nickname (optional)', dica:'The nickname uses the same date and gives another energy.' },
      es: { titulo:'Personas', nome:'Nombre completo', nasc:'Fecha de nacimiento',
            apel:'Apodo (opcional)', dica:'El apodo usa la misma fecha y aporta otra energía.' },
      it: { titulo:'Persone', nome:'Nome completo', nasc:'Data di nascita',
            apel:'Soprannome (opzionale)', dica:'Il soprannome usa la stessa data e porta un’altra energia.' },
      fr: { titulo:'Personnes', nome:'Nom complet', nasc:'Date de naissance',
            apel:'Surnom (facultatif)', dica:'Le surnom utilise la même date et apporte une autre énergie.' },
      de: { titulo:'Personen', nome:'Vollständiger Name', nasc:'Geburtsdatum',
            apel:'Spitzname (optional)', dica:'Der Spitzname nutzt dasselbe Datum und ergibt eine andere Energie.' },
      ja: { titulo:'人物', nome:'氏名', nasc:'生年月日',
            apel:'ニックネーム（任意）', dica:'ニックネームも同じ日付で計算し、別のエネルギーを示します。' },
      zh: { titulo:'人员', nome:'全名', nasc:'出生日期',
            apel:'昵称（可选）', dica:'昵称使用同一日期，给出另一种能量。' },
      ru: { titulo:'Люди', nome:'Полное имя', nasc:'Дата рождения',
            apel:'Прозвище (необязательно)', dica:'Прозвище считается по той же дате и даёт другую энергию.' },
      he: { titulo:'אנשים', nome:'שם מלא', nasc:'תאריך לידה',
            apel:'כינוי (רשות)', dica:'הכינוי מחושב באותו תאריך ונותן אנרגיה אחרת.' },
      ar: { titulo:'الأشخاص', nome:'الاسم الكامل', nasc:'تاريخ الميلاد',
            apel:'اللقب (اختياري)', dica:'يُحسب اللقب بالتاريخ نفسه ويعطي طاقة مختلفة.' },
      id: { titulo:'Orang', nome:'Nama lengkap', nasc:'Tanggal lahir',
            apel:'Nama panggilan (opsional)', dica:'Nama panggilan memakai tanggal yang sama dan memberi energi lain.' },
      tr: { titulo:'Kişiler', nome:'Tam ad', nasc:'Doğum tarihi',
            apel:'Takma ad (isteğe bağlı)', dica:'Takma ad aynı tarihle hesaplanır ve başka bir enerji verir.' },
      vi: { titulo:'Người', nome:'Họ tên đầy đủ', nasc:'Ngày sinh',
            apel:'Biệt danh (tùy chọn)', dica:'Biệt danh dùng cùng ngày sinh và cho một năng lượng khác.' }
    };
    var R = rotP[lang] || rotP.pt;
    H.push('<p style="color:#ccc;font-size:.85rem;margin:0 0 8px">' + R.titulo + ':</p>');
    for (var pi = 1; pi <= ui.pessoas; pi++) {
      var obrig = pi === 1 ? '' : ' (opcional)';
      H.push('<div style="border:1px solid #2a2a2a;border-radius:8px;padding:10px;margin-bottom:10px">');
      H.push('<input id="pesNome' + pi + '" type="text" '
           + 'placeholder="' + R.nome + ' ' + pi + obrig + '" '
           + 'style="width:100%;padding:9px;background:#111;color:#fff;border:1px solid #333;border-radius:6px">');
      H.push('<div style="display:flex;gap:8px;margin-top:8px">');
      H.push('<input id="pesNasc' + pi + '" type="text" inputmode="numeric" maxlength="10" '
           + 'placeholder="DD/MM/AAAA" data-mask-data="1" '
           + 'style="flex:1;padding:9px;background:#111;color:#fff;border:1px solid #333;border-radius:6px">');
      if (ui.apelido) {
        H.push('<input id="pesApel' + pi + '" type="text" '
             + 'placeholder="' + R.apel + '" '
             + 'style="flex:1;padding:9px;background:#111;color:#fff;border:1px solid #333;border-radius:6px">');
      }
      H.push('</div>');
      H.push('<p style="color:#666;font-size:.68rem;margin:6px 0 0">'
           + (pi === 1 ? R.dica : '') + '</p>');
      H.push('</div>');
    }
  }

  /* --- campos de nome --- */
  if (ui.nomes > 0) {
    var labelNome = (window.DADO_LABEL && window.DADO_LABEL[lang] && window.DADO_LABEL[lang][produto])
                 || (window.DADO_LABEL && window.DADO_LABEL.pt && window.DADO_LABEL.pt[produto])
                 || t.calc_nome
                 || 'Nome';
    if (ui.numero) {
      H.push('<p style="color:#ccc;font-size:.85rem;margin:0 0 6px">' + RN + ':</p>');
      for (var n1 = 1; n1 <= ui.nomes; n1++) {
        H.push('<input id="coletaNome' + n1 + '" class="modal-input" type="text" '
             + 'inputmode="numeric" pattern="[0-9]*" maxlength="7" autocomplete="off" '
             + 'placeholder="' + RN + ' ' + n1 + (n1 > 1 ? ' ' + RC.opc : '') + '" '
             + 'style="margin-top:6px;width:100%;padding:10px;background:#111;color:#fff;'
             + 'border:1px solid #333;border-radius:6px">');
      }
      if (ui.nomes > 1) {
        H.push('<p style="color:#777;font-size:.72rem;margin:8px 0 0">'
             + RC.temNum + '</p>');
      }
    } else {
      H.push('<p style="color:#ccc;font-size:.85rem;margin:0 0 6px">' + labelNome + ':</p>');
      for (var i = 1; i <= ui.nomes; i++) {
        H.push('<input id="coletaNome' + i + '" class="modal-input" type="text" '
             + 'placeholder="' + RC.nome + ' ' + i + (i > 1 ? ' ' + RC.opc : '') + '" '
             + 'style="margin-top:6px;width:100%;padding:10px;background:#111;color:#fff;'
             + 'border:1px solid #333;border-radius:6px">');
      }
      if (ui.nomes > 1) {
        H.push('<p style="color:#777;font-size:.72rem;margin:8px 0 0">'
             + RC.tem + ' ' + ui.nomes + ' ' + RC.tem2 + '</p>');
      }
    }
  }
  /* --- data de nascimento (produtos de cálculo) --- */
  if (ui.nasc) {
    var rotNasc = { pt:'Data de nascimento', en:'Date of birth', es:'Fecha de nacimiento',
                    it:'Data di nascita', fr:'Date de naissance', de:'Geburtsdatum',
                    ja:'生年月日', zh:'出生日期', ru:'Дата рождения', id:'Tanggal lahir',
                    tr:'Doğum tarihi', vi:'Ngày sinh', he:'תאריך לידה', ar:'تاريخ الميلاد' };
    H.push('<p style="color:#ccc;font-size:.85rem;margin:16px 0 6px">'
         + (rotNasc[lang] || rotNasc.pt) + ':</p>');
    /* type="text" com mascara, igual a calculadora principal. O type="date"
       nativo aceita SO o formato ISO: quem digitava 15/03/1985 via o campo
       apagar tudo e concluia que "nao se consegue escrever nada". */
    H.push('<input id="coletaNasc" class="modal-input" type="text" '
         + 'inputmode="numeric" maxlength="10" placeholder="DD/MM/AAAA" '
         + 'autocomplete="bday" '
         + 'style="width:100%;padding:10px;background:#111;color:#fff;'
         + 'border:1px solid #333;border-radius:6px">');
  }
  /* --- seletor de energia --- */
  if (ui.energia !== null && ui.energia !== undefined) {
    /* SO 1 a 9 (Antonio, 09/12): as mestras sao resultado da leitura, nao
       escolha do cliente. */
    H.push('<p style="color:#ccc;font-size:.85rem;margin:16px 0 6px">' + RC.energia + '</p>');
    H.push('<div id="coletaEnergia" class="energia-selector" data-energia="' + energiaSel + '" '
         + 'style="display:flex;flex-wrap:wrap;gap:8px">');
    for (var n = 1; n <= 9; n++) {
      var marcada = (n === energiaSel) ? ' selecionada ideal' : '';
      var nomeE = (window.ENERGIA_TITULOS && window.ENERGIA_TITULOS[lang]
                   && window.ENERGIA_TITULOS[lang][String(n)]) || String(n);
      H.push('<button type="button" class="energia-btn' + marcada + '" data-energia="' + n + '" '
           + 'title="' + nomeE + '">' + n + '</button>');
    }
    H.push('</div>');
  }

  /* --- tipo --- */
  if (ui.tipo && ui.tipo.length) {
    var labelTipo = (window.CONF_COLETA && window.CONF_COLETA[produto]
                     && window.CONF_COLETA[produto].labelTipo && t[window.CONF_COLETA[produto].labelTipo])
                 || 'Tipo';
    H.push('<p style="color:#ccc;font-size:.85rem;margin:16px 0 6px">' + labelTipo + ':</p>');
    H.push('<div id="coletaTipo" style="display:flex;flex-wrap:wrap;gap:8px">');
    for (var k = 0; k < ui.tipo.length; k++) {
      var ch = ui.tipo[k];
      var rot = (typeof tradOpcao === 'function') ? tradOpcao(ch) : ch;
      H.push('<button type="button" class="btn btn-outline coleta-tipo" data-tipo="' + ch + '">'
           + rot + '</button>');
    }
    H.push('</div>');
  }

  /* --- sexo --- */
  if (ui.sexo) {
    var rotSexo = { pt:'Sexo', en:'Sex', es:'Sexo', it:'Sesso', fr:'Sexe', de:'Geschlecht',
                    ja:'性別', zh:'性别', ru:'Пол', he:'מין', ar:'الجنس', id:'Jenis Kelamin',
                    tr:'Cinsiyet', vi:'Giới tính' };
    var rotF = { pt:'Fêmea', en:'Female', es:'Hembra', it:'Femmina', fr:'Femelle', de:'Weibchen',
                 ja:'メス', zh:'雌', ru:'Самка', he:'נקבה', ar:'أنثى', id:'Betina', tr:'Dişi', vi:'Cái' };
    var rotM = { pt:'Macho', en:'Male', es:'Macho', it:'Maschio', fr:'Mâle', de:'Männchen',
                 ja:'オス', zh:'雄', ru:'Самец', he:'זכר', ar:'ذكر', id:'Jantan', tr:'Erkek', vi:'Đực' };
    H.push('<p style="color:#ccc;font-size:.85rem;margin:16px 0 6px">'
         + (rotSexo[lang] || rotSexo.pt) + ':</p>');
    H.push('<div id="coletaSexo" style="display:flex;gap:8px">');
    H.push('<button type="button" class="btn btn-outline coleta-sexo selecionada" data-sexo="femea">'
         + (rotF[lang] || rotF.pt) + '</button>');
    H.push('<button type="button" class="btn btn-outline coleta-sexo" data-sexo="macho">'
         + (rotM[lang] || rotM.pt) + '</button>');
    H.push('</div>');
  }

  H.push('<div class="modal-actions" style="margin-top:22px;display:flex;gap:10px">');
  H.push('<button type="button" id="coletaOk" class="btn" style="flex:1">'
       + (t.confirmar || 'Confirmar') + '</button>');
  H.push('<button type="button" id="coletaCancel" class="btn btn-outline" style="flex:1">'
       + (t.cancelar || 'Cancelar') + '</button>');
  H.push('</div></div>');

  /* --- injeta no overlay único --- */
  var ov = document.getElementById('coletaModal');
  if (!ov) {
    ov = document.createElement('div');
    ov.id = 'coletaModal';
    ov.className = 'modal-overlay';
    document.body.appendChild(ov);
    ov.addEventListener('click', function (e) { if (e.target === ov) fecharColeta(); });
  }
  /* O modal depende das classes .modal-overlay do style.css. Quando a folha
     nao carrega (cache, CDN, bloqueio), o overlay cai no fluxo do documento e
     abre a milhares de pixels abaixo — o cliente clica e "nada acontece".
     Estes estilos vao INLINE porque nao podem depender de CSS externo. */
  ov.style.position = 'fixed';
  ov.style.top = '0';
  ov.style.left = '0';
  ov.style.right = '0';
  ov.style.bottom = '0';
  ov.style.zIndex = '99999';
  ov.style.alignItems = 'center';
  ov.style.justifyContent = 'center';
  ov.style.background = 'rgba(0,0,0,.85)';
  ov.style.padding = '16px';
  ov.style.overflowY = 'auto';
  ov.innerHTML = H.join('');

  /* --- estado local --- */
  window._coleta = { produto: produto, lang: lang, tipo: '',
                     sexo: ui.sexo ? 'femea' : '',
                     energia: energiaSel || '' };
   
  /* --- eventos --- */
  var boxE = document.getElementById('coletaEnergia');
  if (boxE) {
    boxE.addEventListener('click', function (e) {
      var b = e.target.closest('.energia-btn');
      if (!b) return;
      boxE.querySelectorAll('.energia-btn').forEach(function (x) { x.classList.remove('selecionada'); });
      b.classList.add('selecionada');
      boxE.dataset.energia = b.dataset.energia;
      if (window._coleta) window._coleta.energia = b.dataset.energia;
    });
  }
  var boxT = document.getElementById('coletaTipo');
  if (boxT) {
    boxT.addEventListener('click', function (e) {
      var b = e.target.closest('.coleta-tipo');
      if (!b) return;
      boxT.querySelectorAll('.coleta-tipo').forEach(function (x) { x.classList.remove('selecionada'); });
      b.classList.add('selecionada');
      window._coleta.tipo = b.dataset.tipo;
    });
  }
  var boxS = document.getElementById('coletaSexo');
  if (boxS) {
    boxS.addEventListener('click', function (e) {
      var b = e.target.closest('.coleta-sexo');
      if (!b) return;
      boxS.querySelectorAll('.coleta-sexo').forEach(function (x) { x.classList.remove('selecionada'); });
      b.classList.add('selecionada');
      window._coleta.sexo = b.dataset.sexo;
    });
  }
  document.getElementById('coletaCancel').onclick = fecharColeta;
  document.getElementById('coletaOk').onclick = function () { enviarColeta(produto); };

  ov.style.display = 'flex';
  ov.style.position = 'fixed';
  ov.classList.add('active');
  /* Os campos nascem por innerHTML: o listener de máscara do app.js só roda
     no DOMContentLoaded, então aqui é preciso religar. Sem isto o cliente
     digitava 05081966 e via o número sem barras — "os separadores
     desapareceram do site" (Antonio, 09/12). */
  if (typeof ligarMascarasData === 'function') { try { ligarMascarasData(ov); } catch (e) {} }
  var primeiro = document.getElementById('pesNome1') || document.getElementById('coletaNome1');
  if (primeiro) primeiro.focus();
};

window.fecharColeta = window.fecharColeta || function () {
  var ov = document.getElementById('coletaModal');
  if (ov) { ov.classList.remove('active'); ov.style.display = 'none'; }
};

/* ===== ENVIO ÚNICO — monta a URL do checkout ===== */
window.enviarColeta = window.enviarColeta || function (produto) {
  var c = window._coleta || {};
  var lang = c.lang || 'pt';
  var ui = window.PRODUTO_UI[produto] || {};
  var qs = 'lang=' + encodeURIComponent(lang) + '&produto=' + encodeURIComponent(produto);

  /* nomes → dado, dado2, dado3 */
  var nomes = [];
  /* PESSOAS (casal, família, equipe): nome + data + apelido por pessoa.
     O servidor espera dado=nome1|nome2 e detalhe=data1;apelido1|data2;apelido2 —
     o MESMO formato que o Mapa do Casal já usava e funcionava. Antes este
     caminho não existia no modal: o produto de compatibilidade ia sem data
     e o PDF saía sem resultado. */
  var _detalhe = [];
  if (ui.pessoas) {
    for (var p = 1; p <= ui.pessoas; p++) {
      var eN = document.getElementById('pesNome' + p);
      var eD = document.getElementById('pesNasc' + p);
      var eA = document.getElementById('pesApel' + p);
      var vN = eN ? String(eN.value || '').trim() : '';
      var vD = eD ? String(eD.value || '').trim() : '';
      var vA = eA ? String(eA.value || '').trim().replace(/[;|]/g, '') : '';
      if (!vN && !vD) continue;              /* pessoa em branco: ignora */
      if (!vN || !vD) {                       /* pessoa pela metade: avisa */
        alert((translations[lang] && translations[lang].preencha_dados)
              || 'Preencha nome e data de nascimento de cada pessoa.');
        return;
      }
      var iso = (typeof converterData === 'function') ? converterData(vD) : vD;
      if (!iso) {
        alert((translations[lang] && translations[lang].preencha_dados)
              || 'Data de nascimento inválida. Use DD/MM/AAAA.');
        return;
      }
      nomes.push(vN);
      _detalhe.push(vA ? (iso + ';' + vA) : iso);
    }
    if (nomes.length < (ui.minPessoas || 2)) {
      alert((translations[lang] && translations[lang].preencha_dados)
            || 'Informe pelo menos ' + (ui.minPessoas || 2) + ' pessoas com nome e data.');
      return;
    }
  } else {
    for (var i = 1; i <= (ui.nomes || 0); i++) {
      var el = document.getElementById('coletaNome' + i);
      var v = el ? String(el.value || '').trim() : '';
      if (v) nomes.push(v);
    }
  }
  if ((ui.nomes || 0) > 0 && !nomes.length) {
    alert((translations[lang] && translations[lang].preencha_dado) || 'Preencha o dado solicitado.');
    return;
  }
  /* data de nascimento: obrigatória quando o produto pede */
  if (ui.nasc && !ui.pessoas) {
    var _elN = document.getElementById('coletaNasc');
    if (!_elN || !String(_elN.value || '').trim()) {
      alert((translations[lang] && translations[lang].preencha_dados) || 'Preencha nome e data de nascimento primeiro.');
      return;
    }
  }
  /* nome_ong usa outro vocabulario no servidor: nome1/nome2/nome3 + natureza.
     Sem este mapa o PDF saia sem o nome (o servidor lia nome1 e recebia dado). */
  if (produto === 'nome_ong') {
    if (nomes[0]) qs += '&nome1=' + encodeURIComponent(nomes[0]);
    if (nomes[1]) qs += '&nome2=' + encodeURIComponent(nomes[1]);
    if (nomes[2]) qs += '&nome3=' + encodeURIComponent(nomes[2]);
    if (c.tipo) qs += '&natureza=' + encodeURIComponent(c.tipo);
    qs += '&escopo=nacional';
  } else {
    if (nomes[0]) qs += '&dado=' + encodeURIComponent(nomes[0]);
    if (nomes[1]) qs += '&dado2=' + encodeURIComponent(nomes[1]);
    if (nomes[2]) qs += '&dado3=' + encodeURIComponent(nomes[2]);
  }
  if (nomes[0]) qs += '&nome=' + encodeURIComponent(nomes[0]);
  /* detalhe = data;apelido por pessoa — o formato que o servidor lê */
  if (_detalhe && _detalhe.length) {
    qs += '&detalhe=' + encodeURIComponent(_detalhe.join('|'));
    qs += '&nascimento=' + encodeURIComponent(_detalhe[0].split(';')[0]);
  }
  var _nascV = (ui.pessoas ? null : document.getElementById('coletaNasc'));
  if (_nascV && String(_nascV.value || '').trim()) {
    /* o campo agora recebe dd/mm/aaaa (mascara); o servidor le ISO.
       converterData ja faz essa troca e devolve "" se o formato estiver errado. */
    var _nascTxt = String(_nascV.value).trim();
    var _nascConv = (typeof converterData === 'function') ? converterData(_nascTxt) : _nascTxt;
    qs += '&nascimento=' + encodeURIComponent(_nascConv || _nascTxt);
  }

  /* energia — o estado (_coleta) manda; o DOM é só reserva */
  var selE = document.querySelector('#coletaEnergia .energia-btn.selecionada:not(.ideal)');
  var boxE = document.getElementById('coletaEnergia');
  var energiaFinal =
        (c.energia !== undefined && c.energia !== null && c.energia !== '') ? c.energia
      : (selE && selE.getAttribute('data-energia')) ? selE.getAttribute('data-energia')
      : (boxE && boxE.getAttribute('data-energia')) ? boxE.getAttribute('data-energia')
      : (ui.energia || '');
  if (energiaFinal !== '' && energiaFinal !== null && energiaFinal !== undefined) {
    qs += '&energia=' + encodeURIComponent(energiaFinal);
  }
   
  /* tipo: nome_ong ja mandou como natureza acima */
  if (c.tipo && produto !== 'nome_ong') qs += '&tipo=' + encodeURIComponent(c.tipo);

  /* sexo */
  if (c.sexo) qs += '&sexo=' + encodeURIComponent(c.sexo);

  fecharColeta();
  /* Bônus resgatado: gera o produto sem passar pelo pagamento. */
  if (window._bonusLiberado === produto) {
    qs += '&bonus=' + encodeURIComponent(window._bonusCodigo || '');
    window.location.href = '/bonus/gerar?' + qs;
    return;
  }
  window.location.href = '/criar-checkout?' + qs;
};

/* ===== MENU DE ENERGIAS ===== */
window.ENERGIA_PRODUTOS = window.ENERGIA_PRODUTOS || [["ia","🤖"],["nome_pet","🐾"],["nickname","🎮"],["nome_dominio","🌐"],["nome_canal","🎥"],["nome_equipe","🧭"],["nome_ong","🏛️"],["nome_projeto","📋"],["nome_evento","🎪"],["bebe","👶"],["assinatura","✍️"],["imovel","🏠"],["negocio","💼"],["compatibilidade_equipes","🏢"]];
function pesquisarEnergia(n) {
  abrirMenuEnergia(n, getLang());
}
function fecharMenuEnergia() {
  var o = document.getElementById("menuEnergia");
  if (o) { o.classList.remove("active"); o.style.display = "none"; }
}
function abrirMenuEnergia(n, lang) {
  var t = translations[lang] || translations.pt;
  var titulo = (ENERGIA_TITULOS[lang] && ENERGIA_TITULOS[lang][String(n)]) ? ENERGIA_TITULOS[lang][String(n)] : ("Energia " + n);
  var overlay = document.getElementById("menuEnergia");
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.id = "menuEnergia";
    overlay.className = "modal-overlay";
    overlay.innerHTML = '<div class="modal-box">'
      + '<h3 id="menuEnergiaTitulo"></h3>'
      + '<p id="menuEnergiaSub"></p>'
      + '<div id="menuEnergiaLista" class="modal-grid"></div>'
      + '<div class="modal-actions"><button id="menuEnergiaFechar" class="btn btn-outline">' + (t.fechar || "Fechar") + '</button></div>'
      + '</div>';
    document.body.appendChild(overlay);
    overlay.addEventListener("click", function(e){ if (e.target === overlay) fecharMenuEnergia(); });
    document.getElementById("menuEnergiaFechar").onclick = fecharMenuEnergia;
  }
  document.getElementById("menuEnergiaTitulo").textContent = (t.energia_label || "Energia") + " " + n + " — " + titulo;
  document.getElementById("menuEnergiaSub").textContent = t.energia_escolha || "Escolha um produto para pesquisar com esta energia:";
  var lista = document.getElementById("menuEnergiaLista");
  lista.innerHTML = "";
  ENERGIA_PRODUTOS.forEach(function(p) {
    var prod = p[0], icone = p[1];
    var nome = (PRODUTOS_TRAD[lang] && PRODUTOS_TRAD[lang][prod]) ? PRODUTOS_TRAD[lang][prod] : prod;
    var b = document.createElement("button");
    b.className = "btn btn-full";
    b.innerHTML = icone + " " + nome;
    b.onclick = function(){
      fecharMenuEnergia();
      var t2 = translations[lang] || translations.pt;
      if (prod === "express" || prod === "completo" || prod === "ia") {
        var nome = (document.getElementById("calcNome") ? document.getElementById("calcNome").value : "").trim();
        var nasc = (document.getElementById("calcNasc") ? document.getElementById("calcNasc").value : "").trim();
        if (!nome || !nasc) {
          alert(t2.preencha_dados || "Preencha nome e data de nascimento primeiro.");
          var sec = document.getElementById("calculadora") || document.getElementById("calcSection");
          if (sec) sec.scrollIntoView({ behavior: "smooth" });
          return;
        }
        location.href = "/criar-checkout?lang=" + lang + "&produto=" + prod
          + "&nome=" + encodeURIComponent(nome) + "&nascimento=" + encodeURIComponent(nasc)
          + "&energia=" + n;
        return;
      }
      _energiaPresel = n;
      if (typeof pesquisar === "function") { pesquisar(prod); } else { if (typeof comprar === "function") comprar(prod); }
    };
    lista.appendChild(b);
  });
  overlay.style.display = "flex";
  overlay.classList.add("active");
}

/* ===== SELETOR DE ENERGIA ===== */
function fecharSeletorEnergia() {
  var o = document.getElementById("modalEnergiaSel");
  if (o) o.classList.remove("active");
}
function abrirSeletorEnergia(produto, lang) {
  var t = translations[lang] || translations.pt;
  var titulo = (PRODUTOS_TRAD[lang] && PRODUTOS_TRAD[lang][produto]) ? PRODUTOS_TRAD[lang][produto] : produto;
  var overlay = document.getElementById("modalEnergiaSel");
  if (!overlay) {
    overlay = document.createElement("div");
    overlay.id = "modalEnergiaSel";
    overlay.className = "modal-overlay";
    overlay.innerHTML = '<div class="modal-box">'
      + '<h3 id="modalEnergiaSelTitulo" style="color:var(--gold)"></h3>'
      + '<p style="color:#ccc;font-size:.9rem">' + (t.energia_escolha || "Escolha a energia para pesquisar:") + '</p>'
      + '<div id="modalEnergiaSelLista" class="modal-grid"></div>'
      + '<div class="modal-actions"><button id="modalEnergiaSelFechar" class="btn btn-outline">' + (t.fechar || "Fechar") + '</button></div>'
      + '</div>';
    document.body.appendChild(overlay);
    overlay.addEventListener("click", function(e){ if (e.target === overlay) fecharSeletorEnergia(); });
    document.getElementById("modalEnergiaSelFechar").onclick = fecharSeletorEnergia;
  }
  document.getElementById("modalEnergiaSelTitulo").textContent = titulo;
  var lista = document.getElementById("modalEnergiaSelLista");
  lista.innerHTML = "";
  var _T = window.ENERGIA_TITULOS || {};
  var titulos = _T[lang] || _T["pt"] || {};
  var _D = window.ENERGIAS_DESC || {};
  var descs = _D[lang] || _D["pt"] || {};
  for (var i = 1; i <= 9; i++) {
    var nomeE = titulos[String(i)] || ("Energia " + i);
    var b = document.createElement("button");
    b.className = "btn btn-full";
    b.textContent = i + " - " + nomeE;
    b.onclick = function(){ fecharSeletorEnergia(); if (typeof irParaCompra === "function") irParaCompra(produto, lang, this.textContent.split(" - ")[0]); };
    lista.appendChild(b);
  }
  overlay.classList.add("active");
}

/* ===== PASSOS DO MODAL (círculos de energia — padrão antigo) ===== */
var ENERGIA_IDEAL = {
  urna: 8,
  eleitoral: 8,
  artistico: 2,
  nome_ong: 6,
  ia: 8,
  bebe: 8,
  negocio: 8,
  assinatura: 8,
  nome_pet: 5,
  nickname: 8,
  nome_dominio: 8,
  nome_canal: 8,
  nome_equipe: 8,
  nome_projeto: 8,
  nome_evento: 3,
  compatibilidade_equipes: 8 
};

function montarPassoEnergia(produto, lang) {
  var t = translations[lang] || translations.pt;
  document.getElementById("modalPassoTipo").style.display = "none";
  document.getElementById("modalPassoEnergia").style.display = "block";
  document.getElementById("modalPassoNome").style.display = "none";
  document.getElementById("modalEnergiaLabel").textContent = (t.energia_label || "Energia") + " (1-9):";
  var box = document.getElementById("modalEnergiaOpcoes");
  box.className = "energia-selector";   // fileira de círculos
  box.innerHTML = "";
  var ideal = ENERGIA_IDEAL[produto] || 0;
  var preEscolhida = (_modalDado && _modalDado.energia) ? parseInt(_modalDado.energia, 10) : 0;
  for (var i = 1; i <= 9; i++) {
    (function(n){
      var _T2 = window.ENERGIA_TITULOS || {};
      var _nomes = _T2[lang] || _T2["pt"] || {};
      var nomeE = _nomes[String(n)] || String(n);
      var b = document.createElement("button");
      b.type = "button";
      var marcado = (preEscolhida > 0) ? (n === preEscolhida) : (n === ideal);
      b.className = "energia-btn" + (n === ideal ? " ideal" : "") + (marcado ? " selecionada" : "");
      b.textContent = String(n);
      b.title = nomeE;
      b.onclick = function(){ if (_modalDado) _modalDado.energia = n; montarPassoNome(produto, lang); };
      _energiaPresel = null;
      box.appendChild(b);
    })(i);
  }
}
function montarPassoNome(produto, lang) {
  var t = translations[lang] || translations.pt;
  document.getElementById("modalPassoTipo").style.display = "none";
  document.getElementById("modalPassoEnergia").style.display = "none";
  document.getElementById("modalPassoNome").style.display = "block";
  var label = (DADO_LABEL[lang] && DADO_LABEL[lang][produto]) ? DADO_LABEL[lang][produto] : DADO_LABEL.pt[produto];
  document.getElementById("modalNomeLabel").textContent = label + ":";
  document.getElementById("modalDadoInput").value = "";
  document.getElementById("modalDadoInput").focus();
}

/* ===== CONFIRMAR BÔNUS COLETIVO ===== */
function confirmarBC() {
  var qtdTotal = 0;
  for (var id in window.BC_QUANTIDADES) { qtdTotal += parseInt(window.BC_QUANTIDADES[id], 10) || 0; }
  if (bcSobConsulta(qtdTotal)) {
    aplicarEstadoBC(qtdTotal);
    var av = document.getElementById('bcAvisoConsulta');
    if (av) av.style.display = 'block';
    return;  // NÃO abre pagamento — vai para negociação
  }
  var lang = getLang();
  var itens = [];
  for (var id in window.BC_QUANTIDADES) {
    if (window.BC_QUANTIDADES[id] > 0) {
      var prod = window.BC_PRODUTOS.find(function(p) { return p[0] === id; });
      if (prod) itens.push({ id: id, nome: prod[1], preco: precoUnitarioBC(id), qtd: window.BC_QUANTIDADES[id] });
    }
  }
  var t = translations[getLang()] || translations.pt;
  if (itens.length === 0) { alert(t.alert_bc_vazio || "Selecione pelo menos 1 serviço."); return; }
  var bruto = itens.reduce(function(a, i) { return a + i.preco * i.qtd; }, 0);
  var qtdTotal = itens.reduce(function(a, i) { return a + i.qtd; }, 0);
  var pct = (typeof descontoBC === "function") ? descontoBC(qtdTotal) : 0;
  var final = bruto - Math.round(bruto * pct / 100);
  var simbolo = (typeof SIMBOLO !== 'undefined' && SIMBOLO[lang]) ? SIMBOLO[lang]
            : ((typeof SIMB !== 'undefined' && SIMB[lang]) ? SIMB[lang] : 'R$');
  var linhas = itens.map(function(i) {
    return (t.bc_linha || "{nome}: {qtd}x {simbolo} {preco} = {simbolo} {total}")
      .replace('{nome}', i.nome).replace('{qtd}', i.qtd).replace('{simbolo}', simbolo)
      .replace('{preco}', i.preco).replace('{total}', (i.qtd * i.preco));
  }).join("\n");
  var msg = (t.bc_resumo_titulo || "RESUMO DO PEDIDO") + "\n\n" + linhas + "\n\n"
    + (t.bc_total || "Total bruto:") + " " + simbolo + " " + bruto + "\n"
    + (t.bc_discount || "Desconto aplicado:") + " (" + pct + "%): " + simbolo + " " + Math.round(bruto * pct / 100) + "\n"
    + (t.bc_final || "Total final:") + " " + simbolo + " " + final + "\n\n"
    + (t.bc_confirmar_pag || "Confirmar e ir para pagamento?");
  if (!confirm(msg)) return;
  window.location.href = '/criar-checkout?lang=' + getLang() + '&produto=coletivo&qtd=' + qtdTotal + '&total=' + final + '&itens=' + encodeURIComponent(JSON.stringify(itens));
}

function ordenarTabelaBC() {
  var mapa = {};
  if (typeof BC_PRODUTOS !== 'undefined') {
    BC_PRODUTOS.forEach(function(p) { if (p && p[0]) mapa[p[0]] = parseInt(p[2], 10) || 0; });
  }
  var corpo = document.getElementById('bcTabelaCorpo');
  if (!corpo) return;
  var trs = Array.prototype.slice.call(corpo.querySelectorAll('tr[data-prod]'));
  trs.sort(function(x, y) {
    var px = mapa[x.getAttribute('data-prod')] !== undefined ? mapa[x.getAttribute('data-prod')] : 999;
    var py = mapa[y.getAttribute('data-prod')] !== undefined ? mapa[y.getAttribute('data-prod')] : 999;
    return px - py;
  });
  trs.forEach(function(tr) { corpo.appendChild(tr); });
}

/* ===== TRADUZIR TUDO ===== */
function traduzirTudo() {
  if (window._traduzindo) return;
  window._traduzindo = true;
  try {
    var lang = getLang();
    var t = translations[lang] || translations.pt;
    /* DEFEITO CORRIGIDO (08/12): o loop abaixo so lia `translations`. Os
       titulos das secoes (p_vida, p_ia, p_imovel, p_calendario, p_familia...)
       moram em window.PRODUTOS_TRAD, nao em translations — entao o <h2> das
       secoes ficava em PORTUGUES nos 13 idiomas, mesmo com o card logo abaixo
       traduzido. Agora ha um resolvedor unico que consulta os dois. */
    function _txt(k) {
      if (t[k]) return t[k];
      var d = window.PRODUTOS_TRAD && window.PRODUTOS_TRAD[lang];
      if (d && d[k]) return d[k];
      // Os titulos das secoes usam a chave p_vida, p_ia, p_imovel... mas o
      // dicionario guarda o mesmo titulo SEM o prefixo (vida, ia, imovel...).
      // Eram 16 titulos que ficavam em portugues em todos os idiomas.
      if (d && k.indexOf('p_') === 0 && d[k.slice(2)]) return d[k.slice(2)];
      var e2 = window.EXTRA_TRAD2 && window.EXTRA_TRAD2[lang];
      if (e2 && e2[k]) return e2[k];
      return null;
    }
    document.querySelectorAll('[data-i18n]').forEach(function(el) {
      var k = el.getAttribute('data-i18n');
      var v = _txt(k);
      if (v) el.innerText = v;
    });
    if (typeof atualizarMesesData === "function") atualizarMesesData();
    if (typeof montarTabelaBC === "function") montarTabelaBC();
    if (typeof montarEnergias === "function") montarEnergias();

    if (typeof renderizarNumeros === 'function' && typeof ultimosNumeros !== 'undefined' && ultimosNumeros && ultimosNumeros.length) {
      renderizarNumeros();
    }
    document.querySelectorAll('[data-i18n-ph]').forEach(function(el) {
      var k = el.getAttribute('data-i18n-ph');
      var v = _txt(k);
      if (v) el.placeholder = v;
    });
    document.querySelectorAll('.product-card[data-prod]').forEach(function(card) {
      var prod = card.getAttribute('data-prod');
      var nome = card.querySelector('.prod-nome');
      if (nome && window.PRODUTOS_TRAD[lang] && window.PRODUTOS_TRAD[lang][prod]) nome.innerText = window.PRODUTOS_TRAD[lang][prod];
      var preco = card.querySelector('.prod-preco');
      if (preco && window.PRECO_DISPLAY && window.PRECO_DISPLAY[lang] && window.PRODUTO_FAIXA[prod] !== undefined) {
        preco.innerText = window.PRECO_DISPLAY[lang][window.PRODUTO_FAIXA[prod]];
      }
      var feats = window.FEAT_TRAD[lang] && window.FEAT_TRAD[lang][prod];
      if (feats) card.querySelectorAll('.features li').forEach(function(li, i) {
        if (feats[i]) li.innerText = feats[i];
      });
      var desc = card.querySelector('.desc');
      if (desc) {
        var tradDesc = (window.CARDS_TRAD && window.CARDS_TRAD[lang] && window.CARDS_TRAD[lang][prod + '_desc'])
                    || (window.CARDS_TRAD && window.CARDS_TRAD.pt && window.CARDS_TRAD.pt[prod + '_desc']);
        if (tradDesc) desc.innerText = tradDesc;
      }
    });
    document.querySelectorAll('#bcTabelaCorpo tr[data-prod]').forEach(function(tr) {
      var prod = tr.getAttribute('data-prod');
      var nome = tr.querySelector('.bc-prod-nome');
      if (nome && window.PRODUTOS_TRAD[lang] && window.PRODUTOS_TRAD[lang][prod]) nome.innerText = window.PRODUTOS_TRAD[lang][prod];
      var preco = tr.querySelector('.bc-prod-preco');
      if (preco && window.PRECO_DISPLAY && window.PRECO_DISPLAY[lang] && window.PRODUTO_FAIXA[prod] !== undefined) {
        preco.innerText = window.PRECO_DISPLAY[lang][window.PRODUTO_FAIXA[prod]];
      }
    });
    document.querySelectorAll('[data-i18n-bc]').forEach(function(el) {
      var k = el.getAttribute('data-i18n-bc');
      var mapa = { servico: t.bc_tbl_service, preco: t.bc_tbl_price, qtd: t.bc_tbl_qty };
      if (mapa[k]) el.innerText = mapa[k];
    });
    if (typeof atualizarLinkInvestidores === "function") {
      atualizarLinkInvestidores();
    }
  } finally {
    window._traduzindo = false;
  }
  if (typeof atualizarMesesData === "function") atualizarMesesData();
}

/* ===== URNA - 5 GRAFIAS (14 idiomas) ===== */
window.URNA_CARGOS = {
  vereador: {
    pt:{masculino:{completo:'Vereador',abrev:'Ver.',abrev_total:'Ver.'},feminino:{completo:'Vereadora',abrev:'Ver.',abrev_total:'Ver.'}},
    en:{masculino:{completo:'Councilor',abrev:'Coun.',abrev_total:'Coun.'},feminino:{completo:'Councilwoman',abrev:'Coun.',abrev_total:'Coun.'}},
    es:{masculino:{completo:'Concejal',abrev:'Conc.',abrev_total:'Conc.'},feminino:{completo:'Concejala',abrev:'Conc.',abrev_total:'Conc.'}},
    it:{masculino:{completo:'Consigliere',abrev:'Cons.',abrev_total:'Cons.'},feminino:{completo:'Consigliera',abrev:'Cons.',abrev_total:'Cons.'}},
    fr:{masculino:{completo:'Conseiller municipal',abrev:'Cons. mun.',abrev_total:'Cons.'},feminino:{completo:'Conseillère municipale',abrev:'Cons. mun.',abrev_total:'Cons.'}},
    de:{masculino:{completo:'Stadtrat',abrev:'StR',abrev_total:'StR'},feminino:{completo:'Stadträtin',abrev:'StR',abrev_total:'StR'}},
    ja:{masculino:{completo:'市議会議員',abrev:'市議',abrev_total:'市議'},feminino:{completo:'市議会議員',abrev:'市議',abrev_total:'市議'}},
    zh:{masculino:{completo:'市议员',abrev:'市议员',abrev_total:'市议员'},feminino:{completo:'市议员',abrev:'市议员',abrev_total:'市议员'}},
    ru:{masculino:{completo:'Депутат горсовета',abrev:'Деп.',abrev_total:'Деп.'},feminino:{completo:'Депутат горсовета',abrev:'Деп.',abrev_total:'Деп.'}},
    id:{masculino:{completo:'Anggota DPRD Kota',abrev:'Anggota',abrev_total:'Anggota'},feminino:{completo:'Anggota DPRD Kota',abrev:'Anggota',abrev_total:'Anggota'}},
    tr:{masculino:{completo:'Belediye Meclis Üyesi',abrev:'Üye',abrev_total:'Üye'},feminino:{completo:'Belediye Meclis Üyesi',abrev:'Üye',abrev_total:'Üye'}},
    vi:{masculino:{completo:'Ủy viên HĐ thành phố',abrev:'UV HĐTP',abrev_total:'UV'},feminino:{completo:'Ủy viên HĐ thành phố',abrev:'UV HĐTP',abrev_total:'UV'}},
    he:{masculino:{completo:'חבר מועצה',abrev:'ח״מ',abrev_total:'ח״מ'},feminino:{completo:'חברת מועצה',abrev:'ח״מ',abrev_total:'ח״מ'}},
    ar:{masculino:{completo:'عضو مجلس بلدي',abrev:'عضو',abrev_total:'عضو'},feminino:{completo:'عضو مجلس بلدي',abrev:'عضو',abrev_total:'عضو'}}
  },
  dep_estadual: {
    pt:{masculino:{completo:'Deputado Estadual',abrev:'Dep. Estadual',abrev_total:'Dep. Est.'},feminino:{completo:'Deputada Estadual',abrev:'Dep. Estadual',abrev_total:'Dep. Est.'}},
    en:{masculino:{completo:'State Deputy',abrev:'St. Dep.',abrev_total:'St. Dep.'},feminino:{completo:'State Deputy',abrev:'St. Dep.',abrev_total:'St. Dep.'}},
    es:{masculino:{completo:'Diputado Estatal',abrev:'Dip. Est.',abrev_total:'Dip. Est.'},feminino:{completo:'Diputada Estatal',abrev:'Dip. Est.',abrev_total:'Dip. Est.'}},
    it:{masculino:{completo:'Deputato Regionale',abrev:'Dep. Reg.',abrev_total:'Dep. Reg.'},feminino:{completo:'Deputata Regionale',abrev:'Dep. Reg.',abrev_total:'Dep. Reg.'}},
    fr:{masculino:{completo:'Député régional',abrev:'Dép. rég.',abrev_total:'Dép. rég.'},feminino:{completo:'Députée régionale',abrev:'Dép. rég.',abrev_total:'Dép. rég.'}},
    de:{masculino:{completo:'Landtagsabgeordneter',abrev:'MdL',abrev_total:'MdL'},feminino:{completo:'Landtagsabgeordnete',abrev:'MdL',abrev_total:'MdL'}},
    ja:{masculino:{completo:'州議会議員',abrev:'州議',abrev_total:'州議'},feminino:{completo:'州議会議員',abrev:'州議',abrev_total:'州議'}},
    zh:{masculino:{completo:'州议员',abrev:'州议员',abrev_total:'州议员'},feminino:{completo:'州议员',abrev:'州议员',abrev_total:'州议员'}},
    ru:{masculino:{completo:'Депутат региональный',abrev:'Деп.',abrev_total:'Деп.'},feminino:{completo:'Депутат региональный',abrev:'Деп.',abrev_total:'Деп.'}},
    id:{masculino:{completo:'Anggota DPRD Provinsi',abrev:'Anggota',abrev_total:'Anggota'},feminino:{completo:'Anggota DPRD Provinsi',abrev:'Anggota',abrev_total:'Anggota'}},
    tr:{masculino:{completo:'Eyalet Milletvekili',abrev:'Mv.',abrev_total:'Mv.'},feminino:{completo:'Eyalet Milletvekili',abrev:'Mv.',abrev_total:'Mv.'}},
    vi:{masculino:{completo:'Đại biểu HĐ bang',abrev:'ĐB HĐB',abrev_total:'ĐB'},feminino:{completo:'Đại biểu HĐ bang',abrev:'ĐB HĐB',abrev_total:'ĐB'}},
    he:{masculino:{completo:'חבר מועצה',abrev:'ח״מ',abrev_total:'ח״מ'},feminino:{completo:'חברת מועצה',abrev:'ח״מ',abrev_total:'ח״מ'}},
    ar:{masculino:{completo:'نائب إقليمي',abrev:'نائب',abrev_total:'نائب'},feminino:{completo:'نائب إقليمي',abrev:'نائب',abrev_total:'نائب'}}
  },
  dep_federal: {
    pt:{masculino:{completo:'Deputado Federal',abrev:'Dep. Federal',abrev_total:'Dep. Fed.'},feminino:{completo:'Deputada Federal',abrev:'Dep. Federal',abrev_total:'Dep. Fed.'}},
    en:{masculino:{completo:'Federal Deputy',abrev:'Fed. Dep.',abrev_total:'Fed. Dep.'},feminino:{completo:'Federal Deputy',abrev:'Fed. Dep.',abrev_total:'Fed. Dep.'}},
    es:{masculino:{completo:'Diputado Federal',abrev:'Dip. Fed.',abrev_total:'Dip. Fed.'},feminino:{completo:'Diputada Federal',abrev:'Dip. Fed.',abrev_total:'Dip. Fed.'}},
    it:{masculino:{completo:'Deputato Federale',abrev:'Dep. Fed.',abrev_total:'Dep. Fed.'},feminino:{completo:'Deputata Federale',abrev:'Dep. Fed.',abrev_total:'Dep. Fed.'}},
    fr:{masculino:{completo:'Député fédéral',abrev:'Dép. féd.',abrev_total:'Dép. féd.'},feminino:{completo:'Députée fédérale',abrev:'Dép. féd.',abrev_total:'Dép. féd.'}},
    de:{masculino:{completo:'Bundestagsabgeordneter',abrev:'MdB',abrev_total:'MdB'},feminino:{completo:'Bundestagsabgeordnete',abrev:'MdB',abrev_total:'MdB'}},
    ja:{masculino:{completo:'連邦議会議員',abrev:'連邦議',abrev_total:'連邦議'},feminino:{completo:'連邦議会議員',abrev:'連邦議',abrev_total:'連邦議'}},
    zh:{masculino:{completo:'联邦议员',abrev:'联邦议员',abrev_total:'联邦议员'},feminino:{completo:'联邦议员',abrev:'联邦议员',abrev_total:'联邦议员'}},
    ru:{masculino:{completo:'Депутат федеральный',abrev:'Деп.',abrev_total:'Деп.'},feminino:{completo:'Депутат федеральный',abrev:'Деп.',abrev_total:'Деп.'}},
    id:{masculino:{completo:'Anggota DPR',abrev:'Anggota',abrev_total:'Anggota'},feminino:{completo:'Anggota DPR',abrev:'Anggota',abrev_total:'Anggota'}},
    tr:{masculino:{completo:'Federal Milletvekili',abrev:'Mv.',abrev_total:'Mv.'},feminino:{completo:'Federal Milletvekili',abrev:'Mv.',abrev_total:'Mv.'}},
    vi:{masculino:{completo:'Đại biểu Quốc hội',abrev:'ĐB QH',abrev_total:'ĐB'},feminino:{completo:'Đại biểu Quốc hội',abrev:'ĐB QH',abrev_total:'ĐB'}},
    he:{masculino:{completo:'חבר הכנסת',abrev:'ח״כ',abrev_total:'ח״כ'},feminino:{completo:'חברת הכנסת',abrev:'ח״כ',abrev_total:'ח״כ'}},
    ar:{masculino:{completo:'نائب اتحادي',abrev:'نائب',abrev_total:'نائب'},feminino:{completo:'نائب اتحادي',abrev:'نائب',abrev_total:'نائب'}}
  },
  senador: {
    pt:{masculino:{completo:'Senador',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senadora',abrev:'Sen.',abrev_total:'Sen.'}},
    en:{masculino:{completo:'Senator',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senator',abrev:'Sen.',abrev_total:'Sen.'}},
    es:{masculino:{completo:'Senador',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senadora',abrev:'Sen.',abrev_total:'Sen.'}},
    it:{masculino:{completo:'Senatore',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senatrice',abrev:'Sen.',abrev_total:'Sen.'}},
    fr:{masculino:{completo:'Sénateur',abrev:'Sén.',abrev_total:'Sén.'},feminino:{completo:'Sénatrice',abrev:'Sén.',abrev_total:'Sén.'}},
    de:{masculino:{completo:'Senator',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senatorin',abrev:'Sen.',abrev_total:'Sen.'}},
    ja:{masculino:{completo:'上院議員',abrev:'上院',abrev_total:'上院'},feminino:{completo:'上院議員',abrev:'上院',abrev_total:'上院'}},
    zh:{masculino:{completo:'参议员',abrev:'参议员',abrev_total:'参议员'},feminino:{completo:'参议员',abrev:'参议员',abrev_total:'参议员'}},
    ru:{masculino:{completo:'Сенатор',abrev:'Сен.',abrev_total:'Сен.'},feminino:{completo:'Сенатор',abrev:'Сен.',abrev_total:'Сен.'}},
    id:{masculino:{completo:'Senator',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senator',abrev:'Sen.',abrev_total:'Sen.'}},
    tr:{masculino:{completo:'Senatör',abrev:'Sen.',abrev_total:'Sen.'},feminino:{completo:'Senatör',abrev:'Sen.',abrev_total:'Sen.'}},
    vi:{masculino:{completo:'Thượng nghị sĩ',abrev:'ThN',abrev_total:'ThN'},feminino:{completo:'Thượng nghị sĩ',abrev:'ThN',abrev_total:'ThN'}},
    he:{masculino:{completo:'סנטור',abrev:'סנ',abrev_total:'סנ'},feminino:{completo:'סנטורית',abrev:'סנ',abrev_total:'סנ'}},
    ar:{masculino:{completo:'عضو مجلس الشيوخ',abrev:'عضو',abrev_total:'عضو'},feminino:{completo:'عضو مجلس الشيوخ',abrev:'عضو',abrev_total:'عضو'}}
  }
};
window.URNA_UI = {
  pt:{gen_label:'Gênero do(a) candidato(a):',masc:'Masculino',fem:'Feminino',nome_completo:'(escreva o nome completo)',nome_abreviado:'(nome abreviado)',aviso:'O cargo à esquerda entra automaticamente no cálculo.'},
  en:{gen_label:'Candidate gender:',masc:'Male',fem:'Female',nome_completo:'(write the full name)',nome_abreviado:'(abbreviated name)',aviso:'The office shown on the left is automatically added to the calculation.'},
  es:{gen_label:'Género del/de la candidato/a:',masc:'Masculino',fem:'Femenino',nome_completo:'(escriba el nombre completo)',nome_abreviado:'(nombre abreviado)',aviso:'El cargo de la izquierda se añade automáticamente al cálculo.'},
  it:{gen_label:'Genere del/della candidato/a:',masc:'Maschile',fem:'Femminile',nome_completo:'(scrivi il nome completo)',nome_abreviado:'(nome abbreviato)',aviso:'La carica a sinistra viene aggiunta automaticamente al calcolo.'},
  fr:{gen_label:'Genre du/de la candidat(e) :',masc:'Masculin',fem:'Féminin',nome_completo:'(écrivez le nom complet)',nome_abreviado:'(nom abrégé)',aviso:'Le poste affiché à gauche est ajouté automatiquement au calcul.'},
  de:{gen_label:'Geschlecht des/der Kandidaten/Kandidatin:',masc:'Männlich',fem:'Weiblich',nome_completo:'(vollständigen Namen schreiben)',nome_abreviado:'(abgekürzter Name)',aviso:'Das links angezeigte Amt wird automatisch in die Berechnung einbezogen.'},
  ja:{gen_label:'候補者の性別:',masc:'男性',fem:'女性',nome_completo:'(フルネームを入力)',nome_abreviado:'(短縮名)',aviso:'左側に表示される役職は自動的に計算に含まれます。'},
  zh:{gen_label:'候选人性别:',masc:'男',fem:'女',nome_completo:'(填写全名)',nome_abreviado:'(简称)',aviso:'左侧显示的职务会自动加入计算。'},
  ru:{gen_label:'Пол кандидата:',masc:'Мужской',fem:'Женский',nome_completo:'(введите полное имя)',nome_abreviado:'(сокращённое имя)',aviso:'Должность, показанная слева, автоматически добавляется в расчёт.'},
  id:{gen_label:'Jenis kelamin kandidat:',masc:'Laki-laki',fem:'Perempuan',nome_completo:'(tulis nama lengkap)',nome_abreviado:'(nama singkat)',aviso:'Jabatan di kiri otomatis ditambahkan ke perhitungan.'},
  tr:{gen_label:'Adayın cinsiyeti:',masc:'Erkek',fem:'Kadın',nome_completo:'(tam adı yazın)',nome_abreviado:'(kısa ad)',aviso:'Soldaki makam otomatik olarak hesaplamaya eklenir.'},
  vi:{gen_label:'Giới tính ứng viên:',masc:'Nam',fem:'Nữ',nome_completo:'(nhập tên đầy đủ)',nome_abreviado:'(tên viết tắt)',aviso:'Chức vụ bên trái được tự động cộng vào phép tính.'},
  he:{gen_label:'מגדר המועמד/ת:',masc:'זכר',fem:'נקבה',nome_completo:'(הקלד/י שם מלא)',nome_abreviado:'(שם מקוצר)',aviso:'התפקיד משמאל מתווסף אוטומטית לחישוב.'},
  ar:{gen_label:'جنس المرشح/ة:',masc:'ذكر',fem:'أنثى',nome_completo:'(اكتب الاسم الكامل)',nome_abreviado:'(اسم مختصر)',aviso:'يُضاف المنصب الموضح على اليسار تلقائيًا إلى الحساب.'}
};

function atualizarGrafiasUrna(){
  var lang=localStorage.getItem('l')||'pt';
  var d=window.URNA_CARGOS, ui=window.URNA_UI[lang]||window.URNA_UI.pt;
  var cr=document.getElementById('urnaCargo')?document.getElementById('urnaCargo').value:'vereador';
  var ge=document.getElementById('urnaGenero')?document.getElementById('urnaGenero').value:'masculino';
  var lg=document.getElementById('urnaGeneroLabel'); if(lg)lg.textContent=ui.gen_label;
  var gm=document.getElementById('urnaGenMasc'); if(gm)gm.textContent=ui.masc;
  var gf=document.getElementById('urnaGenFem'); if(gf)gf.textContent=ui.fem;
  var av=document.getElementById('urnaAviso'); if(av)av.textContent=ui.aviso;
  var c=(d[cr]||{}); var f=(c[lang]||c.pt||{})[ge]||(c.pt&&c.pt.masculino)||{completo:'',abrev:'',abrev_total:''};
  var pref=[f.completo, f.completo+' -', f.abrev, f.abrev+' -', f.abrev_total];
  var ph=[ui.nome_completo, ui.nome_abreviado, ui.nome_completo, ui.nome_abreviado, ui.nome_completo];
  for(var i=1;i<=5;i++){
    var p=document.getElementById('urnaPrefixo'+i);
    var inp=document.getElementById('urnaNome'+i);
    if(p){p.textContent=pref[i-1]; p.dataset.valor=pref[i-1];}
    if(inp){inp.placeholder=ph[i-1];}
  }  
}
/* ===== DESTAQUE DE ENERGIA UNIFICADO (urna, eleitoral, artístico, ong) ===== */
function atualizarDestaqueCard(containerId, tipo) {
  var box = document.getElementById(containerId);
  if (!box) return;
  var alvo = parseInt(box.dataset.energia || '0', 10);
  var card = box.closest('form') || box.parentNode;
  // Captura os alvos das DUAS estruturas: .en-alvo (eleitoral/arte/ong) e .urna-grafia (urna)
  var itens = card.querySelectorAll('.en-alvo, .urna-grafia');
  for (var i = 0; i < itens.length; i++) {
    var el = itens[i];
    var texto = '';
    if (el.classList.contains('urna-grafia')) {
      // Estrutura da URNA: linha com prefixo [data-valor] + input
      var inp = el.querySelector('input');
      var pref = el.querySelector('[data-valor]');
      texto = (pref ? (pref.dataset.valor || '') : '') + ' ' + (inp ? inp.value : '');
    } else if (el.tagName === 'INPUT') {
      // Estrutura genérica: input com prefixo [data-valor] na linha [data-grafia]
      var linha = el.closest('[data-grafia]') || el.parentNode;
      var pref2 = linha ? linha.querySelector('[data-valor]') : null;
      texto = (pref2 ? (pref2.dataset.valor || '') : '') + ' ' + el.value;
    } else {
      // Elemento não-input (ex.: número eleitoral)
      texto = el.dataset.valor || el.textContent || '';
    }
    var e = (tipo === 'numero')
      ? energiaNumero(parseInt(String(texto).replace(/\D/g, ''), 10))
      : energiaGrafia(texto).energia;
    el.classList.toggle('bate-energia', alvo > 0 && e === alvo);
  }
}

/* Os 4 wrappers — um para cada produto */
function atualizarDestaqueUrna()      { atualizarDestaqueCard('urnaEnergiaSel', 'grafia'); }
function atualizarDestaqueEleitoral() { atualizarDestaqueCard('eleitoralEnergiaSel', 'numero'); }
function atualizarDestaqueArte()      { atualizarDestaqueCard('arteEnergiaSel', 'grafia'); }
function atualizarDestaqueOng()       { atualizarDestaqueCard('ongEnergiaSel', 'grafia'); }  

function montarEnergias() {
  var lang = (typeof getLang === 'function') ? getLang() : (localStorage.getItem('l') || 'pt');

  // ===== 1. GRID DE CARDS DA SEÇÃO "ENERGIAS" =====
  var container = document.getElementById("energiasGrid")
    || document.getElementById("energias")
    || document.querySelector(".energias-grid");

  if (container) {
    var _T  = window.ENERGIA_TITULOS || {};
    var _T = window.ENERGIA_TITULOS || {};
    var titulos = _T[lang] || _T["pt"] || {};
    if (!titulos || !titulos["1"]) {                 // rede de segurança real
      var _raw = (window.ENERGIA_TRAD || {})[lang] || (window.ENERGIA_TRAD || {}).pt || {};
      titulos = {};
      for (var _k in _raw) titulos[String(_k).replace(/^e/, '')] = _raw[_k];
    }

    var _D = window.ENERGIAS_DESC || {};
    var descs = _D[lang] || _D["pt"] || {};

    var _B = window.ENERGIAS_BTN || {};
    var btn = _B[lang] || _B["pt"] || "Pesquisar";

    var html = "";                                   // ← a linha que faltava

    for (var i = 1; i <= 9; i++) {
      html += '<div class="energia-card">'
        + '<div class="energia-num">' + i + '</div>'
        + '<div class="energia-nome">' + (titulos[String(i)] || ("Energia " + i)) + '</div>'
        + '<div class="energia-desc">' + (descs[String(i)] || "") + '</div>'
        + '<button class="btn btn-full" onclick="pesquisarEnergia(' + i + ')">' + btn + '</button>'
        + '</div>';
    }
    container.innerHTML = html;
  }

  // ===== 2. SELETORES DE ENERGIA NOS FORMULÁRIOS =====
  var _UI = window.ENERGIA_UI || {};
  var uiE = _UI[lang] || _UI.pt || { label: "Cargo + Energia Nome", dica: "Energia Ideal 8" };

  var lbl = document.getElementById('urnaEnergiaLabel');
  if (lbl) lbl.textContent = uiE.label;
  var dica = document.getElementById('urnaEnergiaDica');
  if (dica) dica.textContent = uiE.dica;

  montarSeletorEnergia('urnaEnergiaSel', atualizarDestaqueUrna, 8);
  montarSeletorEnergia('eleitoralEnergiaSel', atualizarDestaqueEleitoral, 8);
  montarSeletorEnergia('arteEnergiaSel', atualizarDestaqueArte, 2);
  montarSeletorEnergia('ongEnergiaSel', atualizarDestaqueOng, 6);
  montarSeletorEnergia('compEquipeEnergiaSel', function(n){ window._compEnergia = n; }, 8);

  var dicaCE = document.getElementById('compEquipeEnergiaDica');
  if (dicaCE) dicaCE.textContent = uiE.dica;

  for (var k = 1; k <= 5; k++) {
    var inpK = document.getElementById('urnaNome' + k);
    if (inpK) inpK.addEventListener('input', atualizarDestaqueUrna);
  }
  atualizarDestaqueUrna();
}

/* Inicializa e reaplica na troca de idioma */
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',atualizarGrafiasUrna);}else{atualizarGrafiasUrna();}

/* ===== SELETOR DE ENERGIA REUTILIZAVEL (1-9, 8 ideal) ===== */
window.ENERGIA_UI = {
  pt: { ideal: "Ideal para este produto", selecionada: "Energia selecionada", label: "Cargo + Energia Nome", dica: "Energia Ideal 8" },
  en: { ideal: "Ideal for this product", selecionada: "Selected energy", label: "Position + Name Energy", dica: "Ideal Energy 8" },
  es: { ideal: "Ideal para este producto", selecionada: "Energía seleccionada", label: "Cargo + Energía Nombre", dica: "Energía Ideal 8" },
  fr: { ideal: "Idéal pour ce produit", selecionada: "Énergie sélectionnée", label: "Poste + Énergie Nom", dica: "Énergie Idéale 8" },
  de: { ideal: "Ideal für dieses Produkt", selecionada: "Ausgewählte Energie", label: "Position + Namensenergie", dica: "Ideale Energie 8" },
  it: { ideal: "Ideale per questo prodotto", selecionada: "Energia selezionata", label: "Carica + Energia Nome", dica: "Energia Ideale 8" },
  ja: { ideal: "この製品に最適", selecionada: "選択されたエネルギー", label: "役職＋名前のエネルギー", dica: "理想のエネルギー8" },
  zh: { ideal: "此产品理想选择", selecionada: "已选能量", label: "职位 + 姓名能量", dica: "理想能量 8" },
  id: { ideal: "Ideal untuk produk ini", selecionada: "Energi dipilih", label: "Jabatan + Energi Nama", dica: "Energi Ideal 8" },
  tr: { ideal: "Bu ürün için ideal", selecionada: "Seçilen enerji", label: "Pozisyon + İsim Enerjisi", dica: "İdeal Enerji 8" },
  vi: { ideal: "Lý tưởng cho sản phẩm này", selecionada: "Năng lượng đã chọn", label: "Chức vụ + Năng lượng Tên", dica: "Năng lượng Lý tưởng 8" },
  ru: { ideal: "Идеально для этого продукта", selecionada: "Выбранная энергия", label: "Должность + Энергия имени", dica: "Идеальная энергия 8" },
  he: { ideal: "אידיאלי למוצר זה", selecionada: "האנרגיה שנבחרה", label: "תפקיד + אנרגיית שם", dica: "אנרגיה אידיאלית 8" },
  ar: { ideal: "الأمثل لهذا المنتج", selecionada: "الطاقة المحددة", label: "المنصب + طاقة الاسم", dica: "الطاقة المثالية 8" },
};  

// ===== HELPERS UNIFICADOS =====
// Idioma: fonte única de verdade (substitui o localStorage.getItem('l') solto)
window._lang = window._lang || function(){
  try { if (typeof getLang === 'function') { var l = getLang(); if (l) return l; } } catch(e){}
  try { return localStorage.getItem('lang') || localStorage.getItem('l') || 'pt'; } catch(e){ return 'pt'; }
};

// Resolve o formulário VISÍVEL (partials podem ser injetados 2x)
window._resolverForm = window._resolverForm || function(formId){
  var forms = document.querySelectorAll('form#' + formId);
  for (var i = 0; i < forms.length; i++) {
    if (forms[i].offsetParent !== null) return forms[i];
  }
  return forms.length ? forms[forms.length - 1] : document.getElementById(formId);
};

// Lê um campo: primeiro dentro do form resolvido, depois no documento
window._campo = window._campo || function(form, id){
  var e = form ? form.querySelector('[id="' + id + '"]') : null;
  if (!e) e = document.getElementById(id);
  return e ? String(e.value || '').trim() : '';
};

// Mensagem traduzida com fallback neutro
window._aviso = window._aviso || function(chave, padrao){
  var lang = window._lang();
  var t = (typeof translations !== 'undefined') ? (translations[lang] || translations.pt) : null;
  alert((t && t[chave]) ? t[chave] : (padrao || 'Preencha o dado solicitado.'));
};

// ===== NORMALIZAÇÃO DE NOMES =====
// Letras que o NFD NÃO resolve: precisam de mapa explícito (Đ, Ø, Æ, Ł...)
window.LETRAS_ESPECIAIS = window.LETRAS_ESPECIAIS || {
  "Æ": "AE", "Œ": "OE", "Ø": "O", "Đ": "D", "Ł": "L",
  "Þ": "TH", "Ð": "D", "Ħ": "H", "Ŧ": "T", "Ŋ": "N"
};

window.normalizar = window.normalizar || function(texto){
  var s = String(texto || "").toUpperCase();
  // 1) letras sem decomposição Unicode
  s = s.replace(/[ÆŒØĐŁÞÐĦŦŊ]/g, function(ch){ return window.LETRAS_ESPECIAIS[ch] || ch; });
  // 2) separa acentos da letra-base e remove só os acentos (JOÃO -> JOAO)
  s = s.normalize ? s.normalize("NFD").replace(/[\u0300-\u036f]/g, "") : s;
  // 3) mantém apenas A-Z
  return s.replace(/[^A-Z]/g, "");
};

// ===== MAPA DO CASAL =====
window.pagarCasal = window.pagarCasal || function(){
  try {
    var lang = window._lang();
    var form = window._resolverForm('form-casal');

    var nome1 = window._campo(form, 'casalNome1');
    var nome2 = window._campo(form, 'casalNome2');
    var nasc1 = window._campo(form, 'casalNasc1');
    var nasc2 = window._campo(form, 'casalNasc2');

    if (!nome1 || !nome2 || !nasc1 || !nasc2) { window._aviso('preencha_dado'); return; }

    window.location.href = '/criar-checkout?lang=' + encodeURIComponent(lang)
      + '&produto=casal'
      + '&nome=' + encodeURIComponent(nome1)
      + '&nascimento=' + encodeURIComponent(nasc1)
      + '&dado=' + encodeURIComponent(nome1 + '|' + nome2)
      + '&detalhe=' + encodeURIComponent(nasc1 + '|' + nasc2);
  } catch(e) {
    console.error('pagarCasal:', e);
    alert('Erro ao iniciar o pagamento. Recarregue a página.');
  }
};

// ===== MAPA FAMÍLIA PREMIUM =====
window.pagarFamilia = window.pagarFamilia || function(){
  try {
    var lang = window._lang();
    var form = window._resolverForm('form-familia');

    var nome1 = window._campo(form, 'familiaPrincipalNome');
    var nasc1 = window._campo(form, 'familiaPrincipalNasc');

    if (!nome1 || !nasc1) { window._aviso('preencha_dado'); return; }

    var nomes = [nome1], datas = [nasc1];
    for (var i = 1; i <= 2; i++) {
      var n = window._campo(form, 'familiaMembroNome' + i);
      var d = window._campo(form, 'familiaMembroNasc' + i);
      if (n && d) { nomes.push(n); datas.push(d); }
    }

    // REGRA: exige 2 membros (total 3). Para aceitar 1, troque 3 por 2.
    if (nomes.length < 3) { window._aviso('preencha_dado'); return; }

    window.location.href = '/criar-checkout?lang=' + encodeURIComponent(lang)
      + '&produto=familia'
      + '&nome=' + encodeURIComponent(nome1)
      + '&nascimento=' + encodeURIComponent(nasc1)
      + '&dado=' + encodeURIComponent(nomes.join('|'))
      + '&detalhe=' + encodeURIComponent(datas.join('|'));
  } catch(e) {
    console.error('pagarFamilia:', e);
    alert('Erro ao iniciar o pagamento. Recarregue a página.');
  }
};

// ===== COMPATIBILIDADE DE EQUIPES (RH) =====
window.pagarCompatibilidade = window.pagarCompatibilidade || function(){
  try {
    var lang = window._lang();
    var form = window._resolverForm('form-compatibilidade_equipes');

    var chefe = window._campo(form, 'equipePrincipalNome');
    var nascC = window._campo(form, 'equipePrincipalNasc');

    if (!chefe || !nascC) { window._aviso('preencha_dado'); return; }

    var nomes = [chefe], datas = [nascC];
    for (var i = 1; i <= 2; i++) {
      var n = window._campo(form, 'equipeMembroNome' + i);
      var d = window._campo(form, 'equipeMembroNasc' + i);
      if (n && d) { nomes.push(n); datas.push(d); }
    }

    // REGRA: exige 2 colaboradores (total 3). Para aceitar 1, troque 3 por 2.
    if (nomes.length < 3) { window._aviso('preencha_dado'); return; }

    // Compatibilidade compara pessoas: energia fixa 8 (NÃO usa seletor)
    var energia = '8';

    window.location.href = '/criar-checkout?lang=' + encodeURIComponent(lang)
      + '&produto=compatibilidade_equipes'
      + '&nome=' + encodeURIComponent(chefe)
      + '&nascimento=' + encodeURIComponent(nascC)
      + '&dado=' + encodeURIComponent(nomes.join('|'))
      + '&detalhe=' + encodeURIComponent(datas.join('|'))
      + '&energia=' + encodeURIComponent(energia);
  } catch(e) {
    console.error('pagarCompatibilidade:', e);
    alert('Erro ao iniciar o pagamento. Recarregue a página.');
  }
};

/* ===== CAMPOS DA IA DE NOMES — 14 IDIOMAS ===== */
window.IA_CAMPOS = window.IA_CAMPOS || {
 pt:{nome:"Nome ou apelido digital",email:"E-mail",insta:"Instagram",end:"Endereço eletrônico",
     dica:"Digite abaixo o endereço eletrônico que deseja e marque a energia desejada:",
     femea:"Fêmea",macho:"Macho"},
 en:{nome:"Name or digital handle",email:"Email",insta:"Instagram",end:"Web address",
     dica:"Type the web address you want below and select the desired energy:",
     femea:"Female",macho:"Male"},
 es:{nome:"Nombre o alias digital",email:"Correo electrónico",insta:"Instagram",end:"Dirección web",
     dica:"Escriba abajo la dirección electrónica que desea y marque la energía deseada:",
     femea:"Hembra",macho:"Macho"},
 it:{nome:"Nome o nickname digitale",email:"Email",insta:"Instagram",end:"Indirizzo web",
     dica:"Scrivi qui sotto l'indirizzo elettronico che desideri e seleziona l'energia desiderata:",
     femea:"Femmina",macho:"Maschio"},
 fr:{nome:"Nom ou pseudo numérique",email:"E-mail",insta:"Instagram",end:"Adresse web",
     dica:"Saisissez ci-dessous l'adresse électronique souhaitée et sélectionnez l'énergie désirée :",
     femea:"Femelle",macho:"Mâle"},
 de:{nome:"Name oder digitaler Nickname",email:"E-Mail",insta:"Instagram",end:"Webadresse",
     dica:"Geben Sie unten die gewünschte Webadresse ein und wählen Sie die gewünschte Energie:",
     femea:"Weibchen",macho:"Männchen"},
 ja:{nome:"名前またはデジタル名",email:"メールアドレス",insta:"Instagram",end:"ウェブアドレス",
     dica:"希望するウェブアドレスを下に入力し、希望するエネルギーを選択してください：",
     femea:"メス",macho:"オス"},
 zh:{nome:"姓名或网络昵称",email:"电子邮箱",insta:"Instagram",end:"网址",
     dica:"请在下方输入您想要的网址，并选择所需能量：",
     femea:"母",macho:"公"},
 ru:{nome:"Имя или цифровой никнейм",email:"Эл. почта",insta:"Instagram",end:"Веб-адрес",
     dica:"Введите ниже нужный электронный адрес и выберите желаемую энергию:",
     femea:"Самка",macho:"Самец"},
 id:{nome:"Nama atau nama digital",email:"Email",insta:"Instagram",end:"Alamat web",
     dica:"Masukkan alamat elektronik yang Anda inginkan di bawah dan pilih energi yang diinginkan:",
     femea:"Betina",macho:"Jantan"},
 tr:{nome:"Ad veya dijital takma ad",email:"E-posta",insta:"Instagram",end:"Web adresi",
     dica:"İstediğiniz elektronik adresi aşağıya yazın ve istediğiniz enerjiyi seçin:",
     femea:"Dişi",macho:"Erkek"},
 vi:{nome:"Tên hoặc biệt danh số",email:"Email",insta:"Instagram",end:"Địa chỉ web",
     dica:"Nhập địa chỉ điện tử bạn muốn bên dưới và chọn năng lượng mong muốn:",
     femea:"Cái",macho:"Đực"},
 he:{nome:"שם או כינוי דיגיטלי",email:"דוא״ל",insta:"Instagram",end:"כתובת אתר",
     dica:"הזינו למטה את הכתובת האלקטרונית הרצויה ובחרו את האנרגיה הרצויה:",
     femea:"נקבה",macho:"זכר"},
 ar:{nome:"الاسم أو اللقب الرقمي",email:"البريد الإلكتروني",insta:"Instagram",end:"عنوان الموقع",
     dica:"أدخل أدناه العنوان الإلكتروني الذي تريده واختر الطاقة المطلوبة:",
     femea:"أنثى",macho:"ذكر"}
};

// ===== NOME DE URNA =====
window.pagarUrna = window.pagarUrna || function(){
  try {
    var lang = window._lang();
    var nc = window._campo(null, 'urnaNome');
    var cr = (document.getElementById('urnaCargo') || {}).value || 'vereador';
    var ge = (document.getElementById('urnaGenero') || {}).value || 'masculino';

    if (nc.length < 3) { window._aviso('preencha_dado', 'Preencha o nome completo da pessoa.'); return; }

    var nomes = [];
    for (var i = 1; i <= 5; i++) {
      var p = document.getElementById('urnaPrefixo' + i);
      var inp = document.getElementById('urnaNome' + i);
      var n = inp ? String(inp.value || '').trim() : '';
      if (!n) continue;
      var pref = (p && p.dataset) ? (p.dataset.valor || '') : '';
      nomes.push((pref + ' ' + n).trim());
    }
    if (!nomes.length && (ui.nomes || 0) > 0) { window._aviso('preencha_dado', 'Preencha ao menos uma grafia.'); return; }

    var boxE = document.getElementById('urnaEnergiaSel');
    var energia = boxE ? (boxE.dataset.energia || '8') : '8';

    var qs = 'lang=' + encodeURIComponent(lang)
           + '&produto=urna'
           + '&nome_completo=' + encodeURIComponent(nc)
           + '&cargo=' + encodeURIComponent(cr)
           + '&genero=' + encodeURIComponent(ge)
           + '&nome=' + encodeURIComponent(nc)
           + '&energia=' + encodeURIComponent(energia);

    for (var j = 1; j <= nomes.length; j++) {
      qs += '&nome' + j + '=' + encodeURIComponent(nomes[j - 1]);
    }
    window.location.href = '/criar-checkout?' + qs;
  } catch(e) {
    console.error('pagarUrna:', e);
    alert('Erro ao iniciar o pagamento. Recarregue a página.');
  }
};

// ===== ENERGIA DE UMA GRAFIA =====
window.LETRA_VALOR = window.LETRA_VALOR || {
  A:1,B:2,C:3,D:4,E:5,F:6,G:7,H:8,I:9,
  J:1,K:2,L:3,M:4,N:5,O:6,P:7,Q:8,R:9,
  S:1,T:2,U:3,V:4,W:5,X:6,Y:7,Z:8
};

function reduzirNum(n){
  while (n > 9 && n !== 11 && n !== 22) {
    n = String(n).split('').reduce(function(a, d){ return a + parseInt(d, 10); }, 0);
  }
  return n;
}

function energiaGrafia(texto){
  var limpo = window.normalizar(texto);   // <- agora JOÃO vira JOAO
  var soma = 0;
  for (var i = 0; i < limpo.length; i++) { soma += (window.LETRA_VALOR[limpo[i]] || 0); }
  return { soma: soma, energia: reduzirNum(soma) };
}

function energiaNumero(num){
  var n = parseInt(num, 10) || 0;
  if (n <= 0) return 0;
  return reduzirNum(n);
}

// ===== SELETOR DE ENERGIA (com guarda) =====
window.montarSeletorEnergia = window.montarSeletorEnergia || function(containerId, aoSelecionar, ideal){
  if (typeof aoSelecionar !== 'function') aoSelecionar = function(){};

  var lang = window._lang();
  var _UI = window.ENERGIA_UI || {};                      // <- guarda contra undefined
  var ui = _UI[lang] || _UI.pt || { ideal: 'Energia ideal' };

  var box = document.getElementById(containerId);
  if (!box) return null;

  box.innerHTML = '';
  for (var i = 1; i <= 9; i++) {
    var b = document.createElement('button');
    b.type = 'button';
    b.className = 'energia-btn' + (i === ideal ? ' ideal' : '');
    b.textContent = i;
    b.title = (i === ideal) ? (ui.ideal || 'Energia ideal') : String(i);
    b.dataset.energia = i;
    b.onclick = function(){
      var todos = box.querySelectorAll('.energia-btn');
      for (var k = 0; k < todos.length; k++) todos[k].classList.remove('selecionada');
      this.classList.add('selecionada');
      box.dataset.energia = this.dataset.energia;
      aoSelecionar(parseInt(this.dataset.energia, 10));
    };
    box.appendChild(b);
  }

  if (ideal) {
    var btnIdeal = box.querySelector('.energia-btn[data-energia="' + ideal + '"]');
    if (btnIdeal) { btnIdeal.classList.add('selecionada'); box.dataset.energia = ideal; }
    aoSelecionar(ideal);
  }
  return box;
};

/* ===== MODAL GENÉRICO DE FORMULÁRIOS (SISTEMA ÚNICO, CONSOLIDADO) =====
   Um só overlay, um só estado, um só fechamento.
   toggleForm e abrirFormModal apontam para o mesmo caminho. */
(function(){
  var OVERLAY_ID = 'a1ModalOverlay';
  var BOX_ID = 'a1ModalBox';

  function garantirOverlay() {
    var overlay = document.getElementById(OVERLAY_ID);
    if (overlay) return overlay;
    overlay = document.createElement('div');
    overlay.id = OVERLAY_ID;
    overlay.style.cssText = 'position:fixed;top:0;left:0;right:0;bottom:0;background:rgba(0,0,0,.72);display:none;align-items:center;justify-content:center;z-index:9999;padding:16px;';
    var caixa = document.createElement('div');
    caixa.id = BOX_ID;
    caixa.style.cssText = 'position:relative;background:#1a1a1a;color:#f5f5f5;border:1px solid #C9A94E;border-radius:14px;max-width:520px;width:100%;max-height:90vh;overflow-y:auto;padding:28px;box-shadow:0 20px 60px rgba(0,0,0,.5);';
    var x = document.createElement('button');
    x.type = 'button';
    x.innerHTML = '&times;';
    x.setAttribute('aria-label', 'Fechar');
    x.style.cssText = 'position:absolute;top:8px;right:14px;background:none;border:none;color:#C9A94E;font-size:26px;line-height:1;cursor:pointer;';
    x.addEventListener('click', fecharFormModal);
    caixa.appendChild(x);
    overlay.appendChild(caixa);
    document.body.appendChild(overlay);
    overlay.addEventListener('click', function(e){ if (e.target === overlay) fecharFormModal(); });
    document.addEventListener('keydown', function(e){
      if (e.key === 'Escape' && overlay.style.display === 'flex') fecharFormModal();
    });
    return overlay;
  }

  function abrirForm(idForm) {
    var alvo = document.getElementById(idForm);
    if (!alvo) alvo = document.getElementById('form-' + idForm);
    if (!alvo) return;
    var overlay = garantirOverlay();

    if (window._formModal && window._formModal.form === alvo) { fecharFormModal(); return; }
    if (window._formModal) fecharFormModal();

    window._formModal = {
      form: alvo,
      pai: alvo.parentNode,
      prox: alvo.nextSibling,
      antes: alvo.style.display,
      oculto: alvo.classList.contains('hidden')
    };
    document.getElementById(BOX_ID).appendChild(alvo);
    alvo.classList.remove('hidden');
    alvo.style.display = 'block';
    overlay.style.display = 'flex';
    document.body.style.overflow = 'hidden';
    if (typeof traduzirFormularios === 'function') traduzirFormularios();
  }

  window.fecharFormModal = function() {
    var overlay = document.getElementById(OVERLAY_ID);
    if (window._formModal) {
      var fm = window._formModal;
      if (fm.prox) fm.pai.insertBefore(fm.form, fm.prox);
      else if (fm.pai) fm.pai.appendChild(fm.form);
      fm.form.style.display = fm.antes || '';
      if (fm.oculto) fm.form.classList.add('hidden');
      window._formModal = null;
    }
    if (overlay) overlay.style.display = 'none';
    document.body.style.overflow = '';
  };

  // Aliases: qualquer chamada antiga cai no mesmo sistema
  window.abrirFormModal = abrirForm;
  window.toggleForm = abrirForm;
  window.fecharModalForm = window.fecharFormModal;

  // Re-aplica após o load para vencer qualquer redefinição posterior em outros arquivos
  function reinstalar() {
    window.abrirFormModal = abrirForm;
    window.toggleForm = abrirForm;
    window.fecharModalForm = window.fecharFormModal;
  }
  if (document.readyState === 'complete') reinstalar();
  else window.addEventListener('load', reinstalar);
})();

// ===== INJEÇÃO FINAL: compatibilidade_equipes nos 14 idiomas (não sobrescreve nada) =====
(function(){
  if (!window.PRODUTOS_TRAD) window.PRODUTOS_TRAD = {};
  var NOMES = {
    pt:"Compatibilidade de Equipes (RH)",
    en:"Team Compatibility (HR)",
    es:"Compatibilidad de Equipos (RRHH)",
    it:"Compatibilità di Squadre (HR)",
    fr:"Compatibilité des Équipes (RH)",
    de:"Teamkompatibilität (HR)",
    ja:"チーム相性（人事）",
    zh:"团队兼容性（人力资源）",
    ru:"Совместимость команд (HR)",
    he:"תאימות צוות",
    ar:"توافق الفريق",
    id:"Kompatibilitas Tim (HR)",
    tr:"Ekip Uyumu (İK)",
    vi:"Tương Hợp Đội Nhóm (Nhân sự)"
  };
  for (var l in NOMES) {
    if (!window.PRODUTOS_TRAD[l]) window.PRODUTOS_TRAD[l] = {};
    window.PRODUTOS_TRAD[l].compatibilidade_equipes = NOMES[l];
  }
})();

/* ===== FUNIL ÚNICO: qualquer caminho de abertura passa pelo renderizador ===== */
(function () {
  function instalar() {
    var orig = window.toggleForm;
    if (typeof orig !== 'function' || orig._coletaFunil) return false;
    window.toggleForm = function (formId) {
      var slug = String(formId || '').replace(/^form-/, '');
      if (window.PRODUTO_UI && window.PRODUTO_UI[slug] && typeof window.abrirColeta === 'function') {
        var _est = document.getElementById('form-' + slug);
        if (_est) _est.style.display = 'none';
        window.abrirColeta(slug, { origem: 'card' });
        var _est = document.getElementById('form-' + slug);
        if (_est) _est.style.display = 'none';
        return;
      }
      return orig.apply(this, arguments);
    };
    window.toggleForm._coletaFunil = true;
    console.info('[coleta] funil instalado sobre toggleForm');
    return true;
  }
  window.addEventListener('load', function () { setTimeout(instalar, 0); });
  var t = setInterval(function () { if (instalar()) clearInterval(t); }, 200);
  setTimeout(function () { clearInterval(t); }, 6000);
})();

/* ===== NEUTRALIZADOR: desativa os formulários estáticos dos 7 da IA ===== */
/* Não remove do DOM (evita quebrar onclick antigo); apenas oculta e marca.
   Urna, eleitoral e os demais ficam intactos: têm campos próprios que o
   PRODUTO_UI ainda não cobre. */
(function () {
  var SO_DINAMICO = ["nome_pet", "nickname", "nome_dominio", "nome_canal",
                     "nome_equipe", "nome_projeto", "nome_evento"];
  function varrer() {
    if (!window.PRODUTO_UI || typeof window.abrirColeta !== 'function') return 0;
    var n = 0;
    for (var i = 0; i < SO_DINAMICO.length; i++) {
      var slug = SO_DINAMICO[i];
      if (!window.PRODUTO_UI[slug]) continue;
      var f = document.getElementById('form-' + slug);
      if (f && f.getAttribute('data-neutralizado') !== '1') {
        f.setAttribute('data-neutralizado', '1');
        f.style.display = 'none';
        n++;
      }
    }
    return n;
  }
  function ciclo() {
    var n = varrer();
    if (n) console.info('[coleta] formulários estáticos neutralizados:', n);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { setTimeout(ciclo, 400); });
  } else { setTimeout(ciclo, 400); }
  /* cobre os partials injetados por fetch */
  var t = setInterval(ciclo, 500);
  setTimeout(function () { clearInterval(t); }, 8000);
  window.neutralizarFormEstaticos = varrer;
})();

/* ===== ENERGIA/TIPO/SEXO — DELEGAÇÃO GLOBAL (à prova de re-render) ===== */
(function () {
  if (window._coletaDelegacao) return;
  window._coletaDelegacao = true;

  function marcar(box, seletor, alvo) {
    if (!box) return;
    var itens = box.querySelectorAll(seletor);
    for (var i = 0; i < itens.length; i++) itens[i].classList.remove('selecionada');
    alvo.classList.add('selecionada');
  }

  document.addEventListener('click', function (ev) {
    var alvo = ev.target;
    if (!alvo || typeof alvo.closest !== 'function') return;

    /* --- ENERGIA --- */
    var bE = alvo.closest('#coletaEnergia .energia-btn');
    if (bE) {
      var box = document.getElementById('coletaEnergia');
      marcar(box, '.energia-btn', bE);
      var n = bE.getAttribute('data-energia') || String(bE.textContent || '').trim();
      if (box) box.setAttribute('data-energia', n);
      if (window._coleta) window._coleta.energia = n;
      console.log('[coleta] energia =', n);
      return;
    }

    /* --- TIPO --- */
    var bT = alvo.closest('#coletaTipo button');
    if (bT) {
      marcar(document.getElementById('coletaTipo'), 'button', bT);
      if (window._coleta) window._coleta.tipo = bT.getAttribute('data-tipo') || '';
      console.log('[coleta] tipo =', window._coleta && window._coleta.tipo);
      return;
    }

    /* --- SEXO --- */
    var bS = alvo.closest('#coletaSexo button');
    if (bS) {
      marcar(document.getElementById('coletaSexo'), 'button', bS);
      if (window._coleta) window._coleta.sexo = bS.getAttribute('data-sexo') || '';
      console.log('[coleta] sexo =', window._coleta && window._coleta.sexo);
      return;
    }
  }, true);

  console.log('[coleta] delegação de energia/tipo/sexo instalada');
})();

/* ===== ENVIO DEFINITIVO — intercepta o Confirmar e monta a URL completa ===== */
(function () {
  if (window._envioDefinitivo) return;
  window._envioDefinitivo = true;

  function val(el) { return el ? String(el.value || '').trim() : ''; }
  function at(el, a) { return el ? (el.getAttribute(a) || '') : ''; }

  document.addEventListener('click', function (ev) {
    var alvo = ev.target;
    if (!alvo || typeof alvo.closest !== 'function') return;

    var b = alvo.closest('#coletaConfirmar, #coletaOk');
    if (!b) return;

    ev.preventDefault();
    ev.stopImmediatePropagation();

    var c    = window._coleta || {};
    var prod = c.produto || '';
    var lang = c.lang || 'pt';
    var ui   = (window.PRODUTO_UI && window.PRODUTO_UI[prod]) || {};

    if (!prod) { console.error('[envio] produto indefinido'); return; }

    var nomes = [];
    for (var i = 1; i <= (ui.nomes || 0); i++) {
      var v = val(document.getElementById('coletaNome' + i));
      if (!v) break;
      nomes.push(v);
    }
    if (!nomes.length && (ui.nomes || 0) > 0) {
      var t = (window.translations && translations[lang]) || {};
      alert(t.preencha_dado || 'Preencha o dado solicitado.');
      return;
    }
    if (ui.nasc && !val(document.getElementById('coletaNasc'))) {
      var t2 = (window.translations && translations[lang]) || {};
      alert(t2.preencha_dados || 'Preencha nome e data de nascimento primeiro.');
      return;
    }

    /* energia: a escolha real vence o botão ideal */
    var bE = document.querySelector('#coletaEnergia .energia-btn.selecionada:not(.ideal)');
    var bT = document.querySelector('#coletaTipo button.selecionada');
    var bS = document.querySelector('#coletaSexo button.selecionada');

    var energia = (c.energia !== undefined && c.energia !== null && c.energia !== '') ? c.energia
                : at(bE, 'data-energia')
                || at(document.getElementById('coletaEnergia'), 'data-energia');
    var tipo    = at(bT, 'data-tipo');
    var sexo    = at(bS, 'data-sexo');

    var qs = 'lang=' + encodeURIComponent(lang)
           + '&produto=' + encodeURIComponent(prod)
           + '&dado=' + encodeURIComponent(nomes[0]);
    if (nomes[1]) qs += '&dado2=' + encodeURIComponent(nomes[1]);
    if (nomes[2]) qs += '&dado3=' + encodeURIComponent(nomes[2]);
    /* ELEITORAL (10/12): o produto trabalha com NUMERO. O que o cliente
       digita vai como numero_existente/2/3, que e o campo que o servidor e o
       PDF leem. Vai tambem em dado* para nao quebrar rota antiga. */
    if (ui.numero) {
      var _nums = [];
      for (var k = 0; k < nomes.length; k++) {
        var _sN = String(nomes[k] || '').replace(/\D+/g, '');
        if (_sN) _nums.push(_sN);
      }
      if (!_nums.length) {
        var tN = (window.translations && translations[lang]) || {};
        alert(tN.preencher_numeros || 'Informe o número.');
        return;
      }
      if (_nums[0]) qs += '&numero_existente=' + encodeURIComponent(_nums[0]);
      if (_nums[1]) qs += '&numero_existente2=' + encodeURIComponent(_nums[1]);
      if (_nums[2]) qs += '&numero_existente3=' + encodeURIComponent(_nums[2]);
      nomes = _nums;
    }
    qs += '&nome=' + encodeURIComponent(nomes[0]);
    var _nascD = val(document.getElementById('coletaNasc'));
    if (_nascD) {
      /* o campo recebe dd/mm/aaaa; o servidor le ISO. Sem esta conversao o
         checkout recebia '15/03/1985' e recusava a data. */
      var _nascISO = (typeof converterData === 'function') ? converterData(_nascD) : _nascD;
      if (!_nascISO) {
        var t3 = (window.translations && translations[lang]) || {};
        alert(t3.data_invalida || 'Data de nascimento inválida. Use DD/MM/AAAA.');
        return;
      }
      qs += '&nascimento=' + encodeURIComponent(_nascISO);
    }
    if (energia) qs += '&energia=' + encodeURIComponent(energia);
    if (tipo)    qs += '&tipo='    + encodeURIComponent(tipo);
    if (sexo)    qs += '&sexo='    + encodeURIComponent(sexo);

    console.log('[envio] URL:', qs);

    document.querySelectorAll('.modal-overlay').forEach(function (o) {
      o.style.display = 'none';
      o.classList.remove('active');
    });

    window.location.href = '/criar-checkout?' + qs;
  }, true);

  console.log('[envio] definitivo instalado');
})();

/* ===== BOOTSTRAP: garante a grade de energias montada ===== */
(function(){
  function tentar(n){
    var box = document.getElementById('energiasGrid');
    if (box && box.children.length === 0 && typeof montarEnergias === 'function') {
      try { montarEnergias(); } catch(e){ console.warn('[energias]', e); }
    }
    if (n > 0) setTimeout(function(){ tentar(n-1); }, 300);
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function(){ tentar(6); });
  } else {
    tentar(6);
  }
})();
