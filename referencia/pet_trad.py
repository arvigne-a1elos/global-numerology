# -*- coding: utf-8 -*-
"""PET_TRAD — resposta do Nome do Pet por energia, nos 14 idiomas.

REGRA DAS ENERGIAS MESTRAS (a que o Antonio fixou):
  O mestre NAO substitui o numero final. Reduz-se ate o final e explica-se o
  final; se o numero for mestre, explica-se TAMBEM a energia do mestre.
  Por isso as chaves 11, 22 e 33 seguem os textos do 2, 4 e 6 — o campo
  `base` diz qual, e o `longo` do mestre acrescenta o que aquele grau tem
  de proprio.

D-11: vocabulario biologico e tecnico. Comportamento animal observavel com
humanos. Nunca doutrinario.

Estrutura:
  PET_TRAD[idioma][energia] = {"curto": str, "longo": str, "base": int|None}

CURTO -> uma linha. Aparece em toda linha da tabela.
LONGO -> paragrafo. Aparece quando o nome ATINGE aquela energia.
"""

LANGS = ["pt", "en", "es", "it", "fr", "de", "ja", "zh", "ru", "he", "ar", "id", "tr", "vi"]

PET_TRAD = {
# ---------------------------------------------------------------- PORTUGUÊS
"pt": {
 1: {"curto": "Iniciativa e curiosidade",
     "longo": "Animal que investiga o ambiente antes de agir e aprende por tentativa própria. Responde melhor a um dono que oferece novidade do que a uma rotina fixa.", "base": None},
 2: {"curto": "Vínculo e sensibilidade",
     "longo": "Animal que acompanha o dono de perto e percebe mudança de humor antes de qualquer sinal claro. Precisa de presença constante; ausência prolongada desregula.", "base": None},
 3: {"curto": "Vivacidade e presença",
     "longo": "Animal que chama atenção e ocupa espaço. Late, emite sons que nos chamam a atenção ou procura o dono para iniciar interação. Aprende rápido e cansa rápido.", "base": None},
 4: {"curto": "Rotina e território",
     "longo": "Animal que organiza o dia por horário: comida, passeio e descanso no mesmo período. Muda de humor com mudança de ambiente ou de móveis.", "base": None},
 5: {"curto": "Afeto e carência",
     "longo": "Animal que busca contato físico e pede colo. Senta perto, encosta e acompanha o dono de cômodo em cômodo. Pode apresentar ansiedade quando fica só.", "base": None},
 6: {"curto": "Cuidado e convivência",
     "longo": "Animal que agrupa. Cuida dos filhotes e dos membros mais velhos do grupo, e estranha quando um deles falta. Ajusta o comportamento às pessoas da casa.", "base": None},
 7: {"curto": "Observação e reserva",
     "longo": "Animal que observa antes de confiar. Escolhe uma pessoa de referência e evita visitas. Precisa de tempo para aceitar contato, e recua se for forçado.", "base": None},
 8: {"curto": "Território e proteção",
     "longo": "Animal que marca território e reage a estranhos. Guarda a casa, o portão ou o carro. Precisa de hierarquia clara e trabalho de obediência desde filhote.", "base": None},
 9: {"curto": "Serenidade e companhia",
     "longo": "Animal calmo, de pouca reação a barulho e movimento. Aceita visitas e outros animais sem confronto. Costuma ser escolhido para convivência com crianças e idosos.", "base": None},
 11: {"curto": "Companheirismo e parceria",
      "longo": "Reduz-se ao 2: vínculo e sensibilidade. O grau 11 acrescenta intensidade — a ligação com o dono é o eixo do comportamento, e separação provoca desregulação mais forte que a média.", "base": 2},
 22: {"curto": "Guarda e estrutura",
      "longo": "Reduz-se ao 4: rotina e território. O grau 22 acrescenta escala — assume a proteção de um espaço grande ou de um grupo inteiro, e precisa de tarefa para manter equilíbrio.", "base": 4},
 33: {"curto": "Proteção do grupo",
      "longo": "Reduz-se ao 6: cuidado e convivência. O grau 33 acrescenta entrega — cuida de todos os membros do grupo ao mesmo tempo, e adoece de estresse se o grupo se desfaz.", "base": 6},
},
# ---------------------------------------------------------------- INGLÊS
"en": {
 1: {"curto": "Initiative and curiosity",
     "longo": "An animal that inspects its surroundings before acting and learns by its own attempts. Does better with an owner who offers novelty than with a fixed routine.", "base": None},
 2: {"curto": "Bond and sensitivity",
     "longo": "An animal that follows its owner closely and notices a change of mood before any clear signal. Needs constant presence; long absence unsettles it.", "base": None},
 3: {"curto": "Liveliness and presence",
     "longo": "An animal that draws attention and takes up space. Barks, makes sounds that call our attention or seeks the owner out to start interaction. Learns fast and tires fast.", "base": None},
 4: {"curto": "Routine and territory",
     "longo": "An animal that organizes the day by clock: food, walk and rest at the same hours. Its mood shifts when the space or the furniture changes.", "base": None},
 5: {"curto": "Affection and neediness",
     "longo": "An animal that seeks physical contact and asks to be held. Sits close, leans in and follows the owner from room to room. May show anxiety when left alone.", "base": None},
 6: {"curto": "Care and companionship",
     "longo": "An animal that gathers the group. Cares for the young and the older members, and notices when one is missing. Adjusts its behaviour to the people of the house.", "base": None},
 7: {"curto": "Observation and reserve",
     "longo": "An animal that watches before trusting. Chooses one reference person and avoids visitors. Needs time to accept contact, and backs away if forced.", "base": None},
 8: {"curto": "Territory and protection",
     "longo": "An animal that marks territory and reacts to strangers. Guards the house, the gate or the car. Needs a clear hierarchy and obedience work from puppyhood.", "base": None},
 9: {"curto": "Serenity and company",
     "longo": "A calm animal, little moved by noise or movement. Accepts visitors and other animals without conflict. Often chosen for living with children and the elderly.", "base": None},
 11: {"curto": "Companionship and partnership",
      "longo": "Reduces to 2: bond and sensitivity. The 11 adds intensity — the tie to the owner is the axis of its behaviour, and separation causes stronger upset than average.", "base": 2},
 22: {"curto": "Guard and structure",
      "longo": "Reduces to 4: routine and territory. The 22 adds scale — it takes on protecting a large space or a whole group, and needs a task to stay balanced.", "base": 4},
 33: {"curto": "Protection of the group",
      "longo": "Reduces to 6: care and companionship. The 33 adds giving — it looks after every member of the group at once, and falls ill from stress if the group breaks up.", "base": 6},
},
# ---------------------------------------------------------------- ESPANHOL
"es": {
 1: {"curto": "Iniciativa y curiosidad",
     "longo": "Animal que investiga el entorno antes de actuar y aprende por ensayo propio. Responde mejor a un dueño que ofrece novedad que a una rutina fija.", "base": None},
 2: {"curto": "Vínculo y sensibilidad",
     "longo": "Animal que sigue al dueño de cerca y nota el cambio de ánimo antes de cualquier señal clara. Necesita presencia constante; la ausencia prolongada lo desregula.", "base": None},
 3: {"curto": "Viveza y presencia",
     "longo": "Animal que llama la atención y ocupa espacio. Ladra, emite sonidos que nos llaman la atención o busca al dueño para iniciar interacción. Aprende rápido y se cansa rápido.", "base": None},
 4: {"curto": "Rutina y territorio",
     "longo": "Animal que organiza el día por horario: comida, paseo y descanso en el mismo período. Cambia de ánimo con el cambio de ambiente o de muebles.", "base": None},
 5: {"curto": "Afecto y apego",
     "longo": "Animal que busca contacto físico y pide regazo. Se sienta cerca, se apoya y sigue al dueño de habitación en habitación. Puede mostrar ansiedad al quedarse solo.", "base": None},
 6: {"curto": "Cuidado y convivencia",
     "longo": "Animal que agrupa. Cuida de las crías y de los miembros mayores del grupo, y extraña cuando falta uno. Ajusta su conducta a las personas de la casa.", "base": None},
 7: {"curto": "Observación y reserva",
     "longo": "Animal que observa antes de confiar. Elige a una persona de referencia y evita las visitas. Necesita tiempo para aceptar contacto, y retrocede si lo fuerzan.", "base": None},
 8: {"curto": "Territorio y protección",
     "longo": "Animal que marca territorio y reacciona a los extraños. Guarda la casa, la puerta o el coche. Necesita jerarquía clara y trabajo de obediencia desde cachorro.", "base": None},
 9: {"curto": "Serenidad y compañía",
     "longo": "Animal tranquilo, de poca reacción al ruido y al movimiento. Acepta visitas y otros animales sin conflicto. Suele elegirse para convivir con niños y ancianos.", "base": None},
 11: {"curto": "Compañerismo y alianza",
      "longo": "Se reduce al 2: vínculo y sensibilidad. El grado 11 añade intensidad — el lazo con el dueño es el eje de su conducta, y la separación provoca desregulación más fuerte que la media.", "base": 2},
 22: {"curto": "Guarda y estructura",
      "longo": "Se reduce al 4: rutina y territorio. El grado 22 añade escala — asume la protección de un espacio grande o de un grupo entero, y necesita tarea para mantenerse equilibrado.", "base": 4},
 33: {"curto": "Protección del grupo",
      "longo": "Se reduce al 6: cuidado y convivencia. El grado 33 añade entrega — cuida de todos los miembros del grupo a la vez, y enferma de estrés si el grupo se deshace.", "base": 6},
},
# ---------------------------------------------------------------- ITALIANO
"it": {
 1: {"curto": "Iniziativa e curiosità",
     "longo": "Animale che ispeziona l'ambiente prima di agire e impara per tentativi propri. Risponde meglio a un padrone che offre novità che a una routine fissa.", "base": None},
 2: {"curto": "Legame e sensibilità",
     "longo": "Animale che segue il padrone da vicino e nota il cambio d'umore prima di qualsiasi segnale chiaro. Ha bisogno di presenza costante; l'assenza prolungata lo scompensa.", "base": None},
 3: {"curto": "Vivacità e presenza",
     "longo": "Animale che attira l'attenzione e occupa spazio. Abbaia, emette suoni che ci richiamano l'attenzione o cerca il padrone per iniziare l'interazione. Impara in fretta e si stanca in fretta.", "base": None},
 4: {"curto": "Routine e territorio",
     "longo": "Animale che organizza la giornata per orario: cibo, passeggiata e riposo nello stesso periodo. Cambia umore se cambia l'ambiente o i mobili.", "base": None},
 5: {"curto": "Affetto e bisogno",
     "longo": "Animale che cerca contatto fisico e chiede il grembo. Si siede vicino, si appoggia e segue il padrone di stanza in stanza. Può mostrare ansia quando resta solo.", "base": None},
 6: {"curto": "Cura e convivenza",
     "longo": "Animale che raduna. Si prende cura dei cuccioli e dei membri anziani del gruppo, e soffre quando ne manca uno. Adatta il comportamento alle persone di casa.", "base": None},
 7: {"curto": "Osservazione e riservatezza",
     "longo": "Animale che osserva prima di fidarsi. Sceglie una persona di riferimento ed evita le visite. Ha bisogno di tempo per accettare il contatto, e indietreggia se forzato.", "base": None},
 8: {"curto": "Territorio e protezione",
     "longo": "Animale che marca il territorio e reagisce agli estranei. Custodisce la casa, il cancello o l'auto. Ha bisogno di gerarchia chiara e di obbedienza fin da cucciolo.", "base": None},
 9: {"curto": "Serenità e compagnia",
     "longo": "Animale calmo, poco reattivo a rumore e movimento. Accetta visite e altri animali senza conflitto. Spesso scelto per la convivenza con bambini e anziani.", "base": None},
 11: {"curto": "Compagnia e alleanza",
      "longo": "Si riduce al 2: legame e sensibilità. Il grado 11 aggiunge intensità — il legame con il padrone è l'asse del comportamento, e la separazione provoca scompenso più forte della media.", "base": 2},
 22: {"curto": "Guardia e struttura",
      "longo": "Si riduce al 4: routine e territorio. Il grado 22 aggiunge scala — assume la protezione di uno spazio grande o di un gruppo intero, e ha bisogno di un compito per restare equilibrato.", "base": 4},
 33: {"curto": "Protezione del gruppo",
      "longo": "Si riduce al 6: cura e convivenza. Il grado 33 aggiunge dedizione — accudisce tutti i membri del gruppo insieme, e si ammala di stress se il gruppo si disfa.", "base": 6},
},
# ---------------------------------------------------------------- FRANCÊS
"fr": {
 1: {"curto": "Initiative et curiosité",
     "longo": "Animal qui inspecte l'environnement avant d'agir et apprend par ses propres essais. Réagit mieux à un maître qui propose de la nouveauté qu'à une routine fixe.", "base": None},
 2: {"curto": "Attachement et sensibilité",
     "longo": "Animal qui suit son maître de près et perçoit un changement d'humeur avant tout signe clair. A besoin d'une présence constante ; l'absence prolongée le déstabilise.", "base": None},
 3: {"curto": "Vivacité et présence",
     "longo": "Animal qui attire l'attention et occupe l'espace. Aboie, émet des sons qui attirent notre attention ou cherche son maître pour engager l'interaction. Apprend vite et se fatigue vite.", "base": None},
 4: {"curto": "Routine et territoire",
     "longo": "Animal qui organise sa journée à l'heure : repas, promenade et repos aux mêmes moments. Son humeur change avec l'environnement ou le déplacement des meubles.", "base": None},
 5: {"curto": "Affection et besoin",
     "longo": "Animal qui cherche le contact physique et réclame les bras. Se couche près, s'appuie et suit son maître de pièce en pièce. Peut montrer de l'anxiété quand il reste seul.", "base": None},
 6: {"curto": "Soin et cohabitation",
     "longo": "Animal qui rassemble. Prend soin des petits et des membres âgés du groupe, et remarque l'absence de l'un d'eux. Adapte son comportement aux personnes de la maison.", "base": None},
 7: {"curto": "Observation et réserve",
     "longo": "Animal qui observe avant de faire confiance. Choisit une personne de référence et évite les visites. A besoin de temps pour accepter le contact, et recule si on le force.", "base": None},
 8: {"curto": "Territoire et protection",
     "longo": "Animal qui marque son territoire et réagit aux étrangers. Garde la maison, le portail ou la voiture. A besoin d'une hiérarchie claire et d'obéissance dès le plus jeune âge.", "base": None},
 9: {"curto": "Sérénité et compagnie",
     "longo": "Animal calme, peu réactif au bruit et au mouvement. Accepte les visites et les autres animaux sans conflit. Souvent choisi pour vivre avec des enfants et des personnes âgées.", "base": None},
 11: {"curto": "Compagnonnage et alliance",
      "longo": "Se réduit au 2 : attachement et sensibilité. Le degré 11 ajoute de l'intensité — le lien au maître est l'axe du comportement, et la séparation provoque un trouble plus fort que la moyenne.", "base": 2},
 22: {"curto": "Garde et structure",
      "longo": "Se réduit au 4 : routine et territoire. Le degré 22 ajoute l'échelle — il assume la protection d'un grand espace ou d'un groupe entier, et a besoin d'une tâche pour rester équilibré.", "base": 4},
 33: {"curto": "Protection du groupe",
      "longo": "Se réduit au 6 : soin et cohabitation. Le degré 33 ajoute le don — il veille sur tous les membres du groupe à la fois, et tombe malade de stress si le groupe se défait.", "base": 6},
},
# ---------------------------------------------------------------- ALEMÃO
"de": {
 1: {"curto": "Initiative und Neugier",
     "longo": "Ein Tier, das die Umgebung prüft, bevor es handelt, und durch eigene Versuche lernt. Kommt mit einem Halter besser zurecht, der Neues bietet, als mit fester Routine.", "base": None},
 2: {"curto": "Bindung und Feingefühl",
     "longo": "Ein Tier, das seinem Halter dicht folgt und Stimmungsschwankungen vor jedem klaren Signal bemerkt. Braucht ständige Nähe; lange Abwesenheit bringt es aus dem Gleichgewicht.", "base": None},
 3: {"curto": "Lebhaftigkeit und Präsenz",
     "longo": "Ein Tier, das Aufmerksamkeit zieht und Raum einnimmt. Bellt, gibt Laute von sich, die unsere Aufmerksamkeit erregen, oder sucht den Halter, um Kontakt zu beginnen. Lernt schnell und ermüdet schnell.", "base": None},
 4: {"curto": "Routine und Revier",
     "longo": "Ein Tier, das den Tag nach der Uhr ordnet: Futter, Spaziergang und Ruhe zur gleichen Zeit. Die Stimmung ändert sich mit der Umgebung oder der Stellung der Möbel.", "base": None},
 5: {"curto": "Zuneigung und Anhänglichkeit",
     "longo": "Ein Tier, das Körperkontakt sucht und auf den Schoß will. Sitzt nah, lehnt sich an und folgt dem Halter von Raum zu Raum. Kann Angst zeigen, wenn es allein bleibt.", "base": None},
 6: {"curto": "Fürsorge und Zusammenleben",
     "longo": "Ein Tier, das die Gruppe zusammenhält. Kümmert sich um Junge und ältere Mitglieder und merkt, wenn eines fehlt. Passt sein Verhalten den Menschen im Haus an.", "base": None},
 7: {"curto": "Beobachtung und Zurückhaltung",
     "longo": "Ein Tier, das beobachtet, bevor es vertraut. Wählt eine Bezugsperson und meidet Besuch. Braucht Zeit, um Kontakt zuzulassen, und weicht zurück, wenn man es zwingt.", "base": None},
 8: {"curto": "Revier und Schutz",
     "longo": "Ein Tier, das sein Revier markiert und auf Fremde reagiert. Bewacht Haus, Tor oder Auto. Braucht klare Rangordnung und Gehorsamsarbeit von klein auf.", "base": None},
 9: {"curto": "Gelassenheit und Gesellschaft",
     "longo": "Ein ruhiges Tier, wenig bewegt von Lärm und Bewegung. Akzeptiert Besuch und andere Tiere ohne Konflikt. Wird oft für das Zusammenleben mit Kindern und alten Menschen gewählt.", "base": None},
 11: {"curto": "Gefährtenschaft und Bündnis",
      "longo": "Reduziert sich auf 2: Bindung und Feingefühl. Die Stufe 11 fügt Intensität hinzu — die Bindung zum Halter ist die Achse des Verhaltens, und Trennung verursacht stärkere Verstörung als üblich.", "base": 2},
 22: {"curto": "Wache und Struktur",
      "longo": "Reduziert sich auf 4: Routine und Revier. Die Stufe 22 fügt Maßstab hinzu — es übernimmt den Schutz eines großen Raums oder einer ganzen Gruppe und braucht eine Aufgabe, um im Gleichgewicht zu bleiben.", "base": 4},
 33: {"curto": "Schutz der Gruppe",
      "longo": "Reduziert sich auf 6: Fürsorge und Zusammenleben. Die Stufe 33 fügt Hingabe hinzu — es sorgt für alle Mitglieder der Gruppe zugleich und wird durch Stress krank, wenn die Gruppe zerfällt.", "base": 6},
},
# ---------------------------------------------------------------- JAPONÊS
"ja": {
 1: {"curto": "主導性と好奇心",
     "longo": "行動する前に周囲を確かめ、自分で試して覚える動物。決まった習慣より、新しいものを与える飼い主によく応える。", "base": None},
 2: {"curto": "絆と繊細さ",
     "longo": "飼い主の近くを離れず、はっきりした兆候より先に気分の変化を察する動物。常にそばにいることを必要とし、長い不在で調子を崩す。", "base": None},
 3: {"curto": "活発さと存在感",
     "longo": "注目を集め、場所を占める動物。鳴いたり、私たちの注意を引く声を出したりして飼い主に働きかける。覚えるのも早く、飽きるのも早い。", "base": None},
 4: {"curto": "習慣と縄張り",
     "longo": "一日を時間で区切る動物。食事、散歩、休息が同じ時間帯になる。環境や家具の配置が変わると機嫌が変わる。", "base": None},
 5: {"curto": "愛情と甘え",
     "longo": "体の接触を求め、抱っこをねだる動物。そばに座り、寄りかかり、部屋から部屋へ飼い主を追う。ひとりになると不安を示すことがある。", "base": None},
 6: {"curto": "世話と共生",
     "longo": "群れをまとめる動物。子や年上の仲間を気づかい、一頭いないと気にする。家の人の様子に合わせて振る舞いを変える。", "base": None},
 7: {"curto": "観察と慎重さ",
     "longo": "信じる前に観察する動物。決まった一人を選び、来客を避ける。接触を受け入れるのに時間がかかり、無理に迫ると後ずさる。", "base": None},
 8: {"curto": "縄張りと守り",
     "longo": "縄張りを示し、見知らぬ人に反応する動物。家、門、車を守る。明確な上下関係と、子犬の頃からのしつけを必要とする。", "base": None},
 9: {"curto": "穏やかさと同伴",
     "longo": "音や動きに反応の少ない穏やかな動物。来客や他の動物を争わずに受け入れる。子どもや高齢者との暮らしに選ばれやすい。", "base": None},
 11: {"curto": "相棒と協働",
      "longo": "2に還元される。絆と繊細さ。11の段階は強度を加える。飼い主との結びつきが行動の軸になり、分離は平均より強い動揺を招く。", "base": 2},
 22: {"curto": "守護と構造",
      "longo": "4に還元される。習慣と縄張り。22の段階は規模を加える。広い場所や群れ全体の保護を引き受け、課題がないと均衡を失う。", "base": 4},
 33: {"curto": "群れの保護",
      "longo": "6に還元される。世話と共生。33の段階は献身を加える。群れの全員を同時に気づかい、群れが崩れるとストレスで体調を崩す。", "base": 6},
},
# ---------------------------------------------------------------- CHINÊS
"zh": {
 1: {"curto": "主动与好奇",
     "longo": "行动前先探查环境、靠亲自尝试学习的动物。比起固定作息，更适合能带来新鲜事物的主人。", "base": None},
 2: {"curto": "依恋与细腻",
     "longo": "紧跟主人、在任何明显信号之前就察觉情绪变化的动物。需要持续陪伴，长时间分离会使其失衡。", "base": None},
 3: {"curto": "活泼与存在感",
     "longo": "吸引注意、占据空间的动物。会叫，或发出引起我们注意的声音，或主动找主人互动。学得快，腻得也快。", "base": None},
 4: {"curto": "规律与领地",
     "longo": "按时间安排一天的动物：进食、散步、休息都在同一时段。环境改变或家具挪动会使其情绪变化。", "base": None},
 5: {"curto": "亲昵与依赖",
     "longo": "寻求身体接触、要求抱抱的动物。靠得很近、贴上来，跟着主人从一个房间到另一个房间。独处时可能表现焦虑。", "base": None},
 6: {"curto": "照料与共处",
     "longo": "把群体聚在一起的动物。照顾幼崽和年长成员，少了一个就会不安。会随家中的人调整行为。", "base": None},
 7: {"curto": "观察与克制",
     "longo": "信任之前先观察的动物。选定一个人作为依靠，回避来客。需要时间接受接触，被强逼就后退。", "base": None},
 8: {"curto": "领地与守护",
     "longo": "标记领地、对陌生人反应的动物。看守房子、大门或汽车。需要明确的等级和从幼犬开始的服从训练。", "base": None},
 9: {"curto": "平静与陪伴",
     "longo": "性情平和，对声响和走动反应很小的动物。接受来客和其他动物而不冲突。常被选来与孩子和老人同住。", "base": None},
 11: {"curto": "伙伴与同行",
      "longo": "还原为2：依恋与细腻。11这一级增加强度——与主人的联结成为行为主轴，分离造成的失衡比一般更强。", "base": 2},
 22: {"curto": "守卫与结构",
      "longo": "还原为4：规律与领地。22这一级增加规模——承担大片空间或整个群体的保护，没有任务就会失去平衡。", "base": 4},
 33: {"curto": "群体的保护",
      "longo": "还原为6：照料与共处。33这一级增加奉献——同时照看群体中的每一个成员，群体瓦解就会因压力而生病。", "base": 6},
},
# ---------------------------------------------------------------- RUSSO
"ru": {
 1: {"curto": "Инициатива и любопытство",
     "longo": "Животное, которое обследует обстановку прежде чем действовать и учится на собственных попытках. Лучше отвечает хозяину, который предлагает новое, чем твёрдому распорядку.", "base": None},
 2: {"curto": "Привязанность и чуткость",
     "longo": "Животное, которое держится рядом и замечает смену настроения раньше любого явного знака. Нуждается в постоянном присутствии; долгая разлука выбивает его из колеи.", "base": None},
 3: {"curto": "Живость и присутствие",
     "longo": "Животное, которое привлекает внимание и занимает место. Лает, издаёт звуки, привлекающие наше внимание, или само ищет хозяина для общения. Быстро учится и быстро устаёт.", "base": None},
 4: {"curto": "Распорядок и территория",
     "longo": "Животное, которое строит день по часам: еда, прогулка и отдых в одно и то же время. Настроение меняется при смене обстановки или расстановки мебели.", "base": None},
 5: {"curto": "Ласка и потребность в тепле",
     "longo": "Животное, которое ищет телесный контакт и просится на руки. Садится рядом, прижимается и ходит за хозяином из комнаты в комнату. Может тревожиться в одиночестве.", "base": None},
 6: {"curto": "Забота и совместная жизнь",
     "longo": "Животное, которое собирает группу. Заботится о детёнышах и старших членах и замечает, когда кого-то нет. Подстраивает поведение под людей в доме.", "base": None},
 7: {"curto": "Наблюдение и сдержанность",
     "longo": "Животное, которое наблюдает прежде чем довериться. Выбирает одного человека и избегает гостей. Нужно время, чтобы принять контакт, и отступает при нажиме.", "base": None},
 8: {"curto": "Территория и охрана",
     "longo": "Животное, которое метит территорию и реагирует на чужих. Охраняет дом, калитку или машину. Нуждается в ясной иерархии и послушании с щенячьего возраста.", "base": None},
 9: {"curto": "Спокойствие и общество",
     "longo": "Спокойное животное, слабо реагирующее на шум и движение. Принимает гостей и других животных без конфликта. Часто выбирают для жизни с детьми и пожилыми.", "base": None},
 11: {"curto": "Товарищество и союз",
      "longo": "Сводится к 2: привязанность и чуткость. Ступень 11 добавляет напряжённость — связь с хозяином становится осью поведения, и разлука вызывает более сильный срыв, чем обычно.", "base": 2},
 22: {"curto": "Охрана и структура",
      "longo": "Сводится к 4: распорядок и территория. Ступень 22 добавляет масштаб — берёт на себя защиту большого пространства или целой группы и нуждается в задаче для равновесия.", "base": 4},
 33: {"curto": "Защита группы",
      "longo": "Сводится к 6: забота и совместная жизнь. Ступень 33 добавляет самоотдачу — заботится обо всех членах группы сразу и заболевает от стресса, если группа распадается.", "base": 6},
},
# ---------------------------------------------------------------- HEBRAICO
"he": {
 1: {"curto": "יוזמה וסקרנות",
     "longo": "בעל חיים שבודק את הסביבה לפני שהוא פועל ולומד מניסיונות משלו. מגיב טוב יותר לבעלים שמציע חידוש מאשר לשגרה קבועה.", "base": None},
 2: {"curto": "קשר ורגישות",
     "longo": "בעל חיים שהולך צמוד לבעלים ומבחין בשינוי מצב רוח לפני כל סימן ברור. זקוק לנוכחות מתמדת; היעדרות ממושכת מוציאה אותו משיווי משקל.", "base": None},
 3: {"curto": "תוססות ונוכחות",
     "longo": "בעל חיים שמושך תשומת לב ותופס מקום. נובח, משמיע קולות שמושכים את תשומת לבנו או מחפש את הבעלים כדי ליזום מגע. לומד מהר ומתעייף מהר.", "base": None},
 4: {"curto": "שגרה וטריטוריה",
     "longo": "בעל חיים שמארגן את היום לפי השעון: אוכל, טיול ומנוחה באותן שעות. מצב הרוח משתנה כשמשתנה הסביבה או סידור הרהיטים.", "base": None},
 5: {"curto": "חיבה ותלות",
     "longo": "בעל חיים שמחפש מגע גופני ומבקש חיבוק. מתיישב קרוב, נשען והולך אחרי הבעלים מחדר לחדר. עלול להראות חרדה כשהוא נשאר לבד.", "base": None},
 6: {"curto": "טיפול וחיים משותפים",
     "longo": "בעל חיים שמאחד את הקבוצה. דואג לגורים ולחברים המבוגרים ומבחין כשאחד חסר. מתאים את התנהגותו לאנשי הבית.", "base": None},
 7: {"curto": "התבוננות והסתייגות",
     "longo": "בעל חיים שמתבונן לפני שהוא בוטח. בוחר אדם אחד קבוע ומתרחק מאורחים. זקוק לזמן כדי לקבל מגע, ונסוג אם כופים עליו.", "base": None},
 8: {"curto": "טריטוריה והגנה",
     "longo": "בעל חיים שמסמן טריטוריה ומגיב לזרים. שומר על הבית, על השער או על הרכב. זקוק להיררכיה ברורה ולאילוף ציות מגיל גור.", "base": None},
 9: {"curto": "שלווה וחברות",
     "longo": "בעל חיים רגוע, שמגיב מעט לרעש ולתנועה. מקבל אורחים ובעלי חיים אחרים בלי עימות. נבחר לעיתים קרובות לחיים עם ילדים וקשישים.", "base": None},
 11: {"curto": "חברות ושותפות",
      "longo": "מצטמצם ל-2: קשר ורגישות. הדרגה 11 מוסיפה עוצמה — הקשר עם הבעלים הוא ציר ההתנהגות, והפרידה גורמת לערעור חזק מהרגיל.", "base": 2},
 22: {"curto": "שמירה ומבנה",
      "longo": "מצטמצם ל-4: שגרה וטריטוריה. הדרגה 22 מוסיפה קנה מידה — הוא מקבל על עצמו הגנה על מרחב גדול או על קבוצה שלמה, וזקוק למשימה כדי לשמור על איזון.", "base": 4},
 33: {"curto": "הגנת הקבוצה",
      "longo": "מצטמצם ל-6: טיפול וחיים משותפים. הדרגה 33 מוסיפה מסירות — דואג לכל חברי הקבוצה בבת אחת, וחולה מלחץ אם הקבוצה מתפרקת.", "base": 6},
},
# ---------------------------------------------------------------- ÁRABE
"ar": {
 1: {"curto": "المبادرة والفضول",
     "longo": "حيوان يفحص محيطه قبل أن يتصرف ويتعلم من محاولاته الخاصة. يستجيب أفضل لصاحب يقدم له الجديد من روتين ثابت.", "base": None},
 2: {"curto": "الارتباط والحساسية",
     "longo": "حيوان يلازم صاحبه عن قرب ويلاحظ تغير المزاج قبل أي إشارة واضحة. يحتاج إلى حضور دائم، والغياب الطويل يفقده التوازن.", "base": None},
 3: {"curto": "الحيوية والحضور",
     "longo": "حيوان يجذب الانتباه ويشغل مساحة. ينبح أو يصدر أصواتاً تجذب انتباهنا أو يبحث عن صاحبه ليبدأ التفاعل. يتعلم بسرعة ويتعب بسرعة.", "base": None},
 4: {"curto": "الروتين والإقليم",
     "longo": "حيوان ينظم يومه بالساعة: الطعام والتنزه والراحة في الأوقات نفسها. يتغير مزاجه بتغير المكان أو ترتيب الأثاث.", "base": None},
 5: {"curto": "المودة والحاجة",
     "longo": "حيوان يبحث عن التلامس ويطلب الحضن. يجلس قريباً ويتكئ ويتبع صاحبه من غرفة إلى غرفة. قد يظهر قلقاً عندما يبقى وحده.", "base": None},
 6: {"curto": "الرعاية والتعايش",
     "longo": "حيوان يجمع الجماعة. يرعى الصغار والأفراد الأكبر وينتبه عند غياب أحدهم. يوائم سلوكه مع أهل البيت.", "base": None},
 7: {"curto": "المراقبة والتحفظ",
     "longo": "حيوان يراقب قبل أن يثق. يختار شخصاً واحداً مرجعياً ويتجنب الزوار. يحتاج وقتاً لقبول التواصل، ويتراجع إذا أُجبر.", "base": None},
 8: {"curto": "الإقليم والحماية",
     "longo": "حيوان يحدد إقليمه ويتفاعل مع الغرباء. يحرس البيت أو البوابة أو السيارة. يحتاج إلى تسلسل واضح وإلى تدريب على الطاعة منذ الصغر.", "base": None},
 9: {"curto": "السكينة والصحبة",
     "longo": "حيوان هادئ، قليل التفاعل مع الضجيج والحركة. يقبل الزوار والحيوانات الأخرى دون صراع. غالباً ما يُختار للعيش مع الأطفال وكبار السن.", "base": None},
 11: {"curto": "الرفقة والشراكة",
      "longo": "يُختزل إلى 2: الارتباط والحساسية. الدرجة 11 تضيف شدة — الرابط مع الصاحب محور السلوك، والانفصال يحدث اضطراباً أقوى من المعتاد.", "base": 2},
 22: {"curto": "الحراسة والبنية",
      "longo": "يُختزل إلى 4: الروتين والإقليم. الدرجة 22 تضيف نطاقاً — يتولى حماية مساحة كبيرة أو جماعة كاملة، ويحتاج إلى مهمة ليحفظ توازنه.", "base": 4},
 33: {"curto": "حماية الجماعة",
      "longo": "يُختزل إلى 6: الرعاية والتعايش. الدرجة 33 تضيف العطاء — يرعى كل أفراد الجماعة في الوقت نفسه، ويمرض من التوتر إذا تفككت الجماعة.", "base": 6},
},
# ---------------------------------------------------------------- INDONÉSIO
"id": {
 1: {"curto": "Inisiatif dan rasa ingin tahu",
     "longo": "Hewan yang memeriksa sekeliling sebelum bertindak dan belajar dari percobaannya sendiri. Lebih responsif kepada pemilik yang memberi hal baru daripada rutinitas tetap.", "base": None},
 2: {"curto": "Ikatan dan kepekaan",
     "longo": "Hewan yang mengikuti pemiliknya dari dekat dan menyadari perubahan suasana hati sebelum ada tanda jelas. Butuh kehadiran tetap; perpisahan lama membuatnya tidak seimbang.", "base": None},
 3: {"curto": "Kegesitan dan kehadiran",
     "longo": "Hewan yang menarik perhatian dan memenuhi ruang. Menyalak, mengeluarkan suara yang menarik perhatian kita, atau mencari pemiliknya untuk memulai interaksi. Cepat belajar dan cepat bosan.", "base": None},
 4: {"curto": "Rutinitas dan wilayah",
     "longo": "Hewan yang mengatur hari menurut jam: makan, jalan, dan istirahat pada waktu yang sama. Suasana hatinya berubah bila ruang atau tata letak berubah.", "base": None},
 5: {"curto": "Kasih sayang dan kelekatan",
     "longo": "Hewan yang mencari sentuhan dan minta digendong. Duduk dekat, menyandarkan badan, dan mengikuti pemilik dari kamar ke kamar. Bisa cemas saat ditinggal sendirian.", "base": None},
 6: {"curto": "Perawatan dan kebersamaan",
     "longo": "Hewan yang menyatukan kelompok. Merawat anak dan anggota yang lebih tua, dan gelisah bila salah satunya tidak ada. Menyesuaikan perilaku dengan penghuni rumah.", "base": None},
 7: {"curto": "Pengamatan dan sikap menahan diri",
     "longo": "Hewan yang mengamati sebelum percaya. Memilih satu orang acuan dan menghindari tamu. Butuh waktu menerima sentuhan, dan mundur bila dipaksa.", "base": None},
 8: {"curto": "Wilayah dan perlindungan",
     "longo": "Hewan yang menandai wilayah dan bereaksi terhadap orang asing. Menjaga rumah, gerbang, atau mobil. Butuh hierarki jelas dan latihan kepatuhan sejak kecil.", "base": None},
 9: {"curto": "Ketenangan dan teman",
     "longo": "Hewan tenang, sedikit bereaksi terhadap suara dan gerakan. Menerima tamu dan hewan lain tanpa konflik. Sering dipilih untuk hidup dengan anak dan orang tua.", "base": None},
 11: {"curto": "Persahabatan dan kemitraan",
      "longo": "Direduksi menjadi 2: ikatan dan kepekaan. Tingkat 11 menambah intensitas — ikatan dengan pemilik menjadi poros perilaku, dan perpisahan menimbulkan gejolak lebih kuat dari biasanya.", "base": 2},
 22: {"curto": "Penjagaan dan struktur",
      "longo": "Direduksi menjadi 4: rutinitas dan wilayah. Tingkat 22 menambah skala — mengambil alih perlindungan ruang besar atau seluruh kelompok, dan butuh tugas agar tetap seimbang.", "base": 4},
 33: {"curto": "Perlindungan kelompok",
      "longo": "Direduksi menjadi 6: perawatan dan kebersamaan. Tingkat 33 menambah pengabdian — merawat semua anggota kelompok sekaligus, dan sakit karena stres bila kelompok bubar.", "base": 6},
},
# ---------------------------------------------------------------- TURCO
"tr": {
 1: {"curto": "Girişkenlik ve merak",
     "longo": "Harekete geçmeden önce çevreyi inceleyen ve kendi denemeleriyle öğrenen hayvan. Sabit bir rutinden çok yenilik sunan sahibe daha iyi uyum sağlar.", "base": None},
 2: {"curto": "Bağ ve hassasiyet",
     "longo": "Sahibini yakından takip eden ve ruh hali değişimini belirgin bir işaretten önce fark eden hayvan. Sürekli varlık ister; uzun ayrılık dengesini bozar.", "base": None},
 3: {"curto": "Canlılık ve varlık",
     "longo": "Dikkat çeken ve yer kaplayan hayvan. Havlar, dikkatimizi çeken sesler çıkarır ya da etkileşim başlatmak için sahibini arar. Hızlı öğrenir, hızlı sıkılır.", "base": None},
 4: {"curto": "Düzen ve bölge",
     "longo": "Günü saate göre kuran hayvan: yemek, yürüyüş ve dinlenme aynı saatlerde. Ortam ya da eşya düzeni değişince huyu değişir.", "base": None},
 5: {"curto": "Sevgi ve ilgi ihtiyacı",
     "longo": "Fiziksel temas arayan ve kucağa gelmek isteyen hayvan. Yakına oturur, yaslanır ve sahibini odadan odaya izler. Yalnız kalınca kaygı gösterebilir.", "base": None},
 6: {"curto": "Bakım ve birlikte yaşam",
     "longo": "Grubu bir araya toplayan hayvan. Yavrularla ve yaşlı üyelerle ilgilenir, biri eksilince huysuzlanır. Davranışını evdeki insanlara uyarlar.", "base": None},
 7: {"curto": "Gözlem ve çekingenlik",
     "longo": "Güvenmeden önce gözleyen hayvan. Tek bir referans kişi seçer ve misafirden kaçınır. Teması kabul etmesi zaman alır, zorlanırsa geri çekilir.", "base": None},
 8: {"curto": "Bölge ve koruma",
     "longo": "Bölgesini işaretleyen ve yabancıya tepki veren hayvan. Evi, kapıyı ya da arabayı korur. Net bir hiyerarşi ve yavruluktan itibaren itaat çalışması gerekir.", "base": None},
 9: {"curto": "Sükûnet ve arkadaşlık",
     "longo": "Sese ve harekete az tepki veren sakin hayvan. Misafiri ve diğer hayvanları çatışmasız kabul eder. Çocuklar ve yaşlılarla yaşamak için sık seçilir.", "base": None},
 11: {"curto": "Yoldaşlık ve ortaklık",
      "longo": "2'ye indirgenir: bağ ve hassasiyet. 11 derecesi yoğunluk ekler — sahibiyle bağ davranışın ekseni olur ve ayrılık ortalamadan daha güçlü sarsıntı yaratır.", "base": 2},
 22: {"curto": "Koruma ve yapı",
      "longo": "4'e indirgenir: düzen ve bölge. 22 derecesi ölçek ekler — geniş bir alanın ya da bütün bir grubun korunmasını üstlenir ve dengede kalmak için göreve ihtiyaç duyar.", "base": 4},
 33: {"curto": "Grubun korunması",
      "longo": "6'ya indirgenir: bakım ve birlikte yaşam. 33 derecesi adanmışlık ekler — grubun bütün üyeleriyle aynı anda ilgilenir ve grup dağılırsa stresten hastalanır.", "base": 6},
},
# ---------------------------------------------------------------- VIETNAMITA
"vi": {
 1: {"curto": "Chủ động và tò mò",
     "longo": "Con vật khảo sát môi trường trước khi hành động và học bằng những lần thử của chính nó. Hợp với chủ hay đưa điều mới hơn là nếp sinh hoạt cố định.", "base": None},
 2: {"curto": "Gắn bó và nhạy cảm",
     "longo": "Con vật theo sát chủ và nhận ra thay đổi tâm trạng trước mọi dấu hiệu rõ ràng. Cần có mặt thường xuyên; vắng lâu khiến nó mất cân bằng.", "base": None},
 3: {"curto": "Hoạt bát và hiện diện",
     "longo": "Con vật thu hút chú ý và chiếm không gian. Sủa, phát ra âm thanh khiến chúng ta chú ý hoặc tìm chủ để bắt đầu tương tác. Học nhanh và chóng chán.", "base": None},
 4: {"curto": "Nếp và lãnh thổ",
     "longo": "Con vật sắp xếp ngày theo giờ: ăn, đi dạo và nghỉ cùng thời điểm. Tâm trạng đổi khi môi trường hoặc cách bày biện thay đổi.", "base": None},
 5: {"curto": "Tình cảm và nhu cầu",
     "longo": "Con vật tìm tiếp xúc cơ thể và đòi ẵm. Nằm sát, tựa vào và theo chủ từ phòng này sang phòng khác. Có thể lo âu khi ở một mình.", "base": None},
 6: {"curto": "Chăm sóc và chung sống",
     "longo": "Con vật gắn kết bầy đàn. Chăm con non và thành viên lớn tuổi, và để ý khi thiếu một ai. Điều chỉnh hành vi theo người trong nhà.", "base": None},
 7: {"curto": "Quan sát và dè dặt",
     "longo": "Con vật quan sát trước khi tin. Chọn một người để dựa vào và tránh khách. Cần thời gian để nhận tiếp xúc, và lùi lại nếu bị ép.", "base": None},
 8: {"curto": "Lãnh thổ và bảo vệ",
     "longo": "Con vật đánh dấu lãnh thổ và phản ứng với người lạ. Canh nhà, cổng hoặc xe. Cần thứ bậc rõ ràng và tập vâng lời từ khi còn nhỏ.", "base": None},
 9: {"curto": "Điềm tĩnh và compa",
     "longo": "Con vật điềm tĩnh, ít phản ứng với tiếng ồn và chuyển động. Chấp nhận khách và con vật khác mà không xung đột. Thường được chọn để sống cùng trẻ nhỏ và người già.", "base": None},
 11: {"curto": "Bạn đồng hành và hợp tác",
      "longo": "Quy về 2: gắn bó và nhạy cảm. Bậc 11 thêm cường độ — sợi dây với chủ thành trục hành vi, và chia lìa gây xáo trộn mạnh hơn mức thường.", "base": 2},
 22: {"curto": "Canh gác và cấu trúc",
      "longo": "Quy về 4: nếp và lãnh thổ. Bậc 22 thêm quy mô — nhận bảo vệ một không gian lớn hoặc cả bầy, và cần nhiệm vụ để giữ cân bằng.", "base": 4},
 33: {"curto": "Bảo vệ bầy đàn",
      "longo": "Quy về 6: chăm sóc và chung sống. Bậc 33 thêm hiến dâng — chăm mọi thành viên trong bầy cùng lúc, và phát bệnh vì căng thẳng nếu bầy tan rã.", "base": 6},
},
}


def texto(lang, energia, tipo="curto"):
    """Devolve o texto do Pet. Cai no portugues se o idioma faltar."""
    lang = lang if lang in PET_TRAD else "pt"
    i = int(energia)
    item = PET_TRAD[lang].get(i) or PET_TRAD["pt"].get(i) or {}
    return item.get(tipo, "")


def cobertura():
    """Confere 14 idiomas x 12 energias x 2 textos."""
    faltas = []
    for L in LANGS:
        if L not in PET_TRAD:
            faltas.append(L + ": idioma ausente")
            continue
        for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 11, 22, 33):
            it = PET_TRAD[L].get(n)
            if not it:
                faltas.append("%s/%s ausente" % (L, n))
                continue
            if not it.get("curto"):
                faltas.append("%s/%s sem curto" % (L, n))
            if not it.get("longo"):
                faltas.append("%s/%s sem longo" % (L, n))
    return faltas


if __name__ == "__main__":
    print("idiomas:", len(PET_TRAD))
    total = sum(len(v) for v in PET_TRAD.values())
    print("entradas:", total, "(esperado 14 x 12 = 168)")
    f = cobertura()
    print("faltas:", len(f))
    for x in f[:10]:
        print("   ", x)
    print()
    print("=== regra dos mestres ===")
    for n in (11, 22, 33):
        print("  %d -> base %s" % (n, PET_TRAD["pt"][n]["base"]))
