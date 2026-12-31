#!/usr/bin/env python3
# Multilingual UI Dec 16 2026: 12 languages like Fresh Invites
# (en de fr ja es it pt nl pl ko zh hi), auto-detect + 🌐 switcher,
# localStorage choice. DOM text/attribute translator with MutationObserver
# so dynamic toasts/hints/cards translate too. Gameplay untouched.
# Long flavor/rules prose falls back to English where untranslated.
import json, pathlib, re
SITE = pathlib.Path(__file__).parent / "site"
LANGS = ["de","fr","ja","es","it","pt","nl","pl","ko","zh","hi"]
# row: [en, de, fr, ja, es, it, pt, nl, pl, ko, zh, hi]
R = [
["Treats","Leckerlis","Friandises","おやつ","Premios","Premi","Petiscos","Snoepjes","Przysmaki","간식","零食","ट्रीट"],
["Lives","Leben","Vies","ライフ","Vidas","Vite","Vidas","Levens","Życia","목숨","生命","जान"],
["Collar","Halsband","Collier","首輪","Collar","Collare","Coleira","Halsband","Obroża","목걸이","项圈","कॉलर"],
["Wave","Welle","Vague","ウェーブ","Oleada","Ondata","Onda","Golf","Fala","웨이브","波次","वेव"],
["Pause","Pause","Pause","一時停止","Pausa","Pausa","Pausar","Pauze","Pauza","일시정지","暂停","रोकें"],
["Resume","Weiter","Reprendre","再開","Seguir","Riprendi","Continuar","Hervat","Wznów","계속","继续","जारी रखें"],
["Muted","Stumm","Muet","ミュート","Silencio","Muto","Mudo","Gedempt","Wyciszone","음소거","静音","म्यूट"],
["Sound","Ton","Son","サウンド","Sonido","Audio","Som","Geluid","Dźwięk","소리","声音","आवाज़"],
["Restart","Neustart","Recommencer","リスタート","Reiniciar","Ricomincia","Reiniciar","Herstart","Od nowa","다시 시작","重新开始","फिर से शुरू"],
["Scatter","Streuen","Disperser","ばらまく","Esparcir","Spargi","Espalhar","Strooien","Rozrzuć","흩뿌리기","撒零食","बिखेरें"],
["Rules","Regeln","Règles","ルール","Reglas","Regole","Regras","Regels","Zasady","규칙","规则","नियम"],
["Rules & Codex","Regeln & Kodex","Règles et codex","ルール＆図鑑","Reglas y códice","Regole e codice","Regras e códice","Regels & codex","Zasady i kodeks","규칙과 도감","规则与图鉴","नियम और कोडेक्स"],
["Pick a defender, then tap a floor tile.","Verteidiger wählen, dann auf ein Bodenfeld tippen.","Choisissez un défenseur, puis touchez une case.","守り猫を選んで、床タイルをタップ。","Elige un defensor y toca una casilla.","Scegli un difensore, poi tocca una casella.","Escolha um defensor e toque numa casa.","Kies een verdediger en tik op een tegel.","Wybierz obrońcę i stuknij pole podłogi.","방어자를 고르고 바닥 타일을 누르세요.","选一只防御猫，再点地板格。","रक्षक चुनें, फिर फर्श टाइल दबाएँ।"],
["Tower","Turm","Tour","タワー","Torre","Torre","Torre","Toren","Wieża","타워","塔","टावर"],
["Level","Stufe","Niveau","レベル","Nivel","Livello","Nível","Niveau","Poziom","레벨","等级","स्तर"],
["Damage","Schaden","Dégâts","ダメージ","Daño","Danni","Dano","Schade","Obrażenia","피해","伤害","नुकसान"],
["Range","Reichweite","Portée","射程","Alcance","Portata","Alcance","Bereik","Zasięg","사거리","射程","रेंज"],
["Targets","Ziele","Cibles","対象","Objetivos","Bersagli","Alvos","Doelen","Cele","대상","目标","लक्ष्य"],
["First","Erste","Premier","先頭","Primero","Primo","Primeiro","Eerste","Pierwszy","첫째","最前","पहला"],
["Strong","Stark","Fort","強い","Fuerte","Forte","Forte","Sterk","Silny","강함","最强","मज़बूत"],
["Last","Letzte","Dernier","最後","Último","Ultimo","Último","Laatste","Ostatni","마지막","最后","आख़िरी"],
["Close","Nah","Proche","近い","Cercano","Vicino","Perto","Dichtbij","Bliski","가까움","最近","पास"],
["Upgrade","Aufwerten","Améliorer","強化","Mejorar","Potenzia","Melhorar","Verbeteren","Ulepsz","업그레이드","升级","अपग्रेड"],
["Total HP","Gesamt-HP","PV totaux","合計HP","PV totales","PV totali","HP total","Totale HP","Łączne HP","총 HP","总生命","कुल HP"],
["Boss","Boss","Boss","ボス","Jefe","Boss","Chefão","Baas","Boss","보스","Boss","बॉस"],
["Sell","Verkaufen","Vendre","売却","Vender","Vendi","Vender","Verkopen","Sprzedaj","판매","出售","बेचें"],
["Fully upgraded","Voll aufgewertet","Au maximum","最大強化","Al máximo","Al massimo","No máximo","Volledig verbeterd","Maks. ulepszone","최대 강화","已满级","पूरी तरह अपग्रेड"],
["Max level. This cat has peaked.","Maximalstufe. Diese Katze ist am Gipfel.","Niveau max. Ce chat est au sommet.","最大レベル。この猫は絶頂期。","Nivel máximo. Este gato llegó a la cima.","Livello max. Questo gatto è al top.","Nível máximo. Este gato chegou ao topo.","Max. niveau. Deze kat piekt.","Maks. poziom. Ten kot osiągnął szczyt.","최대 레벨. 이 고양이는 정점입니다.","满级。这只猫已达巅峰。","अधिकतम स्तर। यह बिल्ली शिखर पर है।"],
["Cat-alogue","Katzenkatalog","Chat-alogue","猫カタログ","Gatálogo","Gatt-alogo","Gatálogo","Kat-alogus","Kot-alog","냥탈로그","猫咪目录","बिल्ली-सूची"],
["tap to place","tippen zum Platzieren","toucher pour placer","タップで配置","toca para colocar","tocca per piazzare","toque para colocar","tik om te plaatsen","stuknij, aby postawić","눌러서 배치","点按放置","रखने के लिए दबाएँ"],
["All","Alle","Tous","すべて","Todos","Tutti","Todos","Alle","Wszystkie","전체","全部","सभी"],
["Control","Kontrolle","Contrôle","妨害","Control","Controllo","Controle","Controle","Kontrola","제어","控制","नियंत्रण"],
["Support","Unterstützung","Soutien","支援","Apoyo","Supporto","Suporte","Ondersteuning","Wsparcie","지원","支援","सहायता"],
["Auto-send","Auto-Start","Envoi auto","自動送信","Autoenvío","Invio auto","Envio auto","Auto-versturen","Auto-wysyłanie","자동 보내기","自动发送","ऑटो-भेजें"],
["Wave in progress","Welle läuft","Vague en cours","ウェーブ進行中","Oleada en curso","Ondata in corso","Onda em curso","Golf bezig","Fala w toku","웨이브 진행 중","波次进行中","वेव जारी है"],
["Release the cats","Katzen loslassen","Libérer les chats","猫を放つ","Soltar a los gatos","Libera i gatti","Soltar os gatos","Laat de katten los","Wypuść koty","고양이 출동","放猫出战","बिल्लियाँ छोड़ें"],
["Defend another nap","Noch ein Nickerchen verteidigen","Défendre une autre sieste","もう一度昼寝を守る","Defender otra siesta","Difendi un altro pisolino","Defender outra soneca","Verdedig nog een dutje","Broń kolejnej drzemki","또 낮잠 지키기","再守一次午睡","एक और झपकी बचाएँ"],
["Choose your Cat Lady, then release the cats!","Wähle deine Katzenlady, dann Katzen loslassen!","Choisissez votre Cat Lady, puis libérez les chats !","キャットレディを選んで、猫を放とう！","Elige tu Cat Lady y suelta a los gatos","Scegli la tua Cat Lady, poi libera i gatti","Escolha sua Cat Lady e solte os gatos","Kies je Cat Lady en laat de katten los","Wybierz swoją Cat Lady i wypuść koty","캣레이디를 고르고 고양이를 출동시키세요","选择你的猫女士，然后放猫出战","अपनी कैट लेडी चुनें, फिर बिल्लियाँ छोड़ें"],
["You are the Cat Lady. These are your cats. Protect the sacred nap spot from the household's greatest horrors.","Du bist die Katzenlady. Das sind deine Katzen. Beschütze den heiligen Schlafplatz vor den größten Schrecken des Hauses.","Vous êtes la Cat Lady. Voici vos chats. Protégez le lieu de sieste sacré des pires horreurs de la maison.","あなたはキャットレディ。猫たちと聖なる昼寝場所を家の恐怖から守ろう。","Eres la Cat Lady. Estos son tus gatos. Protege el sagrado lugar de siesta de los horrores del hogar.","Sei la Cat Lady. Questi sono i tuoi gatti. Proteggi il sacro posto per il pisolino dagli orrori di casa.","Você é a Cat Lady. Estes são seus gatos. Proteja o sagrado lugar da soneca dos horrores da casa.","Jij bent de Cat Lady. Dit zijn je katten. Bescherm de heilige slaapplek tegen de grootste gruwels van het huis.","Jesteś Cat Lady. To twoje koty. Chroń święte miejsce drzemki przed domowymi okropnościami.","당신은 캣레이디입니다. 고양이들과 함께 성스러운 낮잠 자리를 집안의 공포로부터 지키세요.","你是猫女士。这些是你的猫。保护神圣的午睡之地，抵御家中最大的恐怖。","आप कैट लेडी हैं। ये आपकी बिल्लियाँ हैं। पवित्र झपकी की जगह को घर के सबसे बड़े आतंक से बचाएँ।"],
["Casual Cat Lady","Entspannte Katzenlady","Cat Lady décontractée","のんびりキャットレディ","Cat Lady tranquila","Cat Lady rilassata","Cat Lady casual","Rustige Cat Lady","Spokojna Cat Lady","느긋한 캣레이디","休闲猫女士","आरामदायक कैट लेडी"],
["Crazy Cat Lady","Verrückte Katzenlady","Cat Lady folle","クレイジーキャットレディ","Cat Lady loca","Cat Lady pazza","Cat Lady maluca","Gekke Cat Lady","Szalona Cat Lady","미친 캣레이디","疯狂猫女士","पागल कैट लेडी"],
["Feral Cat Lady","Wilde Katzenlady","Cat Lady sauvage","野生キャットレディ","Cat Lady salvaje","Cat Lady selvaggia","Cat Lady selvagem","Wilde Cat Lady","Dzika Cat Lady","야생 캣레이디","野性猫女士","जंगली कैट लेडी"],
["soft horrors","sanfte Schrecken","horreurs douces","やさしい恐怖","horrores suaves","orrori morbidi","horrores suaves","zachte gruwels","łagodne okropności","부드러운 공포","温和恐怖","नरम आतंक"],
["intended madness","gewollter Wahnsinn","folie prévue","想定内の狂気","locura prevista","follia prevista","loucura prevista","bedoelde waanzin","zamierzony obłęd","의도된 광기","预定的疯狂","इरादा किया पागलपन"],
["horror HP","Schrecken-HP","PV des horreurs","恐怖HP","PV de horrores","HP orrori","HP dos horrores","gruwel-HP","HP okropności","공포 체력","恐怖生命","आतंक HP"],
["start","Start","départ","スタート","inicio","inizio","início","start","start","시작","开局","शुरुआत"],
["Plenty of treats, softer horrors. No judgment.","Viele Leckerlis, sanftere Schrecken. Kein Urteil.","Plein de friandises, horreurs plus douces. Sans jugement.","おやつたっぷり、恐怖はやさしめ。批判なし。","Muchos premios, horrores suaves. Sin juicios.","Tanti premi, orrori più morbidi. Nessun giudizio.","Muitos petiscos, horrores suaves. Sem julgamento.","Veel snoepjes, zachtere gruwels. Geen oordeel.","Dużo przysmaków, łagodniejsze okropności. Bez ocen.","간식 넉넉, 공포는 부드럽게. 판단 없음.","零食充足，恐怖温和。不评判。","ढेर सारे ट्रीट, नरम आतंक। कोई जजमेंट नहीं।"],
["The intended descent into madness.","Der gewollte Abstieg in den Wahnsinn.","La descente prévue dans la folie.","想定通りの狂気への転落。","El descenso previsto a la locura.","La discesa prevista nella follia.","A descida prevista à loucura.","De bedoelde afdaling in waanzin.","Zamierzone zejście w obłęd.","의도된 광기로의 추락.","预定的疯狂堕落。","पागलपन में इरादा किया उतरना।"],
["Hungry horrors. Empty wallet. Good luck.","Hungrige Schrecken. Leere Geldbörse. Viel Glück.","Horreurs affamées. Portefeuille vide. Bonne chance.","腹ペコの恐怖。財布は空。幸運を。","Horrores hambrientos. Cartera vacía. Suerte.","Orrori affamati. Portafoglio vuoto. Buona fortuna.","Horrores famintos. Carteira vazia. Boa sorte.","Hongerige gruwels. Lege portemonnee. Succes.","Głodne okropności. Pusty portfel. Powodzenia.","배고픈 공포. 빈 지갑. 행운을 빕니다.","饥饿的恐怖。钱包空空。祝好运。","भूखे आतंक। खाली बटुआ। शुभकामनाएँ।"],
["Pick a feline defender from the shop.","Wähle einen Katzenverteidiger im Shop.","Choisissez un défenseur félin dans la boutique.","ショップで守り猫を選ぼう。","Elige un defensor felino en la tienda.","Scegli un difensore felino dal negozio.","Escolha um defensor felino na loja.","Kies een kattenverdediger in de winkel.","Wybierz kociego obrońcę ze sklepu.","상점에서 고양이 방어자를 고르세요.","从商店选一只防御猫。","दुकान से बिल्ली रक्षक चुनें।"],
["Tap a floor tile. Carpet is for enemies only.","Tippe auf ein Bodenfeld. Teppich ist nur für Feinde.","Touchez une case. Le tapis est pour les ennemis.","床タイルをタップ。カーペットは敵専用。","Toca una casilla. La alfombra es para enemigos.","Tocca una casella. Il tappeto è per i nemici.","Toque numa casa. O tapete é só para inimigos.","Tik op een tegel. Tapijt is alleen voor vijanden.","Stuknij pole podłogi. Dywan tylko dla wrogów.","바닥 타일을 누르세요. 카펫은 적 전용.","点地板格。地毯只给敌人。","फर्श टाइल दबाएँ। कालीन सिर्फ़ दुश्मनों के लिए।"],
["Send the wave. Preserve all nine lives.","Starte die Welle. Bewahre alle neun Leben.","Envoyez la vague. Préservez les neuf vies.","ウェーブ開始。9つの命を守ろう。","Envía la oleada. Conserva las nueve vidas.","Invia l'ondata. Conserva le nove vite.","Envie a onda. Preserve as nove vidas.","Stuur de golf. Bewaar alle negen levens.","Wyślij falę. Zachowaj dziewięć żyć.","웨이브를 보내고 아홉 목숨을 지키세요.","发送波次。保住九条命。","वेव भेजें। नौ जान बचाएँ।"],
# towers
["Hairball Hurler","Haarball-Werfer","Lanceur de boules de poils","毛玉投げ","Lanzabolas de pelo","Lanciapeli","Arremessador de bolas de pelo","Haarbalwerper","Miotacz kłaczków","헤어볼 투척수","毛球投手","हेयरबॉल फेंकने वाला"],
["Laser Pointer","Laserpointer","Pointeur laser","レーザーポインター","Puntero láser","Puntatore laser","Ponteiro laser","Laserpointer","Wskaźnik laserowy","레이저 포인터","激光笔","लेज़र पॉइंटर"],
["Catnip Mortar","Katzenminze-Mörser","Mortier à herbe à chat","マタタビ迫撃砲","Mortero de hierba gatera","Mortaio all'erba gatta","Morteiro de erva-de-gato","Kattenkruidmortier","Moździerz kocimiętki","캣닢 박격포","猫薄荷迫击炮","कैटनिप मोर्टार"],
["Grumpy Cat","Grummelkatze","Chat grincheux","不機嫌猫","Gato gruñón","Gatto scontroso","Gato rabugento","Chagrijnige kat","Zrzędliwy kot","심술 고양이","暴躁猫","चिड़चिड़ी बिल्ली"],
["Box Fortress","Kartonfestung","Forteresse carton","段ボール要塞","Fortaleza caja","Fortezza scatola","Fortaleza caixa","Dozenfort","Kartonowa forteca","상자 요새","纸箱堡垒","डिब्बा किला"],
["Treat Baker","Leckerli-Bäcker","Boulanger à friandises","おやつ職人","Panadero de premios","Fornaio di premi","Padeiro de petiscos","Snoepjesbakker","Piekarz przysmaków","간식 제빵사","零食烘焙师","ट्रीट बेकर"],
["Yarn Trapper","Wollfallensteller","Piégeur de laine","毛糸トラッパー","Atrapador de lana","Intrappola-lana","Armadilha de lã","Garenval","Łapacz włóczki","실타래 덫꾼","毛线陷阱手","ऊन जालसाज़"],
["Looong Boi","Laaanger Kerl","Looong chat","ながーい子","Gato laaargo","Gatto luuungo","Gato compriiido","Laaange jongen","Dłuuugi kot","기이인 고양이","长长猫","लंंंबा लड़का"],
["DJ Whiskers","DJ Schnurrbart","DJ Moustaches","DJヒゲ","DJ Bigotes","DJ Baffi","DJ Bigodes","DJ Snorharen","DJ Wąsy","DJ 수염","DJ胡须","DJ मूंछ"],
["Tuna Reaper","Thunfisch-Schnitter","Faucheur de thon","ツナ刈り","Segador de atún","Mietitore di tonno","Ceifador de atum","Tonijnmaaier","Żniwiarz tuńczyka","참치 사신","金枪鱼收割者","टूना रिपर"],
["Static Cling","Statik-Katze","Chat statique","静電気猫","Gato estático","Gatto statico","Gato estático","Statische kat","Kot statyczny","정전기 고양이","静电猫","स्टैटिक बिल्ली"],
["Cat Burglar","Katzen-Einbrecher","Chat cambrioleur","猫泥棒","Gato ladrón","Gatto ladro","Gato ladrão","Katteninbreker","Koci włamywacz","고양이 도둑","猫盗贼","बिल्ली चोर"],
["Best vs:","Gut gegen:","Fort contre :","得意：","Bueno contra:","Forte contro:","Bom contra:","Sterk tegen:","Dobry przeciw:","상대:","克制：","बेहतर विरुद्ध:"],
# enemies
["Cucumber","Gurke","Concombre","きゅうり","Pepino","Cetriolo","Pepino","Komkommer","Ogórek","오이","黄瓜","खीरा"],
["Dog","Hund","Chien","犬","Perro","Cane","Cachorro","Hond","Pies","개","狗","कुत्ता"],
["Mailman","Briefträger","Facteur","郵便屋さん","Cartero","Postino","Carteiro","Postbode","Listonosz","우체부","邮递员","डाकिया"],
["Vacuum Cleaner","Staubsauger","Aspirateur","掃除機","Aspiradora","Aspirapolvere","Aspirador","Stofzuiger","Odkurzacz","진공청소기","吸尘器","वैक्यूम क्लीनर"],
["Bath Time","Badezeit","Heure du bain","お風呂タイム","Hora del baño","Ora del bagno","Hora do banho","Baddertijd","Czas kąpieli","목욕 시간","洗澡时间","नहाने का समय"],
["Sugar Toddler","Zucker-Kleinkind","Bambin sucré","砂糖ベビー","Niño azucarado","Bimbo zuccheroso","Criança açucarada","Suikerpeuter","Cukrowy maluch","설탕 아기","糖分幼儿","चीनी बच्चा"],
["The In-Laws","Die Schwiegereltern","Les beaux-parents","義理の両親","Los suegros","I suoceri","Os sogros","De schoonouders","Teściowie","시부모님","岳父母","ससुराल वाले"],
["Alarm Clock","Wecker","Réveil","目覚まし時計","Despertador","Sveglia","Despertador","Wekker","Budzik","알람시계","闹钟","अलार्म घड़ी"],
["Full Diaper","Volle Windel","Couche pleine","満タンおむつ","Pañal lleno","Pannolino pieno","Fralda cheia","Volle luier","Pełna pielucha","꽉 찬 기저귀","满尿布","भरा डायपर"],
["Empty Food Bowl","Leerer Napf","Gamelle vide","空っぽの器","Cuenco vacío","Ciotola vuota","Tigela vazia","Lege voerbak","Pusta miska","빈 밥그릇","空食盆","खाली कटोरा"],
# rooms / dynamic
["Living Room","Wohnzimmer","Salon","リビング","Sala de estar","Soggiorno","Sala de estar","Woonkamer","Salon","거실","客厅","लिविंग रूम"],
["Kitchen","Küche","Cuisine","キッチン","Cocina","Cucina","Cozinha","Keuken","Kuchnia","주방","厨房","रसोई"],
["Bedroom","Schlafzimmer","Chambre","寝室","Dormitorio","Camera da letto","Quarto","Slaapkamer","Sypialnia","침실","卧室","बेडरूम"],
["Bathroom","Badezimmer","Salle de bain","バスルーム","Baño","Bagno","Banheiro","Badkamer","Łazienka","욕실","浴室","बाथरूम"],
["Attic","Dachboden","Grenier","屋根裏","Ático","Soffitta","Sótão","Zolder","Strych","다락방","阁楼","अटारी"],
["Cats refuse to sit on enemy carpet.","Katzen sitzen nicht auf Feindteppich.","Les chats refusent le tapis ennemi.","猫は敵のカーペットに座らない。","Los gatos no se sientan en la alfombra enemiga.","I gatti rifiutano il tappeto nemico.","Gatos recusam o tapete inimigo.","Katten weigeren vijandtapijt.","Koty odmawiają dywanu wroga.","고양이는 적 카펫에 앉지 않습니다.","猫拒绝坐在敌人地毯上。","बिल्लियाँ दुश्मन कालीन पर नहीं बैठतीं।"],
["Not enough treats. The cats demand fish.","Nicht genug Leckerlis. Die Katzen fordern Fisch.","Pas assez de friandises. Les chats exigent du poisson.","おやつ不足。猫は魚を要求。","No hay premios. Los gatos exigen pescado.","Premi insufficienti. I gatti esigono pesce.","Petiscos insuficientes. Os gatos exigem peixe.","Niet genoeg snoepjes. Katten eisen vis.","Za mało przysmaków. Koty żądają ryby.","간식 부족. 고양이는 생선을 요구합니다.","零食不够。猫要求鱼。","ट्रीट कम हैं। बिल्लियाँ मछली माँगती हैं।"],
["Tap an enemy to focus this cat’s fire.","Tippe auf einen Feind, um Feuer zu fokussieren.","Touchez un ennemi pour concentrer le feu.","敵をタップして集中攻撃。","Toca un enemigo para concentrar el fuego.","Tocca un nemico per concentrare il fuoco.","Toque num inimigo para focar o fogo.","Tik op een vijand om vuur te richten.","Stuknij wroga, aby skupić ogień.","적을 눌러 집중 공격하세요.","点敌人集中火力。","दुश्मन दबाकर आग केंद्रित करें।"],
["Nap secured… for now. Upgrade or send the next wave.","Nickerchen gesichert… vorerst. Aufwerten oder nächste Welle.","Sieste sécurisée… pour l'instant. Améliorez ou envoyez la vague.","昼寝確保…今のところ。強化か次ウェーブ。","Siesta asegurada… por ahora. Mejora o envía la oleada.","Pisolino sicuro… per ora. Potenzia o invia l'ondata.","Soneca segura… por enquanto. Melhore ou envie a onda.","Dutje veilig… voorlopig. Verbeter of stuur de golf.","Drzemka bezpieczna… na razie. Ulepsz lub wyślij falę.","낮잠 확보… 일단. 업그레이드하거나 다음 웨이브.","午睡暂时安全。升级或发送下一波。","झपकी सुरक्षित… फ़िलहाल। अपग्रेड करें या अगली वेव भेजें।"],
["Boss wave! Defend the nap!","Boss-Welle! Verteidige das Nickerchen!","Vague de boss ! Défendez la sieste !","ボスウェーブ！昼寝を守れ！","¡Oleada de jefe! ¡Defiende la siesta!","Ondata boss! Difendi il pisolino!","Onda de chefão! Defenda a soneca!","Baasgolf! Verdedig het dutje!","Fala bossa! Broń drzemki!","보스 웨이브! 낮잠을 지키세요!","Boss波！守护午睡！","बॉस वेव! झपकी बचाएँ!"],
["Fresh nap. Fresh horrors.","Frisches Nickerchen. Frische Schrecken.","Sieste fraîche. Horreurs fraîches.","新しい昼寝。新しい恐怖。","Siesta fresca. Horrores frescos.","Pisolino fresco. Orrori freschi.","Soneca fresca. Horrores frescos.","Vers dutje. Verse gruwels.","Świeża drzemka. Świeże okropności.","새 낮잠. 새 공포.","新午睡。新恐怖。","ताज़ा झपकी। ताज़ा आतंक।"],
["Paused — welcome back, Cat Lady.","Pausiert — willkommen zurück, Katzenlady.","Pause — bon retour, Cat Lady.","一時停止 — おかえり、キャットレディ。","Pausa: bienvenida, Cat Lady.","Pausa: bentornata, Cat Lady.","Pausado — bem-vinda, Cat Lady.","Gepauzeerd — welkom terug, Cat Lady.","Pauza — witaj z powrotem, Cat Lady.","일시정지 — 돌아오신 걸 환영합니다, 캣레이디.","已暂停——欢迎回来，猫女士。","रुका — स्वागत है, कैट लेडी।"],
["Upgrade denied: treat jar says no.","Aufwertung abgelehnt: Leckerliglas sagt nein.","Amélioration refusée : le pot dit non.","強化拒否：おやつ瓶がノー。","Mejora denegada: el frasco dice no.","Potenziamento negato: il barattolo dice no.","Melhoria negada: o pote diz não.","Verbetering geweigerd: snoeppot zegt nee.","Ulepszenie odrzucone: słoik mówi nie.","업그레이드 거부: 간식병이 안 된대요.","升级被拒：零食罐说不行。","अपग्रेड अस्वीकृत: ट्रीट जार ने मना किया।"],
["Grumpy judges everyone equally.","Grummel verurteilt alle gleich.","Grincheux juge tout le monde également.","不機嫌は全員を平等に裁く。","Gruñón juzga a todos por igual.","Scontroso giudica tutti ugualmente.","Rabugento julga todos igualmente.","Chagrijn oordeelt iedereen gelijk.","Zrzęda ocenia wszystkich równo.","심술은 모두를 똑같이 심판합니다.","暴躁猫平等审判所有人。","चिड़चिड़ा सबको बराबर जज करता है।"],
["The baker is busy baking.","Der Bäcker backt gerade.","Le boulanger est occupé à cuire.","職人は焼くのに忙しい。","El panadero está horneando.","Il fornaio sta cuocendo.","O padeiro está assando.","De bakker is aan het bakken.","Piekarz jest zajęty pieczeniem.","제빵사는 굽는 중입니다.","烘焙师正忙着烤。","बेकर बेक करने में व्यस्त है।"],
["Treats still in the air…","Leckerlis noch in der Luft…","Friandises encore en l'air…","おやつはまだ空中…","Premios aún en el aire…","Premi ancora in aria…","Petiscos ainda no ar…","Snoepjes nog in de lucht…","Przysmaki jeszcze w powietrzu…","간식이 아직 공중에…","零食还在空中…","ट्रीट अभी हवा में हैं…"],
["FRONT DOOR", "HAUSTÜR", "PORTE D'ENTRÉE", "玄関", "PUERTA PRINCIPAL", "PORTA D'INGRESSO", "PORTA DA FRENTE", "VOORDEUR", "DRZWI WEJŚCIOWE", "현관문", "前门", "मुख्य दरवाज़ा"],
["BACK DOOR", "HINTERTÜR", "PORTE ARRIÈRE", "裏口", "PUERTA TRASERA", "PORTA SUL RETRO", "PORTA DOS FUNDOS", "ACHTERDEUR", "TYLNE DRZWI", "뒷문", "后门", "पिछला दरवाज़ा"],
["HALLWAY", "FLUR", "COULOIR", "廊下", "PASILLO", "CORRIDOIO", "CORREDOR", "GANG", "KORYTARZ", "복도", "走廊", "गलियारा"],
["LAUNDRY", "WASCHKÜCHE", "BUANDERIE", "洗濯室", "LAVANDERÍA", "LAVANDERIA", "LAVANDERIA", "WASKAMER", "PRALNIA", "세탁실", "洗衣房", "धोबीघर"],
["LADDER", "LEITER", "ÉCHELLE", "はしご", "ESCALERA", "SCALA", "ESCADA", "LADDER", "DRABINA", "사다리", "梯子", "सीढ़ी"],
["NAP SPOT", "SCHLAFPLATZ", "COIN SIESTE", "昼寝場所", "LUGAR DE SIESTA", "POSTO PISOLINO", "LUGAR DA SONECA", "SLAAPPLEK", "MIEJSCE DRZEMKI", "낮잠 자리", "午睡之地", "झपकी जगह"],
["TREAT SCATTER!", "LECKERLI-STREUUNG!", "FRIANDISES PARTOUT !", "おやつ散布！", "¡PREMIOS POR TODOS LADOS!", "PREMI OVUNQUE!", "PETISCOS PARA TODOS!", "SNOEPJES OVERAL!", "ROZRZUT PRZYSMAKÓW!", "간식 뿌리기!", "零食散射！", "ट्रीट बिखेर!"],
["Everyone slows down for snacks.", "Alle werden für Snacks langsamer.", "Tout le monde ralentit pour les snacks.", "みんなおやつで減速。", "Todos frenan por los snacks.", "Tutti rallentano per gli snack.", "Todos desaceleram pelos lanches.", "Iedereen vertraagt voor snacks.", "Wszyscy zwalniają na przekąski.", "모두 간식 때문에 느려집니다.", "大家都为零食放慢脚步。", "सब स्नैक्स के लिए धीमे हो जाते हैं।"],
["Wave clear!", "Welle geschafft!", "Vague terminée !", "ウェーブクリア！", "¡Oleada superada!", "Ondata superata!", "Onda vencida!", "Golf gehaald!", "Fala pokonana!", "웨이브 클리어!", "波次清除！", "वेव साफ़!"],
["BOSS INCOMING", "BOSS KOMMT", "BOSS EN APPROCHE", "ボス接近", "JEFE EN CAMINO", "BOSS IN ARRIVO", "CHEFÃO A CAMINHO", "BAAS ONDERWEG", "BOSS NADCHODZI", "보스 접근 중", "Boss来袭", "बॉस आ रहा है"],
["NEW HORROR", "NEUER SCHRECKEN", "NOUVELLE HORREUR", "新しい恐怖", "NUEVO HORROR", "NUOVO ORRORE", "NOVO HORROR", "NIEUWE GRUWEL", "NOWA OKROPNOŚĆ", "새로운 공포", "新恐怖", "नया आतंक"],
["THE FINAL BOSS", "DER ENDBOSS", "LE BOSS FINAL", "最終ボス", "EL JEFE FINAL", "IL BOSS FINALE", "O CHEFÃO FINAL", "DE EINDBAAS", "OSTATNI BOSS", "최종 보스", "最终Boss", "अंतिम बॉस"],
["NEW BATTLEFIELD:", "NEUES SCHLACHTFELD:", "NOUVEAU CHAMP DE BATAILLE :", "新しい戦場：", "NUEVO CAMPO DE BATALLA:", "NUOVO CAMPO DI BATTAGLIA:", "NOVO CAMPO DE BATALHA:", "NIEUW SLAGVELD:", "NOWE POLE BITWY:", "새 전장:", "新战场：", "नया युद्धक्षेत्र:"],
["WAVE", "WELLE", "VAGUE", "ウェーブ", "OLEADA", "ONDATA", "ONDA", "GOLF", "FALA", "웨이브", "波次", "वेव"],
["Daily challenge","Tägliche Herausforderung","Défi du jour","デイリーチャレンジ","Desafío diario","Sfida giornaliera","Desafio diário","Dagelijkse uitdaging","Codzienne wyzwanie","데일리 챌린지","每日挑战","दैनिक चुनौती"],
["One scored attempt today","Ein gewerteter Versuch heute","Un essai compté aujourd'hui","今日の記録挑戦は1回","Un intento puntuado hoy","Un tentativo valido oggi","Uma tentativa válida hoje","Eén scorende poging vandaag","Jedna punktowana próba dziś","오늘 기록 도전 1회","今日一次计分尝试","आज एक स्कोर वाला प्रयास"],
["Win once to unlock","Einmal gewinnen zum Freischalten","Gagnez une fois pour débloquer","1回勝つと解放","Gana una vez para desbloquear","Vinci una volta per sbloccare","Vença uma vez para desbloquear","Win één keer om te ontgrendelen","Wygraj raz, aby odblokować","한 번 이기면 해금","赢一次解锁","अनलॉक करने के लिए एक बार जीतें"],
["How far can you go?","Wie weit kommst du?","Jusqu'où irez-vous ?","どこまで行ける？","¿Hasta dónde llegarás?","Fin dove arriverai?","Até onde você vai?","Hoe ver kom je?","Jak daleko zajdziesz?","어디까지 갈 수 있나요?","你能走多远？","आप कितनी दूर जा सकते हैं?"],
["Endless","Endlos","Sans fin","エンドレス","Infinito","Infinito","Infinito","Eindeloos","Bez końca","무한 모드","无尽模式","अंतहीन"],
["Keep going — Endless","Weiter — Endlos","Continuer — Sans fin","続ける — エンドレス","Seguir — Infinito","Continua — Infinito","Continuar — Infinito","Doorgaan — Eindeloos","Graj dalej — Bez końca","계속하기 — 무한 모드","继续 — 无尽模式","जारी रखें — अंतहीन"],
["Copy result","Ergebnis kopieren","Copier le résultat","結果をコピー","Copiar resultado","Copia risultato","Copiar resultado","Resultaat kopiëren","Kopiuj wynik","결과 복사","复制结果","परिणाम कॉपी करें"],
["Install 9 Lives on your home screen — plays offline.","9 Lives auf dem Startbildschirm installieren — offline spielbar.","Installez 9 Lives sur l'écran d'accueil — jouable hors ligne.","9 Livesをホーム画面に追加 — オフラインで遊べます。","Instala 9 Lives en tu pantalla de inicio: funciona sin conexión.","Installa 9 Lives sulla schermata Home: funziona offline.","Instale 9 Lives na tela inicial — joga offline.","Installeer 9 Lives op je startscherm — speelt offline.","Zainstaluj 9 Lives na ekranie głównym — działa offline.","9 Lives를 홈 화면에 설치 — 오프라인 플레이 가능.","把 9 Lives 装到主屏幕——可离线玩。","9 Lives को होम स्क्रीन पर इंस्टॉल करें — ऑफ़लाइन चलता है।"],
["Install","Installieren","Installer","インストール","Instalar","Installa","Instalar","Installeren","Zainstaluj","설치","安装","इंस्टॉल करें"],
# landing
["Play now","Jetzt spielen","Jouer","今すぐプレイ","Jugar ahora","Gioca ora","Jogar agora","Speel nu","Graj teraz","지금 플레이","立即游玩","अभी खेलें"],
["Free · no download · plays in your browser","Kostenlos · kein Download · im Browser","Gratuit · sans téléchargement · dans le navigateur","無料・ダウンロード不要・ブラウザでプレイ","Gratis · sin descarga · en tu navegador","Gratis · nessun download · nel browser","Grátis · sem download · no navegador","Gratis · geen download · in je browser","Za darmo · bez pobierania · w przeglądarce","무료 · 다운로드 없음 · 브라우저 플레이","免费 · 无需下载 · 浏览器游玩","मुफ़्त · डाउनलोड नहीं · ब्राउज़र में"],
["About","Über","À propos","概要","Acerca de","Info","Sobre","Over","O grze","소개","关于","बारे में"],
["Privacy Policy","Datenschutz","Confidentialité","プライバシー","Privacidad","Privacy","Privacidade","Privacybeleid","Prywatność","개인정보","隐私政策","गोपनीयता नीति"],
["How it plays","So spielt man","Comment jouer","遊び方","Cómo se juega","Come si gioca","Como jogar","Zo speel je","Jak grać","플레이 방법","玩法","कैसे खेलें"],
["Double Treats", "Doppelte Leckerlis", "Friandises doubles", "おやつ2倍", "Premios dobles", "Premi doppi", "Petiscos em dobro", "Dubbele snoepjes", "Podwójne przysmaki", "간식 2배", "双倍零食", "दोगुने ट्रीट"],
["Fast Enemies", "Schnelle Feinde", "Ennemis rapides", "速い敵", "Enemigos rápidos", "Nemici veloci", "Inimigos rápidos", "Snelle vijanden", "Szybcy wrogowie", "빠른 적", "快速敌人", "तेज़ दुश्मन"],
["No Scatter", "Kein Streuen", "Pas de dispersion", "ばらまき禁止", "Sin dispersar", "Niente spargimento", "Sem espalhar", "Niet strooien", "Bez rozrzutu", "흩뿌리기 금지", "禁止散射", "बिखेरना मना"],
["bounties ×2", "Kopfgelder ×2", "primes ×2", "賞金×2", "recompensas ×2", "taglie ×2", "recompensas ×2", "premies ×2", "nagrody ×2", "현상금 ×2", "赏金×2", "इनाम ×2"],
["enemies 25% faster", "Feinde 25% schneller", "ennemis 25% plus rapides", "敵が25%速い", "enemigos 25% más rápidos", "nemici 25% più veloci", "inimigos 25% mais rápidos", "vijanden 25% sneller", "wrogowie 25% szybsi", "적 25% 빠름", "敌人快25%", "दुश्मन 25% तेज़"],
["Treat Scatter is banned today", "Leckerli-Streuen ist heute verboten", "La dispersion est interdite aujourd'hui", "今日はおやつ散布禁止", "Dispersar premios está prohibido hoy", "Spargere premi è vietato oggi", "Espalhar petiscos está proibido hoje", "Snoepjes strooien is vandaag verboden", "Rozrzut przysmaków jest dziś zakazany", "오늘은 간식 뿌리기 금지", "今天禁止零食散射", "आज ट्रीट बिखेरना मना है"],
["New room next wave — cats refunded 70%", "Neuer Raum nächste Welle — Katzen 70% erstattet", "Nouvelle pièce à la prochaine vague — chats remboursés à 70%", "次のウェーブで新しい部屋 — 猫は70%返金", "Nueva habitación en la próxima oleada: gatos reembolsados al 70%", "Nuova stanza alla prossima ondata: gatti rimborsati al 70%", "Novo cômodo na próxima onda — gatos reembolsados em 70%", "Nieuwe kamer volgende golf — katten 70% terug", "Nowy pokój w następnej fali — koty zwrócone w 70%", "다음 웨이브 새 방 — 고양이 70% 환불", "下一波换房间——猫退还70%", "अगली वेव में नया कमरा — बिल्लियों का 70% वापस"],
["First cat on the house! Send Wave 1 when ready.", "Erste Katze geht aufs Haus! Welle 1 starten, wenn bereit.", "Premier chat offert ! Envoyez la vague 1 quand vous êtes prêt.", "最初の猫は無料！準備できたらウェーブ1開始。", "¡Primer gato gratis! Envía la oleada 1 cuando estés listo.", "Primo gatto gratis! Invia l'ondata 1 quando sei pronto.", "Primeiro gato grátis! Envie a onda 1 quando estiver pronto.", "Eerste kat van het huis! Stuur golf 1 als je klaar bent.", "Pierwszy kot gratis! Wyślij falę 1, gdy będziesz gotowy.", "첫 고양이는 무료! 준비되면 웨이브 1을 보내세요.", "第一只猫免费！准备好就发送第1波。", "पहली बिल्ली मुफ़्त! तैयार हों तो वेव 1 भेजें।"],
["CHAINCAT skin unlocked — saved on this device", "CHAINCAT-Skin freigeschaltet — auf diesem Gerät gespeichert", "Skin CHAINCAT débloqué — enregistré sur cet appareil", "CHAINCATスキン解放 — この端末に保存", "Aspecto CHAINCAT desbloqueado: guardado en este dispositivo", "Skin CHAINCAT sbloccata: salvata su questo dispositivo", "Visual CHAINCAT desbloqueado — salvo neste dispositivo", "CHAINCAT-skin ontgrendeld — op dit apparaat opgeslagen", "Skórka CHAINCAT odblokowana — zapisana na tym urządzeniu", "CHAINCAT 스킨 해금 — 이 기기에 저장됨", "CHAINCAT皮肤已解锁——已保存在此设备", "CHAINCAT स्किन अनलॉक — इस डिवाइस पर सहेजा गया"],
["CHAINCAT skin unlocked!", "CHAINCAT-Skin freigeschaltet!", "Skin CHAINCAT débloqué !", "CHAINCATスキン解放！", "¡Aspecto CHAINCAT desbloqueado!", "Skin CHAINCAT sbloccata!", "Visual CHAINCAT desbloqueado!", "CHAINCAT-skin ontgrendeld!", "Skórka CHAINCAT odblokowana!", "CHAINCAT 스킨 해금!", "CHAINCAT皮肤已解锁！", "CHAINCAT स्किन अनलॉक!"],
["Add 9 Lives to your home screen: Share → Add to Home Screen. Plays offline.", "9 Lives zum Startbildschirm: Teilen → Zum Home-Bildschirm. Offline spielbar.", "Ajoutez 9 Lives à l'écran d'accueil : Partager → Sur l'écran d'accueil. Jouable hors ligne.", "9 Livesをホーム画面に追加：共有 → ホーム画面に追加。オフライン対応。", "Añade 9 Lives a tu pantalla de inicio: Compartir → Añadir a pantalla de inicio. Funciona sin conexión.", "Aggiungi 9 Lives alla schermata Home: Condividi → Aggiungi a Home. Funziona offline.", "Adicione 9 Lives à tela inicial: Compartilhar → Adicionar à Tela de Início. Joga offline.", "Voeg 9 Lives toe aan je startscherm: Delen → Zet op beginscherm. Speelt offline.", "Dodaj 9 Lives do ekranu głównego: Udostępnij → Dodaj do ekranu początkowego. Działa offline.", "9 Lives를 홈 화면에 추가: 공유 → 홈 화면에 추가. 오프라인 플레이 가능.", "把 9 Lives 添加到主屏幕：分享 → 添加到主屏幕。可离线玩。", "9 Lives को होम स्क्रीन पर जोड़ें: शेयर → होम स्क्रीन पर जोड़ें। ऑफ़लाइन चलता है।"],
["Free · no download needed · installable for offline play", "Kostenlos · kein Download nötig · installierbar für Offline-Spiel", "Gratuit · aucun téléchargement · installable pour jouer hors ligne", "無料・ダウンロード不要・オフライン用にインストール可", "Gratis · sin descarga · instalable para jugar sin conexión", "Gratis · nessun download · installabile per giocare offline", "Grátis · sem download · instalável para jogar offline", "Gratis · geen download nodig · installeerbaar voor offline spelen", "Za darmo · bez pobierania · można zainstalować do gry offline", "무료 · 다운로드 불필요 · 오프라인 플레이용 설치 가능", "免费 · 无需下载 · 可安装离线玩", "मुफ़्त · डाउनलोड ज़रूरी नहीं · ऑफ़लाइन खेल के लिए इंस्टॉल करें"],
["Copied!", "Kopiert!", "Copié !", "コピーしました！", "¡Copiado!", "Copiato!", "Copiado!", "Gekopieerd!", "Skopiowano!", "복사됨!", "已复制！", "कॉपी हो गया!"],
["Daily challenge — scored attempt!", "Tägliche Herausforderung — gewerteter Versuch!", "Défi du jour — essai compté !", "デイリーチャレンジ — 記録挑戦！", "Desafío diario: ¡intento puntuado!", "Sfida giornaliera: tentativo valido!", "Desafio diário — tentativa válida!", "Dagelijkse uitdaging — scorende poging!", "Codzienne wyzwanie — punktowana próba!", "데일리 챌린지 — 기록 도전!", "每日挑战——计分尝试！", "दैनिक चुनौती — स्कोर वाला प्रयास!"],
["Daily practice run", "Tägliches Übungsspiel", "Entraînement du jour", "デイリー練習", "Práctica diaria", "Allenamento giornaliero", "Treino diário", "Dagelijkse oefenrun", "Codzienne ćwiczenie", "데일리 연습", "每日练习", "दैनिक अभ्यास"],
# batch6 trap + nap heist
["stuns 0.8s · marks +30% · 92 range","betäubt 0,8s · markiert +30% · 92 Reichweite","étourdit 0,8s · marque +30% · 92 portée","0.8秒スタン・+30%マーク・射程92","aturde 0,8s · marca +30% · 92 alcance","stordisce 0,8s · segna +30% · 92 gittata","atordoa 0,8s · marca +30% · 92 alcance","verdooft 0,8s · markeert +30% · 92 bereik","ogłusza 0,8s · oznacza +30% · 92 zasięg","0.8초 기절 · +30% 표식 · 사거리 92","眩晕0.8秒 · +30%标记 · 射程92","0.8s स्टन · +30% मार्क · 92 रेंज"],
["Purrfect Trap","Schnurrfalle","Piège parfait","にゃん罠","Trampa perfecta","Trappola perfetta","Armadilha perfeita","Perfecte val","Idealna pułapka","완벽한 덫","完美陷阱","परफेक्ट जाल"],
["Trap","Falle","Piège","罠","Trampa","Trappola","Armadilha","Val","Pułapka","덫","陷阱","जाल"],
["Sleeps through everything. Except footsteps.","Schläft durch alles. Außer Schritte.","Dort pendant tout. Sauf les pas.","何があっても寝る。足音以外は。","Duerme pese a todo. Menos pasos.","Dorme nonostante tutto. Tranne i passi.","Dorme apesar de tudo. Menos passos.","Slaapt overal doorheen. Behalve voetstappen.","Śpi mimo wszystko. Oprócz kroków.","뭐든 자요. 발소리만 빼고.","什么都睡得着。除了脚步声。","सब कुछ में सोती है। कदमों के अलावा।"],
["fast enemies · stuns + marks","schnelle Feinde · betäubt + markiert","ennemis rapides · étourdit + marque","速い敵・スタン+マーク","enemigos rápidos · aturde + marca","nemici veloci · stordisce + segna","inimigos rápidos · atordoa + marca","snelle vijanden · verdooft + markeert","szybcy wrogowie · ogłusza + oznacza","빠른 적 · 기절 + 표식","快速敌人 · 眩晕+标记","तेज़ दुश्मन · स्टन + मार्क"],
["snap hits a cluster, longer stun","Schnapp trifft Gruppe, längere Betäubung","le piège touche un groupe, étourdissement plus long","群れにスナップ、スタン延長","golpea a un grupo, aturdimiento más largo","colpisce un gruppo, stordimento più lungo","atinge um grupo, atordoamento maior","slaat een groep, langere verdoving","trafia grupę, dłuższe ogłuszenie","무리를 덮치고 기절 연장","命中一群，眩晕更久","समूह को पकड़ता है, लंबा स्टन"],
["Max 3 Purrfect Traps — the nap has limits.","Max. 3 Schnurrfallen — das Nickerchen hat Grenzen.","Max 3 pièges parfaits — la sieste a ses limites.","にゃん罠は最大3つ — 昼寝にも限度が。","Máx. 3 trampas perfectas: la siesta tiene límites.","Max 3 trappole perfette: il pisolino ha limiti.","Máx. 3 armadilhas perfeitas — a soneca tem limites.","Max 3 perfecte vallen — het dutje heeft grenzen.","Maks. 3 idealne pułapki — drzemka ma granice.","완벽한 덫 최대 3개 — 낮잠에도 한계가.","完美陷阱最多3个——午睡也有极限。","अधिकतम 3 परफेक्ट जाल — झपकी की सीमा है।"],
["The trap is sleeping. It snaps on its own.","Die Falle schläft. Sie schnappt von allein zu.","Le piège dort. Il se déclenche tout seul.","罠は寝ています。勝手に作動します。","La trampa duerme. Se activa sola.","La trappola dorme. Scatta da sola.","A armadilha dorme. Dispara sozinha.","De val slaapt. Hij klapt vanzelf dicht.","Pułapka śpi. Zatrzaskuje się sama.","덫은 자는 중. 알아서 작동해요.","陷阱在睡觉。它会自己触发。","जाल सो रहा है। अपने आप बंद होता है।"],
["SNAP!","SCHNAPP!","CLAC !","バチン！","¡ZAS!","SNAP!","SNAP!","KLAP!","TRZASK!","덥석!","啪！","धड़ाम!"],
["NAP HEIST!","NICKERCHEN-RAUB!","VOL DE SIESTE !","昼寝強盗！","¡ROBO DE SIESTA!","FURTO DEL PISOLINO!","ROUBO DA SONECA!","DUTJESROOF!","KRADZIEŻ DRZEMKI!","낮잠 도둑!","午睡大盗！","झपकी चोरी!"],
["A mouse stole the cushion — tap the 3 yarn barriers!","Eine Maus stahl das Kissen — tippe die 3 Wollbarrieren!","Une souris a volé le coussin — touchez les 3 barrières de laine !","ネズミがクッションを盗んだ — 毛糸バリア3つをタップ！","Un ratón robó el cojín: toca las 3 barreras de lana","Un topo ha rubato il cuscino: tocca le 3 barriere di lana!","Um rato roubou a almofada — toque nas 3 barreiras de lã!","Een muis stal het kussen — tik de 3 garenbarrières!","Mysz ukradła poduszkę — stuknij 3 bariery z włóczki!","쥐가 쿠션을 훔쳤어요 — 실타래 장벽 3개를 누르세요!","老鼠偷了垫子——点3个毛线屏障！","चूहे ने गद्दा चुराया — 3 ऊन बाधाएँ दबाएँ!"],
["🐭 Nap Heist! Tap the 3 yarn barriers to catch the mouse!","🐭 Nickerchen-Raub! Tippe die 3 Wollbarrieren, um die Maus zu fangen!","🐭 Vol de sieste ! Touchez les 3 barrières pour attraper la souris !","🐭 昼寝強盗！毛糸バリア3つでネズミを捕まえよう！","🐭 ¡Robo de siesta! Toca las 3 barreras para atrapar al ratón","🐭 Furto del pisolino! Tocca le 3 barriere per prendere il topo!","🐭 Roubo da soneca! Toque nas 3 barreiras para pegar o rato!","🐭 Dutjesroof! Tik de 3 barrières om de muis te vangen!","🐭 Kradzież drzemki! Stuknij 3 bariery, by złapać mysz!","🐭 낮잠 도둑! 장벽 3개를 눌러 쥐를 잡으세요!","🐭 午睡大盗！点3个屏障抓住老鼠！","🐭 झपकी चोरी! चूहे को पकड़ने के लिए 3 बाधाएँ दबाएँ!"],
["🐭 Nap Heist! Tap the yarn barriers!","🐭 Nickerchen-Raub! Tippe die Wollbarrieren!","🐭 Vol de sieste ! Touchez les barrières de laine !","🐭 昼寝強盗！毛糸バリアをタップ！","🐭 ¡Robo de siesta! Toca las barreras de lana","🐭 Furto del pisolino! Tocca le barriere di lana!","🐭 Roubo da soneca! Toque nas barreiras de lã!","🐭 Dutjesroof! Tik de garenbarrières!","🐭 Kradzież drzemki! Stuknij bariery z włóczki!","🐭 낮잠 도둑! 실타래 장벽을 누르세요!","🐭 午睡大盗！点毛线屏障！","🐭 झपकी चोरी! ऊन बाधाएँ दबाएँ!"],
["CUSHION SAVED!","KISSEN GERETTET!","COUSSIN SAUVÉ !","クッション救出！","¡COJÍN SALVADO!","CUSCINO SALVATO!","ALMOFADA SALVA!","KUSSEN GERED!","PODUSZKA URATOWANA!","쿠션 구출!","垫子得救！","गद्दा बच गया!"],
["Cushion saved! Nap preserved.","Kissen gerettet! Nickerchen bewahrt.","Coussin sauvé ! Sieste préservée.","クッション救出！昼寝は守られた。","¡Cojín salvado! Siesta preservada.","Cuscino salvato! Pisolino preservato.","Almofada salva! Soneca preservada.","Kussen gered! Dutje bewaard.","Poduszka uratowana! Drzemka ocalona.","쿠션 구출! 낮잠을 지켰어요.","垫子得救！午睡保住了。","गद्दा बच गया! झपकी सुरक्षित।"],
["Nap preserved.","Nickerchen bewahrt.","Sieste préservée.","昼寝は守られた。","Siesta preservada.","Pisolino preservato.","Soneca preservada.","Dutje bewaard.","Drzemka ocalona.","낮잠을 지켰어요.","午睡保住了。","झपकी सुरक्षित।"],
["The mouse escaped with the cushion…","Die Maus entkam mit dem Kissen…","La souris s'est enfuie avec le coussin…","ネズミはクッションを持って逃げた…","El ratón escapó con el cojín…","Il topo è fuggito col cuscino…","O rato fugiu com a almofada…","De muis ontsnapte met het kussen…","Mysz uciekła z poduszką…","쥐가 쿠션을 들고 도망쳤어요…","老鼠带着垫子逃走了…","चूहा गद्दा लेकर भाग गया…"],
["stuns 0.8s · marks +30% next hit · 92 range · max 3","betäubt 0,8s · markiert +30% nächster Treffer · 92 Reichweite · max 3","étourdit 0,8s · marque +30% prochain coup · 92 portée · max 3","0.8秒スタン・次撃+30%・射程92・最大3","aturde 0,8s · marca +30% siguiente golpe · 92 alcance · máx 3","stordisce 0,8s · segna +30% prossimo colpo · 92 gittata · max 3","atordoa 0,8s · marca +30% próximo golpe · 92 alcance · máx 3","verdooft 0,8s · markeert +30% volgende treffer · 92 bereik · max 3","ogłusza 0,8s · oznacza +30% następny cios · 92 zasięg · maks 3","0.8초 기절 · 다음 타격 +30% 표식 · 사거리 92 · 최대 3","眩晕0.8秒 · 下一击+30% · 射程92 · 最多3","0.8s स्टन · अगला हिट +30% मार्क · 92 रेंज · अधिकतम 3"],
# batch7 boons + boss mutations
["🎁 Boon draft","🎁 Segenwahl","🎁 Choix de don","🎁 恩恵ドラフト","🎁 Elección de don","🎁 Scelta del dono","🎁 Escolha de dádiva","🎁 Bonuskeuze","🎁 Wybór daru","🎁 축복 선택","🎁 恩赐选择","🎁 वरदान चुनाव"],
["Pick 1 boon. It lasts this Endless run.","Wähle 1 Segen für diesen Endlos-Lauf.","Choisissez 1 don pour cette partie sans fin.","恩恵を1つ選ぼう。このエンドレス中ずっと有効。","Elige 1 don para esta partida infinita.","Scegli 1 dono per questa partita infinita.","Escolha 1 dádiva para esta partida infinita.","Kies 1 bonus voor deze eindeloze run.","Wybierz 1 dar na ten nieskończony bieg.","축복 1개를 고르세요. 이번 무한 모드 동안 유지됩니다.","选择1个恩赐，本次无尽模式有效。","1 वरदान चुनें, इस अंतहीन रन के लिए।"],
["Optional: mutate the next boss wave for +25% boss treats. Never forced.","Optional: nächste Boss-Welle mutieren für +25% Boss-Leckerlis. Nie erzwungen.","Optionnel : muter la prochaine vague de boss pour +25% de friandises. Jamais forcé.","任意：次のボス波を変異させて報酬+25%。強制なし。","Opcional: muta la próxima oleada jefe por +25% premios. Nunca forzado.","Opzionale: muta la prossima ondata boss per +25% premi. Mai forzato.","Opcional: mute a próxima onda de chefe por +25% petiscos. Nunca forçado.","Optioneel: muteer de volgende baasgolf voor +25% snoepjes. Nooit verplicht.","Opcjonalnie: mutuj następną falę bossa za +25% smakołyków. Nigdy wymuszone.","선택: 다음 보스 웨이브 변이 시 보상 +25%. 강제 아님.","可选：变异下一波Boss，奖励+25%。绝不强制。","वैकल्पिक: अगली बॉस वेव बदलें, +25% ट्रीट। कभी मजबूरी नहीं।"],
["Sharpen","Schärfen","Aiguiser","研ぐ","Afilar","Affilare","Afiar","Scherpen","Ostrzenie","날카롭게","磨利","तेज़ करें"],
["All cats +8% damage this run. Stacks.","Alle Katzen +8% Schaden, stapelbar.","Tous les chats +8% dégâts, cumulable.","全猫ダメージ+8%、重ねがけ可。","Todos los gatos +8% daño, acumulable.","Tutti i gatti +8% danni, cumulabile.","Todos os gatos +8% dano, acumulável.","Alle katten +8% schade, stapelt.","Wszystkie koty +8% obrażeń, kumuluje się.","모든 고양이 피해 +8%, 중첩 가능.","所有猫伤害+8%，可叠加。","सभी बिल्लियाँ +8% नुकसान, जुड़ता है।"],
["Landlord","Vermieter","Propriétaire","大家","Casero","Padrone di casa","Senhorio","Huisbaas","Gospodarz","집주인","房东","मकान मालिक"],
["Next room change refunds 100% instead of 70%.","Nächster Raumwechsel erstattet 100% statt 70%.","Prochain changement de pièce : remboursement 100% au lieu de 70%.","次の部屋移動で100%返金（通常70%）。","Próximo cambio de habitación: reembolso 100% en vez de 70%.","Prossimo cambio stanza: rimborso 100% invece di 70%.","Próxima troca de sala: reembolso 100% em vez de 70%.","Volgende kamerwissel: 100% terug in plaats van 70%.","Następna zmiana pokoju: zwrot 100% zamiast 70%.","다음 방 이동 시 70% 대신 100% 환불.","下次换房间100%退款（原70%）。","अगला कमरा बदलने पर 70% की जगह 100% वापसी।"],
["Overclock","Übertakten","Surcadencer","オーバークロック","Sobrecarga","Overclock","Overclock","Overklokken","Przetaktowanie","오버클럭","超频","ओवरक्लॉक"],
["One random cat gains a free tier.","Eine zufällige Katze steigt gratis auf.","Un chat au hasard gagne un niveau gratuit.","ランダムな猫1匹が無料で昇級。","Un gato al azar sube de nivel gratis.","Un gatto a caso sale di livello gratis.","Um gato aleatório sobe de nível grátis.","Een willekeurige kat stijgt gratis een niveau.","Losowy kot awansuje za darmo.","무작위 고양이 한 마리가 무료 승급.","随机一只猫免费升级。","एक यादृच्छिक बिल्ली मुफ़्त स्तर पाती है।"],
["Catnip Cache","Katzenminze-Vorrat","Réserve d'herbe à chat","またたび貯蔵","Reserva de hierba gatera","Scorta di erba gatta","Reserva de catnip","Kattenkruidvoorraad","Zapas kocimiętki","캣닢 비축","猫薄荷储备","कैटनिप भंडार"],
["Treats now, scaled to the wave.","Leckerlis jetzt, wellenabhängig.","Friandises maintenant, selon la vague.","今すぐおやつ、波に応じて増加。","Premios ahora, según la oleada.","Premi ora, in base all'ondata.","Petiscos agora, conforme a onda.","Snoepjes nu, geschaald met de golf.","Smakołyki teraz, zależne od fali.","지금 간식, 웨이브에 비례.","立即获得零食，随波次增加。","अभी ट्रीट, वेव के अनुसार।"],
["Slow Wave","Langsame Welle","Vague lente","スロー波","Oleada lenta","Ondata lenta","Onda lenta","Trage golf","Wolna fala","느린 웨이브","缓慢波次","धीमी वेव"],
["Next 3 waves spawn 15% slower.","Nächste 3 Wellen erscheinen 15% langsamer.","Les 3 prochaines vagues arrivent 15% plus lentement.","次の3波は出現15%遅い。","Las próximas 3 oleadas aparecen 15% más lento.","Le prossime 3 ondate arrivano 15% più lente.","As próximas 3 ondas surgem 15% mais devagar.","Volgende 3 golven spawnen 15% trager.","Następne 3 fale pojawiają się 15% wolniej.","다음 3웨이브 등장 15% 느림.","接下来3波生成慢15%。","अगली 3 वेव 15% धीरे आएँगी।"],
["Second Wind","Zweiter Wind","Second souffle","セカンドウィンド","Segundo aire","Secondo fiato","Segundo fôlego","Tweede adem","Drugi oddech","세컨드 윈드","第二春","दूसरी साँस"],
["+1 life. The nap endures.","+1 Leben. Das Nickerchen hält.","+1 vie. La sieste endure.","ライフ+1。昼寝は続く。","+1 vida. La siesta aguanta.","+1 vita. Il pisolino resiste.","+1 vida. A soneca aguenta.","+1 leven. Het dutje houdt stand.","+1 życie. Drzemka trwa.","생명 +1. 낮잠은 계속됩니다.","生命+1，午睡继续。","+1 जान। झपकी जारी है।"],
["No mutation","Keine Mutation","Aucune mutation","変異なし","Sin mutación","Nessuna mutazione","Sem mutação","Geen mutatie","Bez mutacji","변이 없음","不变异","कोई बदलाव नहीं"],
["🛡️ Shielded boss","🛡️ Geschildeter Boss","🛡️ Boss blindé","🛡️ シールドボス","🛡️ Jefe escudado","🛡️ Boss corazzato","🛡️ Chefe blindado","🛡️ Beschermde baas","🛡️ Osłonięty boss","🛡️ 보호막 보스","🛡️ 护盾Boss","🛡️ ढाल वाला बॉस"],
["👯 Split boss","👯 Teilender Boss","👯 Boss divisé","👯 分裂ボス","👯 Jefe que se divide","👯 Boss che si divide","👯 Chefe que se divide","👯 Splitsende baas","👯 Dzielący się boss","👯 분열 보스","👯 分裂Boss","👯 बँटने वाला बॉस"],
["💨 Hasted boss","💨 Schneller Boss","💨 Boss rapide","💨 高速ボス","💨 Jefe veloz","💨 Boss veloce","💨 Chefe veloz","💨 Snelle baas","💨 Szybki boss","💨 빠른 보스","💨 疾行Boss","💨 तेज़ बॉस"],
["boon chosen!","Segen gewählt!","don choisi !","恩恵を選択！","¡don elegido!","dono scelto!","dádiva escolhida!","bonus gekozen!","dar wybrany!","축복 선택 완료!","恩赐已选！","वरदान चुना गया!"],
["Active boons","Aktive Segen","Dons actifs","有効な恩恵","Dones activos","Doni attivi","Dádivas ativas","Actieve bonussen","Aktywne dary","활성 축복","当前恩赐","सक्रिय वरदान"],
# batch8 aesthetics
["Tap the fish. That's the tutorial.","Tippe den Fisch. Das ist das Tutorial.","Touchez le poisson. C'est le tutoriel.","魚をタップ。それがチュートリアル。","Toca el pez. Ese es el tutorial.","Tocca il pesce. Questo è il tutorial.","Toque no peixe. Esse é o tutorial.","Tik op de vis. Dat is de tutorial.","Stuknij rybę. To jest samouczek.","물고기를 누르세요. 그게 튜토리얼입니다.","点一下鱼。这就是教程。","मछली दबाएँ। यही ट्यूटोरियल है।"],
["Endless boons","Endlose Segen","Dons sans fin","エンドレス恩恵","Dones infinitos","Doni infiniti","Dádivas infinitas","Eindeloze bonussen","Nieskończone dary","무한 축복","无尽恩赐","अंतहीन वरदान"],
["12 languages","12 Sprachen","12 langues","12言語","12 idiomas","12 lingue","12 idiomas","12 talen","12 języków","12개 언어","12种语言","12 भाषाएँ"],
["No account, ever","Kein Konto, niemals","Aucun compte, jamais","アカウント不要、ずっと","Sin cuenta, nunca","Nessun account, mai","Sem conta, nunca","Nooit een account","Bez konta, nigdy","계정 없음, 영원히","永远无需账号","कोई खाता नहीं, कभी नहीं"],
["✨ Juice","✨ Effekte","✨ Effets","✨ 演出","✨ Efectos","✨ Effetti","✨ Efeitos","✨ Effecten","✨ Efekty","✨ 효과","✨ 特效","✨ इफ़ेक्ट"],
["✨ Juice off","✨ Effekte aus","✨ Effets off","✨ 演出オフ","✨ Efectos off","✨ Effetti off","✨ Efeitos off","✨ Effecten uit","✨ Efekty wyłączone","✨ 효과 끔","✨ 特效关","✨ इफ़ेक्ट बंद"],
["Decorative effects off. Calm nap mode.","Deko-Effekte aus. Ruhiger Nickerchen-Modus.","Effets décoratifs off. Mode sieste calme.","装飾演出オフ。穏やかな昼寝モード。","Efectos decorativos off. Modo siesta tranquila.","Effetti decorativi off. Modalità pisolino calmo.","Efeitos decorativos off. Modo soneca calma.","Decoratieve effecten uit. Rustige dutjesmodus.","Efekty dekoracyjne wyłączone. Tryb spokojnej drzemki.","장식 효과 끔. 차분한 낮잠 모드.","装饰特效已关。安静午睡模式。","सजावटी इफ़ेक्ट बंद। शांत झपकी मोड।"],
["Decorative effects on. Sparkles!","Deko-Effekte an. Glitzer!","Effets décoratifs on. Paillettes !","装飾演出オン。キラキラ！","Efectos decorativos on. ¡Brillos!","Effetti decorativi on. Scintille!","Efeitos decorativos on. Brilhos!","Decoratieve effecten aan. Glitters!","Efekty dekoracyjne włączone. Błyskotki!","장식 효과 켬. 반짝반짝!","装饰特效已开。闪闪发光！","सजावटी इफ़ेक्ट चालू। चमक!"],
# batch10 tutorial + cat panel + paw plots
["🐱 Meet the cats","🐱 Katzen kennenlernen","🐱 Voici les chats","🐱 猫たち紹介","🐱 Conoce a los gatos","🐱 Ecco i gatti","🐱 Conheça os gatos","🐱 Ontmoet de katten","🐱 Poznaj koty","🐱 고양이 소개","🐱 认识猫咪","🐱 बिल्लियों से मिलें"],
["🎓 Tutorial","🎓 Tutorial","🎓 Tutoriel","🎓 チュートリアル","🎓 Tutorial","🎓 Tutorial","🎓 Tutorial","🎓 Tutorial","🎓 Samouczek","🎓 튜토리얼","🎓 教程","🎓 ट्यूटोरियल"],
["Next","Weiter","Suivant","次へ","Siguiente","Avanti","Seguinte","Volgende","Dalej","다음","下一步","आगे"],
["Skip tutorial","Tutorial überspringen","Passer le tutoriel","スキップ","Saltar tutorial","Salta tutorial","Pular tutorial","Tutorial overslaan","Pomiń samouczek","튜토리얼 건너뛰기","跳过教程","ट्यूटोरियल छोड़ें"],
["Done","Fertig","Terminé","完了","Listo","Fatto","Pronto","Klaar","Gotowe","완료","完成","हो गया"],
["All 13 defenders. Paw plots 🐾 in path bends give +10% damage.","Alle 13 Verteidiger. Pfotenfelder 🐾 in Kurven geben +10% Schaden.","Les 13 défenseurs. Les cases 🐾 dans les virages donnent +10% de dégâts.","13匹の守り猫。曲がり角の🐾マスはダメージ+10%。","Los 13 defensores. Las casillas 🐾 en curvas dan +10% de daño.","I 13 difensori. Le caselle 🐾 nelle curve danno +10% danni.","Os 13 defensores. Casas 🐾 nas curvas dão +10% de dano.","Alle 13 verdedigers. Pootvakken 🐾 in bochten geven +10% schade.","13 obrońców. Pola 🐾 na zakrętach dają +10% obrażeń.","방어자 13마리. 코너의 🐾 타일은 피해 +10%.","全部13只防御猫。弯道🐾格伤害+10%。","सभी 13 रक्षक। मोड़ पर 🐾 टाइल +10% नुकसान।"],
["Paw plot +10% damage","Pfotenfeld +10% Schaden","Case patte +10% dégâts","🐾マス ダメージ+10%","Casilla pata +10% daño","Casella zampa +10% danni","Casa pata +10% dano","Pootvak +10% schade","Pole łapy +10% obrażeń","🐾 타일 피해 +10%","🐾格 伤害+10%","🐾 टाइल +10% नुकसान"],
["🐾 Paw plot! +10% damage.","🐾 Pfotenfeld! +10% Schaden.","🐾 Case patte ! +10% dégâts.","🐾マス！ダメージ+10%。","🐾 ¡Casilla pata! +10% daño.","🐾 Casella zampa! +10% danni.","🐾 Casa pata! +10% dano.","🐾 Pootvak! +10% schade.","🐾 Pole łapy! +10% obrażeń.","🐾 타일! 피해 +10%.","🐾格！伤害+10%。","🐾 टाइल! +10% नुकसान।"],
["🐟 Treats & lives","🐟 Leckerlis & Leben","🐟 Friandises et vies","🐟 おやつと命","🐟 Premios y vidas","🐟 Premi e vite","🐟 Petiscos e vidas","🐟 Snoepjes en levens","🐟 Smakołyki i życia","🐟 간식과 목숨","🐟 零食与生命","🐟 ट्रीट और जान"],
["Treats buy cats. Leaked enemies cost lives (9 total, bosses 2).","Leckerlis kaufen Katzen. Gegner am Schlafplatz kosten Leben — du hast 9. Bosse kosten 2.","Les friandises achètent des chats. Les ennemis au lieu de sieste coûtent des vies — 9 au total. Boss : 2.","おやつで猫を買う。昼寝場所に着いた敵は命を奪う（9つ）。ボスは2つ。","Los premios compran gatos. Los enemigos en la siesta cuestan vidas: tienes 9. Jefes: 2.","I premi comprano gatti. I nemici al pisolino costano vite: ne hai 9. Boss: 2.","Petiscos compram gatos. Inimigos na soneca custam vidas: você tem 9. Chefes: 2.","Snoepjes kopen katten. Vijanden bij de dutplek kosten levens — je hebt er 9. Bazen: 2.","Smakołyki kupują koty. Wrogowie przy drzemce kosztują życia — masz 9. Bossowie: 2.","간식으로 고양이를 사세요. 낮잠 자리에 닿은 적은 목숨을 깎아요(9개). 보스는 2개.","零食买猫。敌人到达午睡点扣生命（共9条），Boss扣2条。","ट्रीट से बिल्लियाँ खरीदें। झपकी तक पहुँचे दुश्मन जान लेते हैं — 9 हैं। बॉस 2।"],
["🐱 Open the Cat-alogue","🐱 Katalog öffnen","🐱 Ouvrir le catalogue","🐱 カタログを開く","🐱 Abre el gatálogo","🐱 Apri il catalogo","🐱 Abra o catálogo","🐱 Open de catalogus","🐱 Otwórz katalog","🐱 카탈로그 열기","🐱 打开猫咪目录","🐱 सूची खोलें"],
["Tap CATS to see all 13 defenders, their costs and roles.","Tippe KATZEN für alle 13 Verteidiger, Kosten und Rollen.","Touchez CHATS pour les 13 défenseurs, coûts et rôles.","CATSをタップで13匹・費用・役割を表示。","Toca GATOS para ver los 13 defensores, costes y roles.","Tocca GATTI per i 13 difensori, costi e ruoli.","Toque GATOS para os 13 defensores, custos e funções.","Tik KATTEN voor alle 13 verdedigers, kosten en rollen.","Stuknij KOTY, by zobaczyć 13 obrońców, koszty i role.","CATS를 눌러 방어자 13마리, 비용, 역할을 보세요.","点CATS查看13只猫、费用和定位。","CATS दबाकर 13 रक्षक, लागत और भूमिका देखें।"],
["👆 Pick a cat","👆 Katze wählen","👆 Choisis un chat","👆 猫を選ぶ","👆 Elige un gato","👆 Scegli un gatto","👆 Escolha um gato","👆 Kies een kat","👆 Wybierz kota","👆 고양이 선택","👆 选一只猫","👆 बिल्ली चुनें"],
["Tap a cat card. Cheap Hairball is a great first pick. The tray slides away.","Tippe eine Katzenkarte. Günstiger Haarball ist ein guter Start.","Touchez une carte chat. La boule de poils pas chère est un bon début.","猫カードをタップ。安い毛玉がおすすめ。","Toca una carta. La bola de pelo barata es gran inicio.","Tocca una carta gatto. La palla di pelo economica è ottima.","Toque num cartão. A bola de pelo barata é ótimo começo.","Tik een katkaart. Goedkope Haarbal is een goede start.","Stuknij kartę kota. Tani kłaczek to dobry start.","고양이 카드를 누르세요. 저렴한 헤어볼이 좋아요.","点猫卡。便宜的毛球是很好的首选。","बिल्ली कार्ड दबाएँ। सस्ता हेयरबॉल बढ़िया शुरुआत है।"],
["🎯 Ghost + range ring","🎯 Geist + Reichweite","🎯 Fantôme et portée","🎯 ゴーストと射程","🎯 Fantasma y alcance","🎯 Fantasma e gittata","🎯 Fantasma e alcance","🎯 Spook en bereik","🎯 Duch i zasięg","🎯 고스트와 사거리","🎯 虚影与射程","🎯 घोस्ट और रेंज"],
["Tap a tile: ghost + range ring show. Tap again or ✓ to place. Paw plots 🐾 give +10% damage.","Tippe ein Bodenfeld: Geist und Reichweitenring erscheinen. Nochmal tippen oder ✓ zum Platzieren. Pfotenfelder 🐾 geben +10% Schaden.","Touchez une case : fantôme et anneau de portée. Touchez encore ou ✓ pour placer. Cases 🐾 : +10% dégâts.","床をタップでゴーストと射程リング。再タップか✓で配置。🐾マスは+10%。","Toca una casilla: fantasma y anillo de alcance. Toca otra vez o ✓ para colocar. Casillas 🐾: +10% daño.","Tocca una casella: fantasma e anello di gittata. Tocca ancora o ✓ per piazzare. Caselle 🐾: +10% danni.","Toque numa casa: fantasma e anel de alcance. Toque de novo ou ✓ para colocar. Casas 🐾: +10% dano.","Tik een tegel: spook en bereikring. Tik nogmaals of ✓ om te plaatsen. Pootvakken 🐾: +10% schade.","Stuknij pole: duch i pierścień zasięgu. Stuknij ponownie lub ✓, by postawić. Pola 🐾: +10% obrażeń.","바닥 타일을 누르면 고스트와 사거리 링이 보여요. 다시 누르거나 ✓로 배치. 🐾 타일은 +10%.","点地板格显示虚影和射程圈。再点或✓放置。🐾格+10%伤害。","फर्श टाइल दबाएँ: घोस्ट और रेंज रिंग दिखेगी। फिर दबाएँ या ✓ से रखें। 🐾 टाइल +10%।"],
["🌊 Send the wave","🌊 Welle senden","🌊 Envoyer la vague","🌊 ウェーブ開始","🌊 Envía la oleada","🌊 Invia l'ondata","🌊 Envie a onda","🌊 Stuur de golf","🌊 Wyślij falę","🌊 웨이브 보내기","🌊 发送波次","🌊 वेव भेजें"],
["Send Wave when ready. Sending early earns a decaying treat bonus.","Sende die Welle, wenn bereit. Früh senden gibt schwindenden Bonus.","Envoyez la vague quand prêt. Tôt = bonus qui diminue.","準備できたら開始。早いほどボーナス大。","Envía cuando estés listo. Antes = bonus que decae.","Invia quando sei pronto. Prima = bonus che cala.","Envie quando pronto. Cedo = bônus que diminui.","Stuur als je klaar bent. Vroeg = bonus die afneemt.","Wyślij, gdy gotowy. Wcześniej = malejący bonus.","준비되면 보내세요. 일찍 보내면 보너스.","准备好就发送。越早奖励越多。","तैयार हों तो भेजें। जल्दी भेजने पर बोनस।"],
["⬆️ Upgrade or sell","⬆️ Aufwerten oder verkaufen","⬆️ Améliorer ou vendre","⬆️ 強化か売却","⬆️ Mejora o vende","⬆️ Potenzia o vendi","⬆️ Melhore ou venda","⬆️ Upgrade of verkoop","⬆️ Ulepsz lub sprzedaj","⬆️ 업그레이드/판매","⬆️ 升级或出售","⬆️ अपग्रेड या बेचें"],
["Tap a placed cat to upgrade it (3 tiers) or sell it back for 70%.","Tippe eine platzierte Katze zum Aufwerten (3 Stufen) oder Verkauf für 70%.","Touchez un chat placé pour l'améliorer (3 niveaux) ou le vendre 70%.","置いた猫をタップで強化（3段階）か70%で売却。","Toca un gato colocado para mejorarlo (3 niveles) o venderlo al 70%.","Tocca un gatto piazzato per potenziarlo (3 livelli) o venderlo al 70%.","Toque num gato colocado para melhorar (3 níveis) ou vender por 70%.","Tik een geplaatste kat om te upgraden (3 niveaus) of 70% verkopen.","Stuknij postawionego kota, by ulepszyć (3 poziomy) lub sprzedać za 70%.","배치한 고양이를 눌러 업그레이드(3단계)하거나 70%에 판매하세요.","点已放置的猫升级（3级）或以70%出售。","रखी बिल्ली दबाकर अपग्रेड (3 स्तर) या 70% में बेचें।"],
["🐟 Scatter, pause, speed","🐟 Streuen, Pause, Tempo","🐟 Dispersion, pause, vitesse","🐟 ばらまき・一時停止・速度","🐟 Dispersar, pausa, velocidad","🐟 Spargi, pausa, velocità","🐟 Espalhar, pausa, velocidade","🐟 Strooien, pauze, snelheid","🐟 Rozrzut, pauza, prędkość","🐟 뿌리기·일시정지·속도","🐟 撒零食、暂停、速度","🐟 बिखेरें, पॉज़, गति"],
["Scatter slows all enemies (25 🐟). Pause/speed up top.","Streuen verlangsamt alle Gegner für 25 Leckerlis. Pause und Tempo oben.","La dispersion ralentit tous les ennemis pour 25 friandises. Pause et vitesse en haut.","ばらまきは25おやつで全敵スロー。一時停止と速度は上。","Dispersar ralentiza a todos por 25 premios. Pausa y velocidad arriba.","Spargi rallenta tutti per 25 premi. Pausa e velocità in alto.","Espalhar desacelera todos por 25 petiscos. Pausa e velocidade no topo.","Strooien vertraagt iedereen voor 25 snoepjes. Pauze en snelheid bovenaan.","Rozrzut spowalnia wszystkich za 25 smakołyków. Pauza i prędkość na górze.","뿌리기는 간식 25개로 모든 적을 늦춰요. 일시정지와 속도는 위쪽.","撒零食花25个减速所有敌人。暂停和速度在上方。","बिखेरें 25 ट्रीट में सबको धीमा करता है। पॉज़ और गति ऊपर।"],
["😴 Defend the nap!","😴 Verteidige das Nickerchen!","😴 Défends la sieste !","😴 昼寝を守れ！","😴 ¡Defiende la siesta!","😴 Difendi il pisolino!","😴 Defenda a soneca!","😴 Verdedig het dutje!","😴 Broń drzemki!","😴 낮잠을 지키세요!","😴 守护午睡！","😴 झपकी बचाएँ!"],
["Survive 99 waves, 5 rooms. Meet the cats from title or tray. Good luck!","Überlebe 99 Wellen in 5 Räumen. Katzen jederzeit über Titel oder Fach. Viel Glück!","Survis 99 vagues dans 5 pièces. Voici les chats depuis le titre ou le tiroir. Bonne chance !","5部屋99ウェーブを生き延びよう。猫紹介はタイトルかトレイから。","Sobrevive 99 oleadas en 5 cuartos. Conoce a los gatos desde título o bandeja. ¡Suerte!","Sopravvivi 99 ondate in 5 stanze. Ecco i gatti da titolo o vassoio. Buona fortuna!","Sobreviva 99 ondas em 5 cômodos. Conheça os gatos no título ou bandeja. Boa sorte!","Overleef 99 golven in 5 kamers. Ontmoet katten via titel of lade. Succes!","Przetrwaj 99 fal w 5 pokojach. Poznaj koty z tytułu lub tacy. Powodzenia!","5개 방 99웨이브를 버티세요. 고양이 소개는 타이틀이나 트레이에서. 행운을 빌어요!","在5个房间撑过99波。可从标题或托盘认识猫咪。祝好运！","5 कमरों में 99 वेव बचें। बिल्लियों से टाइटल या ट्रे से मिलें। शुभकामनाएँ!"],
["Lobs hairballs at groups. Cheap and cheerful.","Wirft Haarballen auf Gruppen. Günstig und fröhlich.","Lance des boules de poils sur les groupes. Pas cher et joyeux.","毛玉を集団に投げる。安くて陽気。","Lanza bolas de pelo a grupos. Barato y alegre.","Lancia palle di pelo sui gruppi. Economico e allegro.","Arremessa bolas de pelo em grupos. Barato e alegre.","Gooit haarballen naar groepen. Goedkoop en vrolijk.","Rzuca kłaczkami w grupy. Tanio i wesoło.","헤어볼을 무리에 던져요. 싸고 명랑해요.","向群体扔毛球。便宜又欢乐。","समूहों पर हेयरबॉल फेंकता है। सस्ता और खुश।"],
["Long-range beam that marks prey so other cats hit harder.","Fernstrahl markiert Beute, andere Katzen treffen härter.","Faisceau longue portée qui marque la proie pour les autres chats.","長射程ビームで獲物をマークし味方の火力アップ。","Rayo lejano que marca presas para que otros peguen más.","Raggio lontano che marca la preda per gli altri gatti.","Feixe distante que marca a presa para outros gatos.","Verre straal markeert prooi zodat anderen harder raken.","Daleki promień oznacza ofiarę dla innych kotów.","긴 사거리 빔으로 먹이를 표시해 아군이 세게 쳐요.","远程光束标记猎物，让其他猫打得更痛。","लंबी रेंज बीम शिकार को मार्क करती है।"],
["Splash damage for crowds, with a slowing catnip haze at L3.","Flächenschaden für Mengen, L3 mit verlangsamendem Dunst.","Dégâts de zone pour les foules, brume lente au N3.","集団への範囲ダメージ、L3でスロー霧。","Daño en área para multitudes, niebla lenta en N3.","Danno ad area per folle, nebbia lenta a L3.","Dano em área para multidões, névoa lenta no N3.","Gebiedsschade voor menigten, vertragende mist op L3.","Obrażenia obszarowe, na L3 spowalniająca mgła.","무리 광역 피해, L3에서 둔화 안개.","群体溅射伤害，L3带减速猫薄荷雾。","भीड़ पर स्प्लैश नुकसान, L3 पर धीमा धुंध।"],
["Slows everything nearby and makes them take +15% damage.","Verlangsamt alles in der Nähe, +15% Schaden für sie.","Ralentit tout près et +15% de dégâts subis.","近くの敵をスローし被ダメージ+15%。","Ralentiza lo cercano y +15% de daño recibido.","Rallenta tutto vicino e +15% danni subiti.","Desacelera tudo perto e +15% de dano recebido.","Vertraagt alles dichtbij, +15% schade voor hen.","Spowalnia wszystko w pobliżu, +15% obrażeń.","근처 모든 적 둔화, 받는 피해 +15%.","减速附近所有敌人，使其受伤+15%。","पास के सबको धीमा, +15% नुकसान।"],
["Huge single-target damage from inside the box.","Riesiger Einzelzielschaden aus der Box.","Énormes dégâts mono-cible depuis la boîte.","箱の中から単体大ダメージ。","Daño enorme a un objetivo desde la caja.","Danni enormi a bersaglio singolo dalla scatola.","Dano enorme em alvo único de dentro da caixa.","Enorme enkeldoelschade vanuit de doos.","Ogromne obrażenia jednego celu z pudełka.","상자 안에서 단일 대상 큰 피해.","在箱子里造成巨大单体伤害。","डिब्बे से भारी एकल नुकसान।"],
["Bakes bonus treats while a wave is running.","Backt Bonus-Leckerlis während einer Welle.","Cuisine des friandises bonus pendant une vague.","ウェーブ中にボーナスおやつを焼く。","Hornea premios extra durante la oleada.","Cuoce premi bonus durante l'ondata.","Assa petiscos bônus durante a onda.","Bakt bonus-snoepjes tijdens een golf.","Piecze bonusowe smakołyki podczas fali.","웨이브 중 보너스 간식을 구워요.","波次进行时烘焙额外零食。","वेव के दौरान बोनस ट्रीट बेक करता है।"],
["Tangles and slows fast rushers.","Verheddert und verlangsamt schnelle Gegner.","Emmêle et ralentit les rapides.","速い敵を絡めてスロー。","Enreda y ralentiza a los rápidos.","Aggroviglia e rallenta i veloci.","Emaranha e desacelera os rápidos.","Verstrikt en vertraagt snelle vijanden.","Plącze i spowalnia szybkich.","빠른 적을 얽어 늦춰요.","缠住并减速快速敌人。","तेज़ दुश्मनों को उलझाकर धीमा करता है।"],
["Extreme-range sniper for far-away problems.","Scharfschütze mit Extremreichweite.","Sniper à portée extrême.","超長射程スナイパー。","Francotirador de alcance extremo.","Cecchino a gittata estrema.","Atirador de alcance extremo.","Scherpschutter met extreem bereik.","Snajper o ekstremalnym zasięgu.","극장거리 저격수.","超远射程狙击手。","अत्यधिक रेंज स्नाइपर।"],
["Boosts neighboring cats to fire faster.","Nachbarkatzen feuern schneller.","Les chats voisins tirent plus vite.","隣の猫の発射速度アップ。","Los gatos vecinos disparan más rápido.","I gatti vicini sparano più veloce.","Gatos vizinhos atiram mais rápido.","Buurkatten schieten sneller.","Sąsiednie koty strzelają szybciej.","이웃 고양이가 더 빨리 쏴요.","让邻近猫射击更快。","पड़ोसी बिल्लियाँ तेज़ फायर करती हैं।"],
["Poison that melts tanky enemies over time.","Gift schmilzt zähe Gegner über Zeit.","Poison qui fond les ennemis coriaces.","毒で硬い敵を溶かす。","Veneno que derrite enemigos duros.","Veleno che scioglie i nemici duri.","Veneno que derrete inimigos duros.","Gif smelt taaie vijanden.","Trucizna topi twardych wrogów.","독으로 단단한 적을 녹여요.","毒液慢慢融化坦克敌人。","ज़हर सख्त दुश्मनों को पिघलाता है।"],
["Chain lightning that zaps packed groups.","Kettenblitz für dichte Gruppen.","Éclair en chaîne pour groupes serrés.","密集集団への連鎖稲妻。","Rayo en cadena para grupos apretados.","Fulmine a catena per gruppi fitti.","Raio em cadeia para grupos juntos.","Kettingbliksem voor dichte groepen.","Błyskawica łańcuchowa na gęste grupy.","빽빽한 무리에 연쇄 번개.","连锁闪电电击密集群体。","घने समूहों पर चेन बिजली।"],
["Steals bonus treats with every hit.","Stiehlt Bonus-Leckerlis bei jedem Treffer.","Vole des friandises bonus à chaque coup.","ヒットごとにボーナスおやつを盗む。","Roba premios extra con cada golpe.","Ruba premi bonus a ogni colpo.","Rouba petiscos bônus a cada golpe.","Steelt bonus-snoepjes bij elke treffer.","Kradnie bonusowe smakołyki co trafienie.","맞힐 때마다 보너스 간식을 훔쳐요.","每次命中偷取额外零食。","हर हिट पर बोनस ट्रीट चुराता है।"],
["Sleeps until stepped on, then stuns and marks. Max 3.","Schläft bis zum Drauftreten, dann Betäubung und Markierung. Max 3.","Dort jusqu'au pas, puis étourdit et marque. Max 3.","踏まれるまで寝て、スタン＆マーク。最大3。","Duerme hasta que lo pisan: aturde y marca. Máx 3.","Dorme finché calpestato: stordisce e marca. Max 3.","Dorme até pisarem: atordoa e marca. Máx 3.","Slaapt tot erop gestapt: verdooft en markeert. Max 3.","Śpi, aż ktoś wejdzie: ogłusza i oznacza. Maks 3.","밟힐 때까지 자다가 기절+표시. 최대 3.","睡到被踩才眩晕并标记。最多3个。","पैर पड़ने तक सोता है, फिर स्टन+मार्क। अधिकतम 3।"],
["⏰ Early call bonus","⏰ Frühbonus","⏰ Bonus d'appel anticipé","⏰ 早呼びボーナス","⏰ Bonus anticipado","⏰ Bonus anticipo","⏰ Bônus antecipado","⏰ Vroegbonus","⏰ Bonus wczesnego wezwania","⏰ 조기 호출 보너스","⏰ 提前召唤奖励","⏰ जल्दी बोनस"],
["Send the next wave early to earn bonus treats. The bonus decays fast!","Sende die nächste Welle früh für Bonus. Er schwindet schnell!","Envoyez la vague tôt pour un bonus. Il diminue vite !","次のウェーブを早く送るとボーナス。すぐ減る！","Envía la oleada pronto para bonus. ¡Decae rápido!","Invia presto l'ondata per il bonus. Cala in fretta!","Envie a onda cedo para bônus. Diminui rápido!","Stuur de golf vroeg voor bonus. Neemt snel af!","Wyślij falę wcześniej po bonus. Szybko maleje!","다음 웨이브를 일찍 보내 보너스 받으세요. 빨리 줄어요!","提前发送下一波得奖励，衰减很快！","अगली वेव जल्दी भेजकर बोनस लें। तेज़ी से घटता है!"],
["🐶 Dogs + upgrades","🐶 Hunde + Aufwertungen","🐶 Chiens et améliorations","🐶 犬と強化","🐶 Perros y mejoras","🐶 Cani e potenziamenti","🐶 Cães e melhorias","🐶 Honden en upgrades","🐶 Psy i ulepszenia","🐶 개와 업그레이드","🐶 狗与升级","🐶 कुत्ते + अपग्रेड"],
["Dogs are fast. Tap a placed cat to upgrade or sell it.","Hunde sind schnell. Tippe eine Katze zum Aufwerten oder Verkaufen.","Les chiens sont rapides. Touchez un chat pour améliorer ou vendre.","犬は速い。置いた猫をタップで強化か売却。","Los perros son rápidos. Toca un gato para mejorar o vender.","I cani sono veloci. Tocca un gatto per potenziare o vendere.","Cães são rápidos. Toque num gato para melhorar ou vender.","Honden zijn snel. Tik een kat om te upgraden of verkopen.","Psy są szybkie. Stuknij kota, by ulepszyć lub sprzedać.","개는 빨라요. 고양이를 눌러 업그레이드/판매하세요.","狗很快。点猫升级或出售。","कुत्ते तेज़ हैं। बिल्ली दबाकर अपग्रेड/बेचें।"],
["🍽️ Boss wave","🍽️ Boss-Welle","🍽️ Vague boss","🍽️ ボスウェーブ","🍽️ Oleada jefe","🍽️ Ondata boss","🍽️ Onda chefe","🍽️ Baasgolf","🍽️ Fala bossa","🍽️ 보스 웨이브","🍽️ Boss波","🍽️ बॉस वेव"],
["Every 5th wave is a boss. Leaks cost 2 lives — focus fire by tapping the boss.","Jede 5. Welle ist ein Boss. Lecks kosten 2 Leben — Boss antippen für Fokusfeuer.","Chaque 5e vague est un boss. Fuites = 2 vies — touchez le boss pour concentrer.","5ウェーブごとにボス。漏れは命2つ。ボスをタップで集中攻撃。","Cada 5 oleadas, un jefe. Fugas cuestan 2 vidas: toca al jefe para enfocar.","Ogni 5 ondate un boss. Fughe = 2 vite: tocca il boss per concentrare.","A cada 5 ondas, um chefe. Vazamentos custam 2 vidas: toque no chefe.","Elke 5e golf een baas. Lekken kosten 2 levens — tik de baas voor focus.","Co 5 fala boss. Przecieki kosztują 2 życia — stuknij bossa.","5웨이브마다 보스. 새면 목숨 2개. 보스를 눌러 집중 공격.","每5波一个Boss。漏怪扣2命，点Boss集火。","हर 5वीं वेव बॉस। लीक पर 2 जान — बॉस दबाकर फोकस।"],
["🗺️ New room","🗺️ Neuer Raum","🗺️ Nouvelle pièce","🗺️ 新しい部屋","🗺️ Cuarto nuevo","🗺️ Nuova stanza","🗺️ Novo cômodo","🗺️ Nieuwe kamer","🗺️ Nowy pokój","🗺️ 새 방","🗺️ 新房间","🗺️ नया कमरा"],
["Rooms change every 5 waves. Cats refund 70% so you can rebuild for the new path.","Räume wechseln alle 5 Wellen. Katzen 70% Rückerstattung zum Umbau.","Les pièces changent toutes les 5 vagues. Remboursement 70% pour reconstruire.","部屋は5ウェーブごとに変化。猫は70%返金で再配置。","Los cuartos cambian cada 5 oleadas. Reembolso 70% para reconstruir.","Le stanze cambiano ogni 5 ondate. Rimborso 70% per ricostruire.","Cômodos mudam a cada 5 ondas. Reembolso 70% para reconstruir.","Kamers wisselen elke 5 golven. 70% terug om te herbouwen.","Pokoje zmieniają się co 5 fal. Zwrot 70% na przebudowę.","방은 5웨이브마다 바뀌고 고양이는 70% 환불돼요.","房间每5波更换，猫退70%重建。","कमरे हर 5 वेव बदलते हैं। बिल्लियाँ 70% वापस।"],
["📬 The Mailman","📬 Der Briefträger","📬 Le facteur","📬 郵便屋さん","📬 El cartero","📬 Il postino","📬 O carteiro","📬 De postbode","📬 Listonosz","📬 우편배달부","📬 邮递员","📬 डाकिया"],
["Tough and steady. Slow him with Grumpy or Yarn, then melt him.","Zäh und stetig. Mit Grumpy oder Wolle verlangsamen, dann schmelzen.","Coriace et régulier. Ralentis-le avec Grumpy ou laine, puis fonds-le.","硬くて安定。グランピーや毛糸でスローして溶かそう。","Duro y constante. Ralentízalo con Gruñón o lana y derrítelo.","Duro e costante. Rallentalo con Scontroso o lana, poi scioglilo.","Duro e constante. Desacelere com Rabugento ou lã e derreta.","Taai en gestaag. Vertraag met Grumpy of garen, smelt hem.","Twardy i stały. Spowolnij Zrzędą lub włóczką i stop go.","단단하고 꾸준해요. 심술/실로 늦추고 녹이세요.","又硬又稳。用暴躁或毛线减速再融化他。","सख्त और स्थिर। ग्रंपी/ऊन से धीमा करके पिघलाएँ।"],

]
# pattern templates per lang: send wave, wave incoming, ready, wave N colon
PAT = {
 "de": [
  [
   "Send Wave {n}",
   "Welle {n} starten"
  ],
  [
   "Resume wave {n}",
   "Welle {n} fortsetzen"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Welle {n} kommt — haltet die Linie."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} bereit — leeres Bodenfeld tippen."
  ],
  [
   "Wave {n}:",
   "Welle {n}:"
  ],
  [
   "Best: wave {n}",
   "Rekord: Welle {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Übung — Rekord: Welle {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Willkommen zurück. Welle {n} starten, wenn bereit."
  ],
  [
   "Focusing fire on the {name}!",
   "Feuer auf {name} konzentriert!"
  ]
 ],
 "fr": [
  [
   "Send Wave {n}",
   "Envoyer la vague {n}"
  ],
  [
   "Resume wave {n}",
   "Reprendre la vague {n}"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Vague {n} en approche — tenez la ligne."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} prêt — touchez une case libre."
  ],
  [
   "Wave {n}:",
   "Vague {n} :"
  ],
  [
   "Best: wave {n}",
   "Record : vague {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Entraînement — record : vague {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Bon retour. Envoyez la vague {n} quand vous êtes prêt."
  ],
  [
   "Focusing fire on the {name}!",
   "Feu concentré sur {name} !"
  ]
 ],
 "ja": [
  [
   "Send Wave {n}",
   "ウェーブ{n}開始"
  ],
  [
   "Resume wave {n}",
   "ウェーブ{n}から再開"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "ウェーブ{n}接近 — ラインを守れ。"
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name}準備完了 — 空きタイルをタップ。"
  ],
  [
   "Wave {n}:",
   "ウェーブ{n}："
  ],
  [
   "Best: wave {n}",
   "ベスト：ウェーブ{n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "練習 — 記録：ウェーブ{n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "おかえり。準備できたらウェーブ{n}開始。"
  ],
  [
   "Focusing fire on the {name}!",
   "{name}に集中攻撃！"
  ]
 ],
 "es": [
  [
   "Send Wave {n}",
   "Enviar oleada {n}"
  ],
  [
   "Resume wave {n}",
   "Continuar oleada {n}"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Oleada {n} en camino: mantén la línea."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} listo: toca una casilla libre."
  ],
  [
   "Wave {n}:",
   "Oleada {n}:"
  ],
  [
   "Best: wave {n}",
   "Récord: oleada {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Práctica — récord: oleada {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Bienvenido. Envía la oleada {n} cuando estés listo."
  ],
  [
   "Focusing fire on the {name}!",
   "¡Fuego concentrado en {name}!"
  ]
 ],
 "it": [
  [
   "Send Wave {n}",
   "Invia ondata {n}"
  ],
  [
   "Resume wave {n}",
   "Riprendi ondata {n}"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Ondata {n} in arrivo: tieni la linea."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} pronto: tocca una casella libera."
  ],
  [
   "Wave {n}:",
   "Ondata {n}:"
  ],
  [
   "Best: wave {n}",
   "Record: ondata {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Pratica — record: ondata {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Bentornato. Invia l'ondata {n} quando sei pronto."
  ],
  [
   "Focusing fire on the {name}!",
   "Fuoco concentrato su {name}!"
  ]
 ],
 "pt": [
  [
   "Send Wave {n}",
   "Enviar onda {n}"
  ],
  [
   "Resume wave {n}",
   "Continuar onda {n}"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Onda {n} a caminho — segure a linha."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} pronto — toque numa casa livre."
  ],
  [
   "Wave {n}:",
   "Onda {n}:"
  ],
  [
   "Best: wave {n}",
   "Recorde: onda {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Treino — recorde: onda {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Bem-vindo de volta. Envie a onda {n} quando estiver pronto."
  ],
  [
   "Focusing fire on the {name}!",
   "Fogo concentrado em {name}!"
  ]
 ],
 "nl": [
  [
   "Send Wave {n}",
   "Stuur golf {n}"
  ],
  [
   "Resume wave {n}",
   "Hervat golf {n}"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Golf {n} onderweg — houd de linie."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} klaar — tik op een lege tegel."
  ],
  [
   "Wave {n}:",
   "Golf {n}:"
  ],
  [
   "Best: wave {n}",
   "Record: golf {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Oefenen — record: golf {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Welkom terug. Stuur golf {n} als je klaar bent."
  ],
  [
   "Focusing fire on the {name}!",
   "Vuur gericht op {name}!"
  ]
 ],
 "pl": [
  [
   "Send Wave {n}",
   "Wyślij falę {n}"
  ],
  [
   "Resume wave {n}",
   "Wznów falę {n}"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "Fala {n} nadchodzi — trzymaj linię."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} gotowy — stuknij puste pole."
  ],
  [
   "Wave {n}:",
   "Fala {n}:"
  ],
  [
   "Best: wave {n}",
   "Rekord: fala {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "Trening — rekord: fala {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "Witaj z powrotem. Wyślij falę {n}, gdy będziesz gotowy."
  ],
  [
   "Focusing fire on the {name}!",
   "Skupiam ogień na: {name}!"
  ]
 ],
 "ko": [
  [
   "Send Wave {n}",
   "웨이브 {n} 보내기"
  ],
  [
   "Resume wave {n}",
   "웨이브 {n} 이어하기"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "웨이브 {n} 접근 중 — 라인을 지키세요."
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} 준비 완료 — 빈 타일을 누르세요."
  ],
  [
   "Wave {n}:",
   "웨이브 {n}:"
  ],
  [
   "Best: wave {n}",
   "최고 기록: 웨이브 {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "연습 — 기록: 웨이브 {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "돌아오신 걸 환영합니다. 준비되면 웨이브 {n}을 보내세요."
  ],
  [
   "Focusing fire on the {name}!",
   "{name}에게 집중 공격!"
  ]
 ],
 "zh": [
  [
   "Send Wave {n}",
   "发送第{n}波"
  ],
  [
   "Resume wave {n}",
   "继续第{n}波"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "第{n}波来袭——守住防线。"
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name}就绪——点一块空地板。"
  ],
  [
   "Wave {n}:",
   "第{n}波："
  ],
  [
   "Best: wave {n}",
   "最佳：第{n}波"
  ],
  [
   "Practice — scored best: wave {n}",
   "练习——纪录：第{n}波"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "欢迎回来。准备好就发送第{n}波。"
  ],
  [
   "Focusing fire on the {name}!",
   "集中火力攻击{name}！"
  ]
 ],
 "hi": [
  [
   "Send Wave {n}",
   "वेव {n} भेजें"
  ],
  [
   "Resume wave {n}",
   "वेव {n} जारी रखें"
  ],
  [
   "Wave {n} incoming — hold the line.",
   "वेव {n} आ रही है — लाइन संभालें।"
  ],
  [
   "{name} ready — tap an empty floor tile.",
   "{name} तैयार — खाली टाइल दबाएँ।"
  ],
  [
   "Wave {n}:",
   "वेव {n}:"
  ],
  [
   "Best: wave {n}",
   "सर्वश्रेष्ठ: वेव {n}"
  ],
  [
   "Practice — scored best: wave {n}",
   "अभ्यास — रिकॉर्ड: वेव {n}"
  ],
  [
   "Welcome back. Send wave {n} when ready.",
   "वापसी पर स्वागत है। तैयार हों तो वेव {n} भेजें।"
  ],
  [
   "Focusing fire on the {name}!",
   "{name} पर आग केंद्रित!"
  ]
 ]
}
dicts = {lang:{row[0]:row[i+1] for row in R} for i,lang in enumerate(LANGS)}
JS = """
<script type="module">
/* i18n: 12 languages, auto-detect, switcher, gameplay untouched */
(()=>{const [_k,_v]=__DICTS__,K=_k.split('§'),V=Object.fromEntries(Object.entries(_v).map(([l,s])=>[l,s.split('§')])),P=__PAT__,L=['en','de','fr','ja','es','it','pt','nl','pl','ko','zh','hi'],D={};for(const l in V)D[l]=Object.fromEntries(K.map((k,i)=>[k,V[l][i]])); /* batch10 joined dict */
const NAMES={en:'🌐 EN',de:'🌐 DE',fr:'🌐 FR',ja:'🌐 日本語',es:'🌐 ES',it:'🌐 IT',pt:'🌐 PT',nl:'🌐 NL',pl:'🌐 PL',ko:'🌐 한국어',zh:'🌐 中文',hi:'🌐 हिन्दी'};
let lang='en';try{lang=localStorage.getItem('catLang')||''}catch(e){}
if(!L.includes(lang)){lang='en';for(const n of (navigator.languages||[navigator.language||'en'])){const p=String(n).toLowerCase().split('-')[0];if(L.includes(p)){lang=p;break}}}
const sel=document.createElement('select');sel.id='langSel';sel.className='control';sel.setAttribute('aria-label','Language');
for(const c of L){const o=document.createElement('option');o.value=c;o.textContent=NAMES[c];sel.append(o)}
sel.value=lang;
const host=document.querySelector('.controls')||document.querySelector('header')||document.body;host.append(sel);
const src=new WeakMap(),last=new WeakMap(),asrc=new WeakMap(),alast=new WeakMap();
function tr(s){if(lang==='en'||!s)return s;const d=D[lang];let out=s;
 for(const [en,tpl] of (P[lang]||[])){
  const toks=[...en.matchAll(/\{(n|name)\}/g)].map(m=>m[1]);
  const parts=en.split(/\\{(?:n|name)\\}/);
  let body='';parts.forEach((part,i)=>{body+=part.replace(/([.*+?^${}()|[\]])/g,'\\\\$1');
    if(i<toks.length)body+=toks[i]==='n'?'(\\\\d+)':'(.+?)'});
  const fill=m=>{let r=tpl;toks.forEach((t,i)=>{let v=m[i+1];
    if(t==='name')v=d[v]||v; if(t==='n')v=(v.match(/\d+/)||[v])[0];
    r=r.split('{'+t+'}').join(v)});return r};
  let m=out.trim().match(new RegExp('^'+body+'$'));
  if(m)return fill(m);
  m=out.trim().match(new RegExp('^'+body+'(?=\\\\s|$)'));
  if(m)return fill(m)+out.trim().slice(m[0].length)}
 const t=out.trim();if(d[t])return out.replace(t,d[t]);
 for(const k of Object.keys(d).sort((a,b)=>b.length-a.length))if(out.includes(k))out=out.split(k).join(d[k]);
 return out}
function node(n){if(n.nodeType===3){const cur=n.nodeValue;
   if(!src.has(n)||cur!==last.get(n))src.set(n,cur);
   const v=tr(src.get(n));last.set(n,v);if(v!==cur)n.nodeValue=v;return}
  if(n.nodeType!==1||['SCRIPT','STYLE','SELECT','OPTION','TITLE'].includes(n.tagName))return;
  for(const a of ['title','aria-label','placeholder','alt']){if(n.hasAttribute&&n.hasAttribute(a)){
   const cur=n.getAttribute(a),key=a;let m=asrc.get(n)||{},lm=alast.get(n)||{};
   if(cur!==lm[key])m[key]=cur;const v=tr(m[key]);lm[key]=v;asrc.set(n,m);alast.set(n,lm);
   if(v!==cur)n.setAttribute(a,v)}}
  for(const c of [...n.childNodes])node(c)}
let busy=false;function apply(){if(busy)return;busy=true;obs.disconnect();
 try{document.documentElement.lang=lang;if(document.head)node(document.head);node(document.body)}catch(e){}
 obs.observe(document.body,{childList:true,subtree:true,characterData:true});busy=false;try{dispatchEvent(new CustomEvent('cat-lang',{detail:lang}))}catch(e){}}
const obs=new MutationObserver(()=>apply());
sel.addEventListener('change',()=>{lang=sel.value;try{localStorage.setItem('catLang',lang)}catch(e){}apply()});
window.__catTr=tr;apply();})();
</script>
"""
for name in ["tower-defense-game.html","index.html"]:
    p = SITE/name; h = p.read_text()
    h=re.sub(r"\n?<script type=\"module\">\n/\* i18n:.*?</script>\n", "\n", h, flags=re.S)
    # Batch 7: landing ships only keys its own markup/scripts use (the full
    # game dictionary duplicated in index.html bloated payload + deploy arg).
    use_dicts = dicts
    if name == "index.html":
        keep = {row[0] for row in R if row[0] in h}
        keep |= {"Anonymous stats","no cookies, known bots filtered",
                 "cat visits today","pageviews today","total"}
        use_dicts = {lang: {k: v for k, v in d.items() if k in keep}
                     for lang, d in dicts.items()}
        print("index i18n keys kept", len(keep), "of", len(R))
    _keys = [row[0] for row in R if row[0] in next(iter(use_dicts.values()))]
    _compact = ["§".join(_keys), {lang: "§".join(d[k] for k in _keys) for lang, d in use_dicts.items()}]
    js = JS.replace("__DICTS__", json.dumps(_compact, ensure_ascii=False, separators=(",", ":"))).replace("__PAT__", json.dumps({} if name == "index.html" else PAT, ensure_ascii=False, separators=(",", ":")))  # batch10: landing needs no patterns
    h = h.replace("</body>", js+"</body>") if "</body>" in h else h+js
    p.write_text(h); print(name, len(h))
print("keys", len(R), "langs", len(LANGS)+1)
