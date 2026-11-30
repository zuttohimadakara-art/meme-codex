/* ============================================================
   Moba Meta — internationalisation
   ------------------------------------------------------------
   The STATISTICS and the ANALYSIS stay in English — they are
   numbers and original editorial work, and a bad translation of
   a number is worse than an English one.

   The CHROME is translated: navigation, filters, labels, the
   questions people actually read to navigate.

   Resolution:  ?lang=  >  localStorage  >  navigator.languages  >  en
   Markup:      data-i18n="key"        text content
                data-i18n-html="key"    inner HTML (for strings with markup)
                data-i18n-ph="key"      placeholder
                data-i18n-aria="key"    aria-label
   ============================================================ */

(function () {
  'use strict';

  var LANGS = ['en', 'it', 'es', 'fr', 'de', 'pt', 'ru', 'tr', 'ja', 'ko', 'zh', 'ar'];
  var LANG_NAMES = {
    en: 'English', it: 'Italiano', es: 'Español', fr: 'Français',
    de: 'Deutsch', pt: 'Português', ru: 'Русский', tr: 'Türkçe',
    ja: '日本語', ko: '한국어', zh: '中文', ar: 'العربية'
  };
  var RTL = { ar: true };

  var DICT = {
    en: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Counters', nav_about: 'About',
      search_ph: 'Search champions…', search_label: 'Search champions',
      hero_eyebrow: 'China server · updated daily',
      hero_title: 'The China-server meta, <span class="accent">decoded</span>.',
      hero_sub: 'Wild Rift win rate, pick rate and ban rate for every champion, straight from Tencent’s own China-server statistics — plus Mobile Legends: Bang Bang hero meta and the builds actually being played.',
      stat_champs: 'champions', stat_brackets: 'brackets', stat_lanes: 'lanes', stat_data: 'data',
      tierlist_title: 'Wild Rift tier list', champ_title: 'Champions', champ_sub: 'Every champion, by lane',
      filter_bracket: 'Bracket', filter_lane: 'Lane', filter_tier: 'Tier', filter_all: 'All',
      empty_title: 'Nothing matches those filters.',
      empty_sub: 'Try a different combination, or clear the filters.',
      faq_title: 'Frequently asked questions',
      faq1_q: 'Where does the Wild Rift data come from?',
      faq1_a: 'Straight from Tencent’s own China-server ranked statistics, published on lolm.qq.com and served by the 掌上英雄联盟 API. The four brackets are Diamond+, Master+, King and Sovereign, and the numbers are recalculated every day.',
      faq2_q: 'Why the China server?',
      faq2_a: 'The China server is the most competitive region of Wild Rift. Its meta moves weeks ahead of the rest of the world, so what its top players are doing is the best early signal of what is coming everywhere else.',
      wr_stats_title: 'China-server statistics', wr_abilities: 'Abilities',
      fact_roles: 'Roles', fact_lanes: 'Lanes', fact_difficulty: 'Difficulty',
      fact_damage: 'Damage', fact_survivability: 'Survivability', fact_assist: 'Assist',
      crumbs_home: 'Home', skip: 'Skip to content',
      notify: 'Alerts', share: 'Share', install_app: 'Install app',
      foot_note: 'Unofficial reference. Wild Rift data comes from Tencent’s own China-server statistics; Mobile Legends data comes from the official ranked statistics. Not endorsed by Riot Games, Tencent or Moonton.',
      foot_about: 'About', foot_privacy: 'Privacy', foot_sitemap: 'Sitemap'
    },
    it: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Contromatch', nav_about: 'Info',
      search_ph: 'Cerca campioni…', search_label: 'Cerca campioni',
      hero_eyebrow: 'Server cinese · aggiornato ogni giorno',
      hero_title: 'Il meta del server cinese, <span class="accent">decodificato</span>.',
      hero_sub: 'Win rate, pick rate e ban rate di ogni campione di Wild Rift, direttamente dalle statistiche ufficiali di Tencent per il server cinese — più il meta di Mobile Legends: Bang Bang e le build realmente usate.',
      stat_champs: 'campioni', stat_brackets: 'fasce', stat_lanes: 'ruoli', stat_data: 'dati',
      tierlist_title: 'Tier list di Wild Rift', champ_title: 'Campioni', champ_sub: 'Ogni campione, per ruolo',
      filter_bracket: 'Fascia', filter_lane: 'Ruolo', filter_tier: 'Tier', filter_all: 'Tutti',
      empty_title: 'Nessun risultato per questi filtri.',
      empty_sub: 'Prova un’altra combinazione o azzera i filtri.',
      faq_title: 'Domande frequenti',
      faq1_q: 'Da dove arrivano i dati di Wild Rift?',
      faq1_a: 'Dalle statistiche ufficiali di Tencent per il server cinese, pubblicate su lolm.qq.com e servite dall’API di 掌上英雄联盟. Le quattro fasce sono Diamante+, Maestro+, Re e Sovrano, e i numeri vengono ricalcolati ogni giorno.',
      faq2_q: 'Perché il server cinese?',
      faq2_a: 'È la regione più competitiva di Wild Rift. Il suo meta si muove con settimane di anticipo sul resto del mondo, quindi quello che fanno i suoi migliori giocatori è il segnale più anticipato di ciò che arriverà ovunque.',
      wr_stats_title: 'Statistiche del server cinese', wr_abilities: 'Abilità',
      fact_roles: 'Ruoli', fact_lanes: 'Ruoli', fact_difficulty: 'Difficoltà',
      fact_damage: 'Danno', fact_survivability: 'Sopravvivenza', fact_assist: 'Assist',
      crumbs_home: 'Home', skip: 'Vai al contenuto',
      notify: 'Avvisi', share: 'Condividi', install_app: 'Installa app',
      foot_note: 'Riferimento non ufficiale. I dati di Wild Rift vengono dalle statistiche di Tencent per il server cinese; quelli di Mobile Legends dalle statistiche ufficiali. Non endorsed by Riot Games, Tencent o Moonton.',
      foot_about: 'Info', foot_privacy: 'Privacy', foot_sitemap: 'Sitemap'
    },
    es: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Contrapicks', nav_about: 'Acerca de',
      search_ph: 'Buscar campeones…', search_label: 'Buscar campeones',
      hero_eyebrow: 'Servidor chino · actualizado a diario',
      hero_title: 'El meta del servidor chino, <span class="accent">descifrado</span>.',
      hero_sub: 'Win rate, pick rate y ban rate de cada campeón de Wild Rift, directo de las estadísticas oficiales de Tencent para el servidor chino — más el meta de Mobile Legends: Bang Bang y las builds que se juegan de verdad.',
      stat_champs: 'campeones', stat_brackets: 'tramos', stat_lanes: 'líneas', stat_data: 'datos',
      tierlist_title: 'Tier list de Wild Rift', champ_title: 'Campeones', champ_sub: 'Cada campeón, por línea',
      filter_bracket: 'Tramo', filter_lane: 'Línea', filter_tier: 'Tier', filter_all: 'Todos',
      empty_title: 'Nada coincide con esos filtros.',
      empty_sub: 'Prueba otra combinación o limpia los filtros.',
      faq_title: 'Preguntas frecuentes',
      faq1_q: '¿De dónde salen los datos de Wild Rift?',
      faq1_a: 'De las estadísticas oficiales de Tencent para el servidor chino, publicadas en lolm.qq.com y servidas por la API de 掌上英雄联盟. Los cuatro tramos son Diamante+, Maestro+, Rey y Soberano, y los números se recalculan a diario.',
      faq2_q: '¿Por qué el servidor chino?',
      faq2_a: 'Es la región más competitiva de Wild Rift. Su meta se mueve semanas por delante del resto del mundo, así que lo que hacen sus mejores jugadores es la señal más temprana de lo que viene en todas partes.',
      wr_stats_title: 'Estadísticas del servidor chino', wr_abilities: 'Habilidades',
      fact_roles: 'Roles', fact_lanes: 'Líneas', fact_difficulty: 'Dificultad',
      fact_damage: 'Daño', fact_survivability: 'Supervivencia', fact_assist: 'Asistencia',
      crumbs_home: 'Inicio', skip: 'Ir al contenido',
      notify: 'Avisos', share: 'Compartir', install_app: 'Instalar app',
      foot_note: 'Referencia no oficial. Los datos de Wild Rift vienen de las estadísticas de Tencent para el servidor chino; los de Mobile Legends, de las estadísticas oficiales. Sin respaldo de Riot Games, Tencent ni Moonton.',
      foot_about: 'Acerca de', foot_privacy: 'Privacidad', foot_sitemap: 'Mapa del sitio'
    },
    fr: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Contre-picks', nav_about: 'À propos',
      search_ph: 'Rechercher un champion…', search_label: 'Rechercher un champion',
      hero_eyebrow: 'Serveur chinois · mis à jour chaque jour',
      hero_title: 'Le meta du serveur chinois, <span class="accent">décodé</span>.',
      hero_sub: 'Taux de victoire, de sélection et de ban de chaque champion, directement des statistiques officielles de Tencent pour le serveur chinois — plus le meta de Mobile Legends: Bang Bang et les builds réellement joués.',
      stat_champs: 'champions', stat_brackets: 'branches', stat_lanes: 'lanes', stat_data: 'données',
      tierlist_title: 'Tier list Wild Rift', champ_title: 'Champions', champ_sub: 'Chaque champion, par lane',
      filter_bracket: 'Branche', filter_lane: 'Lane', filter_tier: 'Tier', filter_all: 'Tous',
      empty_title: 'Aucun résultat pour ces filtres.',
      empty_sub: 'Essayez une autre combinaison ou effacez les filtres.',
      faq_title: 'Questions fréquentes',
      faq1_q: 'D’où viennent les données Wild Rift ?',
      faq1_a: 'Des statistiques officielles de Tencent pour le serveur chinois, publiées sur lolm.qq.com et servies par l’API 掌上英雄联盟. Les quatre branches sont Diamant+, Maître+, Roi et Souverain, et les chiffres sont recalculés chaque jour.',
      faq2_q: 'Pourquoi le serveur chinois ?',
      faq2_a: 'C’est la région la plus compétitive de Wild Rift. Son meta bouge des semaines avant le reste du monde : ce que font ses meilleurs joueurs est donc le signal le plus précoce de ce qui arrive partout.',
      wr_stats_title: 'Statistiques du serveur chinois', wr_abilities: 'Compétences',
      fact_roles: 'Rôles', fact_lanes: 'Lanes', fact_difficulty: 'Difficulté',
      fact_damage: 'Dégâts', fact_survivability: 'Survivabilité', fact_assist: 'Assistance',
      crumbs_home: 'Accueil', skip: 'Aller au contenu',
      notify: 'Alertes', share: 'Partager', install_app: 'Installer l’app',
      foot_note: 'Référence non officielle. Les données Wild Rift viennent des statistiques de Tencent pour le serveur chinois ; celles de Mobile Legends des statistiques officielles. Sans approbation de Riot Games, Tencent ou Moonton.',
      foot_about: 'À propos', foot_privacy: 'Confidentialité', foot_sitemap: 'Plan du site'
    },
    de: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Counters', nav_about: 'Über',
      search_ph: 'Champions suchen…', search_label: 'Champions suchen',
      hero_eyebrow: 'Chinesischer Server · täglich aktualisiert',
      hero_title: 'Das Meta des chinesischen Servers, <span class="accent">entschlüsselt</span>.',
      hero_sub: 'Win-, Pick- und Ban-Rate für jeden Champion, direkt aus den offiziellen Tencent-Statistiken für den chinesischen Server — plus das Meta von Mobile Legends: Bang Bang und die tatsächlich gespielten Builds.',
      stat_champs: 'Champions', stat_brackets: 'Rangstufen', stat_lanes: 'Lanes', stat_data: 'Daten',
      tierlist_title: 'Wild-Rift-Tierlist', champ_title: 'Champions', champ_sub: 'Jeder Champion, nach Lane',
      filter_bracket: 'Rangstufe', filter_lane: 'Lane', filter_tier: 'Tier', filter_all: 'Alle',
      empty_title: 'Nichts passt zu diesen Filtern.',
      empty_sub: 'Andere Kombination versuchen oder Filter zurücksetzen.',
      faq_title: 'Häufige Fragen',
      faq1_q: 'Woher kommen die Wild-Rift-Daten?',
      faq1_a: 'Aus den offiziellen Tencent-Statistiken für den chinesischen Server, veröffentlicht auf lolm.qq.com und ausgeliefert von der 掌上英雄联盟-API. Die vier Rangstufen sind Diamant+, Meister+, König und Sovereign; die Zahlen werden täglich neu berechnet.',
      faq2_q: 'Warum der chinesische Server?',
      faq2_a: 'Er ist die kompetitivste Region von Wild Rift. Das Meta bewegt sich Wochen vor dem Rest der Welt voraus — was seine besten Spieler tun, ist damit das früheste Signal für alles, was überall sonst kommt.',
      wr_stats_title: 'Statistiken des chinesischen Servers', wr_abilities: 'Fähigkeiten',
      fact_roles: 'Rollen', fact_lanes: 'Lanes', fact_difficulty: 'Schwierigkeit',
      fact_damage: 'Schaden', fact_survivability: 'Überlebensfähigkeit', fact_assist: 'Assist',
      crumbs_home: 'Start', skip: 'Zum Inhalt',
      notify: 'Alerts', share: 'Teilen', install_app: 'App installieren',
      foot_note: 'Inoffizielle Referenz. Die Wild-Rift-Daten stammen aus Tencents Statistiken für den chinesischen Server, die Mobile-Legends-Daten aus den offiziellen Ranglistenstatistiken. Nicht unterstützt von Riot Games, Tencent oder Moonton.',
      foot_about: 'Über', foot_privacy: 'Datenschutz', foot_sitemap: 'Sitemap'
    },
    pt: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Counters', nav_about: 'Sobre',
      search_ph: 'Procurar campeões…', search_label: 'Procurar campeões',
      hero_eyebrow: 'Servidor chinês · atualizado todos os dias',
      hero_title: 'O meta do servidor chinês, <span class="accent">decifrado</span>.',
      hero_sub: 'Taxa de vitória, escolha e banimento de cada campeão, direto das estatísticas oficiais da Tencent para o servidor chinês — mais o meta de Mobile Legends: Bang Bang e os builds realmente jogados.',
      stat_champs: 'campeões', stat_brackets: 'faixas', stat_lanes: 'rotas', stat_data: 'dados',
      tierlist_title: 'Tier list de Wild Rift', champ_title: 'Campeões', champ_sub: 'Cada campeão, por rota',
      filter_bracket: 'Faixa', filter_lane: 'Rota', filter_tier: 'Tier', filter_all: 'Todos',
      empty_title: 'Nada corresponde a esses filtros.',
      empty_sub: 'Experimente outra combinação ou limpe os filtros.',
      faq_title: 'Perguntas frequentes',
      faq1_q: 'De onde vêm os dados de Wild Rift?',
      faq1_a: 'Das estatísticas oficiais da Tencent para o servidor chinês, publicadas em lolm.qq.com e servidas pela API 掌上英雄联盟. As quatro faixas são Diamante+, Mestre+, Rei e Soberano, e os números são recalculados todos os dias.',
      faq2_q: 'Por que o servidor chinês?',
      faq2_a: 'É a região mais competitiva de Wild Rift. O meta dele se move semanas à frente do resto do mundo, então o que os melhores jogadores fazem é o sinal mais precoce do que vem em todo lugar.',
      wr_stats_title: 'Estatísticas do servidor chinês', wr_abilities: 'Habilidades',
      fact_roles: 'Papéis', fact_lanes: 'Rotas', fact_difficulty: 'Dificuldade',
      fact_damage: 'Dano', fact_survivability: 'Sobrevivência', fact_assist: 'Assist',
      crumbs_home: 'Início', skip: 'Ir para o conteúdo',
      notify: 'Alertas', share: 'Compartilhar', install_app: 'Instalar app',
      foot_note: 'Referência não oficial. Os dados de Wild Rift vêm das estatísticas da Tencent para o servidor chinês; os de Mobile Legends, das estatísticas oficiais. Sem endosso de Riot Games, Tencent ou Moonton.',
      foot_about: 'Sobre', foot_privacy: 'Privacidade', foot_sitemap: 'Mapa do site'
    },
    ru: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Контрпики', nav_about: 'О сайте',
      search_ph: 'Поиск чемпионов…', search_label: 'Поиск чемпионов',
      hero_eyebrow: 'Китайский сервер · обновляется ежедневно',
      hero_title: 'Мета китайского сервера, <span class="accent">расшифрована</span>.',
      hero_sub: 'Винрейт, пик и бан для каждого чемпиона — прямо из официальной статистики Tencent по китайскому серверу. Плюс мета Mobile Legends: Bang Bang и реальные билды.',
      stat_champs: 'чемпионов', stat_brackets: 'рангов', stat_lanes: 'линий', stat_data: 'данные',
      tierlist_title: 'Тир-лист Wild Rift', champ_title: 'Чемпионы', champ_sub: 'Все чемпионы по линиям',
      filter_bracket: 'Ранг', filter_lane: 'Линия', filter_tier: 'Тир', filter_all: 'Все',
      empty_title: 'По этим фильтрам ничего нет.',
      empty_sub: 'Попробуйте другое сочетание или сбросьте фильтры.',
      faq_title: 'Частые вопросы',
      faq1_q: 'Откуда данные по Wild Rift?',
      faq1_a: 'Из официальной статистики Tencent по китайскому серверу, опубликованной на lolm.qq.com и отдаваемой API 掌上英雄联盟. Четыре ранга — Алмаз+, Мастер+, Король и Суверен, числа пересчитываются каждый день.',
      faq2_q: 'Почему китайский сервер?',
      faq2_a: 'Это самый конкурентный регион Wild Rift. Его мета двигается на недели раньше остального мира, поэтому то, что делают лучшие игроки там — самый ранний сигнал о том, что придёт везде.',
      wr_stats_title: 'Статистика китайского сервера', wr_abilities: 'Способности',
      fact_roles: 'Роли', fact_lanes: 'Линии', fact_difficulty: 'Сложность',
      fact_damage: 'Урон', fact_survivability: 'Живучесть', fact_assist: 'Ассист',
      crumbs_home: 'Главная', skip: 'Перейти к содержимому',
      notify: 'Уведомления', share: 'Поделиться', install_app: 'Установить',
      foot_note: 'Неофициальный справочник. Данные Wild Rift — из статистики Tencent по китайскому серверу, Mobile Legends — из официальной статистики ранга. Не одобрено Riot Games, Tencent или Moonton.',
      foot_about: 'О сайте', foot_privacy: 'Конфиденциальность', foot_sitemap: 'Карта сайта'
    },
    tr: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'Counterlar', nav_about: 'Hakkında',
      search_ph: 'Şampiyon ara…', search_label: 'Şampiyon ara',
      hero_eyebrow: 'Çin sunucusu · her gün güncellenir',
      hero_title: 'Çin sunucusunun metası, <span class="accent">çözüldü</span>.',
      hero_sub: 'Her şampiyon için kazanma, seçilme ve yasaklanma oranı, doğrudan Tencent’in Çin sunucusu istatistiklerinden — artı Mobile Legends: Bang Bang metası ve gerçekten oynanan build’ler.',
      stat_champs: 'şampiyon', stat_brackets: 'brackets', stat_lanes: 'koridorlar', stat_data: 'veri',
      tierlist_title: 'Wild Rift tier list', champ_title: 'Şampiyonlar', champ_sub: 'Her şampiyon, koridora göre',
      filter_bracket: 'Bracket', filter_lane: 'Koridor', filter_tier: 'Tier', filter_all: 'Tümü',
      empty_title: 'Bu filtrelere uyan bir şey yok.',
      empty_sub: 'Başka bir kombinasyon dene ya da filtreleri temizle.',
      faq_title: 'Sık sorulan sorular',
      faq1_q: 'Wild Rift verileri nereden geliyor?',
      faq1_a: 'Tencent’in Çin sunucusu için yayımladığı resmi istatistiklerden; lolm.qq.com üzerinde ve 掌上英雄联盟 API’si ile sunuluyor. Dört bracket: Elmas+, Usta+, Kral ve Egemen. Sayılar her gün yeniden hesaplanır.',
      faq2_q: 'Neden Çin sunucusu?',
      faq2_a: 'Wild Rift’ın en rekabetçi bölgesi. Metası dünyanın geri kalanından haftalar önce değişiyor; dolayısıyla en iyi oyuncularının yaptıkları her yerde ne olacağının en erken sinyalidir.',
      wr_stats_title: 'Çin sunucusu istatistikleri', wr_abilities: 'Yetenekler',
      fact_roles: 'Roller', fact_lanes: 'Koridorlar', fact_difficulty: 'Zorluk',
      fact_damage: 'Hasar', fact_survivability: 'Dayanıklılık', fact_assist: 'Asist',
      crumbs_home: 'Ana sayfa', skip: 'İçeriğe geç',
      notify: 'Bildirimler', share: 'Paylaş', install_app: 'Uygulamayı kur',
      foot_note: 'Gayriresmî referans. Wild Rift verileri Tencent’in Çin sunucusu istatistiklerinden, Mobile Legends verileri resmî sıralama istatistiklerinden gelir. Riot Games, Tencent veya Moonton tarafından desteklenmemektedir.',
      foot_about: 'Hakkında', foot_privacy: 'Gizlilik', foot_sitemap: 'Site haritası'
    },
    ja: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'カウンター', nav_about: '概要',
      search_ph: 'チャンピオンを検索…', search_label: 'チャンピオンを検索',
      hero_eyebrow: '中国サーバー · 毎日更新',
      hero_title: '中国サーバーのメタを、<span class="accent">解き明かす</span>。',
      hero_sub: '全チャンピオンの勝利率・選択率・BAN率は、Tencent 公式の中国サーバー統計から直接取得。さらに Mobile Legends: Bang Bang のメタと実際に使われているビルド。',
      stat_champs: 'チャンピオン', stat_brackets: 'ランク帯', stat_lanes: 'レーン', stat_data: 'データ',
      tierlist_title: 'Wild Rift ティ-arch', champ_title: 'チャンピオン', champ_sub: 'レーン別・全チャンピオン',
      filter_bracket: 'ランク帯', filter_lane: 'レーン', filter_tier: 'ティ-arch', filter_all: 'すべて',
      empty_title: '条件に一致するものがありません。',
      empty_sub: '別の組み合わせを試すか、フィルターを解除してください。',
      faq_title: 'よくある質問',
      faq1_q: 'Wild Rift のデータはどこから来ますか？',
      faq1_a: 'Tencent が公開している中国サーバーの公式順位統計から取得しています（lolm.qq.com / 掌上英雄联盟 API）。4 つのランク帯はダイアモンド+、マスター+、キング、ソヴレインで、数値は毎日再計算されます。',
      faq2_q: 'なぜ中国サーバーですか？',
      faq2_a: 'Wild Rift で最も競争が激しい地域だからです。メタは他地域より数週間先行して動くため、上位プレイヤーの_usage が世界中で何が変わるか最も早い兆候になります。',
      wr_stats_title: '中国サーバー統計', wr_abilities: 'スキル',
      fact_roles: 'ロール', fact_lanes: 'レーン', fact_difficulty: '難易度',
      fact_damage: 'ダメージ', fact_survivability: '生存力', fact_assist: 'アシスト',
      crumbs_home: 'ホーム', skip: '本文へスキップ',
      notify: '通知', share: '共有', install_app: 'アプリをインストール',
      foot_note: '非公式の参考資料です。Wild Rift のデータは Tencent の中国サーバー統計、Mobile Legends のデータは公式のランク統計から取得しています。Riot Games、Tencent、Moonton の承認は受けていません。',
      foot_about: '概要', foot_privacy: 'プライバシー', foot_sitemap: 'サイトマップ'
    },
    ko: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: '카운터', nav_about: '소개',
      search_ph: '챔피언 검색…', search_label: '챔피언 검색',
      hero_eyebrow: '중국 서버 · 매일 업데이트',
      hero_title: '중국 서버의 메타를 <span class="accent">해독하다</span>.',
      hero_sub: '모든 챔피언의 승률·선택률·밴률을 Tencent 공식 중국 서버 통계에서 직접 가져옵니다. 여기에 Mobile Legends: Bang Bang 메타와 실제로 쓰이는 빌드를 더했습니다.',
      stat_champs: '챔피언', stat_brackets: '브래킷', stat_lanes: '레인', stat_data: '데이터',
      tierlist_title: 'Wild Rift 티어 리스트', champ_title: '챔피언', champ_sub: '레인별 전체 챔피언',
      filter_bracket: '브래킷', filter_lane: '레인', filter_tier: '티어', filter_all: '전체',
      empty_title: '조건에 맞는 항목이 없습니다.',
      empty_sub: '다른 조합을 시도하거나 필터를 지워 보세요.',
      faq_title: '자주 묻는 질문',
      faq1_q: 'Wild Rift 데이터는 어디서 오나요?',
      faq1_a: 'Tencent가 공개하는 중국 서버 공식 순위 통계에서 가져옵니다(lolm.qq.com / 掌上英雄联盟 API). 네 브래킷은 다이아몬드+, 마스터+, 킹, 소브레인이며 숫자는 매일 다시 계산됩니다.',
      faq2_q: '왜 중국 서버인가요?',
      faq2_a: 'Wild Rift에서 가장 경쟁적인 지역입니다. 메타가 나머지 세계보다 몇 주 먼저 움직이므로, 상위 플레이어의 선택이 세계적으로 무엇이 될지 가장 빠른 신호입니다.',
      wr_stats_title: '중국 서버 통계', wr_abilities: '스킬',
      fact_roles: '역할', fact_lanes: '레인', fact_difficulty: '난이도',
      fact_damage: '피해량', fact_survivability: '생존력', fact_assist: '어시스트',
      crumbs_home: '홈', skip: '본문으로 건너뛰기',
      notify: '알림', share: '공유', install_app: '앱 설치',
      foot_note: '비공식 참고 자료입니다. Wild Rift 데이터는 Tencent의 중국 서버 통계에서, Mobile Legends 데이터는 공식 랭킹 통계에서 가져옵니다. Riot Games, Tencent, Moonton의 승인을 받지 않았습니다.',
      foot_about: '소개', foot_privacy: '개인정보', foot_sitemap: '사이트맵'
    },
    zh: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: '克制关系', nav_about: '关于',
      search_ph: '搜索英雄…', search_label: '搜索英雄',
      hero_eyebrow: '国服 · 每日更新',
      hero_title: '国服的版本答案，<span class="accent">逐一解读</span>。',
      hero_sub: '每位英雄的胜率、登场率和 BAN 率，直接来自腾讯官方的国服统计——外加 Mobile Legends: Bang Bang 的版本meta与真实出装。',
      stat_champs: '英雄', stat_brackets: '段位', stat_lanes: '分路', stat_data: '数据',
      tierlist_title: 'Wild Rift 排行榜', champ_title: '英雄', champ_sub: '按分路查看全部英雄',
      filter_bracket: '段位', filter_lane: '分路', filter_tier: '档位', filter_all: '全部',
      empty_title: '没有符合这些条件的结果。',
      empty_sub: '换个组合试试，或清除筛选条件。',
      faq_title: '常见问题',
      faq1_q: 'Wild Rift 的数据来自哪里？',
      faq1_a: '来自腾讯官方发布的国服排位统计（lolm.qq.com / 掌上英雄联盟 API）。四个段位为钻石+、大师+、王者和峡谷之巅超越者，数据每天重新计算。',
      faq2_q: '为什么选国服？',
      faq2_a: '国服是 Wild Rift 竞争最激烈的赛区，版本变化比其它地区早几周。顶级玩家的选择，是全球走向最早的信号。',
      wr_stats_title: '国服统计', wr_abilities: '技能',
      fact_roles: '定位', fact_lanes: '分路', fact_difficulty: '难度',
      fact_damage: '伤害', fact_survivability: '生存', fact_assist: '助攻',
      crumbs_home: '首页', skip: '跳到正文',
      notify: '提醒', share: '分享', install_app: '安装应用',
      foot_note: '非官方参考。Wild Rift 数据来自腾讯国服统计，Mobile Legends 数据来自官方排位统计。未经 Riot Games、腾讯或 Moonton 认可。',
      foot_about: '关于', foot_privacy: '隐私', foot_sitemap: '站点地图'
    },
    ar: {
      nav_wildrift: 'Wild Rift', nav_mlbb: 'Mobile Legends', nav_counters: 'العدّادات', nav_about: 'حول',
      search_ph: 'ابحث عن بطل…', search_label: 'ابحث عن بطل',
      hero_eyebrow: 'الخادم الصيني · يُحدَّث يوميًا',
      hero_title: 'ميتا الخادم الصيني، <span class="accent">مشفَّرة</span>.',
      hero_sub: 'نسبة الفوز والاختيار والمنع لكل بطل، مباشرة من إحصاءات تينسنت الرسمية للخادم الصيني — إضافةً إلى ميتا موبايل Legends: بانغ بانغ والبناءات التي تُلعب فعليًا.',
      stat_champs: 'بطل', stat_brackets: 'شرائح', stat_lanes: 'مسارات', stat_data: 'بيانات',
      tierlist_title: 'قائمة Wild Rift', champ_title: 'الأبطال', champ_sub: 'كل بطل، حسب المسار',
      filter_bracket: 'الشريحة', filter_lane: 'المسار', filter_tier: 'الدرجة', filter_all: 'الكل',
      empty_title: 'لا توجد نتائج تطابق هذه المرشّحات.',
      empty_sub: 'جرّب تركيبة أخرى أو امسح كل المرشّحات.',
      faq_title: 'أسئلة شائعة',
      faq1_q: 'من أين تأتي بيانات Wild Rift؟',
      faq1_a: 'من إحصاءات تينسنت الرسمية للخادم الصيني، المنشورة على lolm.qq.com والمقدَّمة عبر واجهة 掌上英雄联盟. الشرائح الأربع: الماس+، الماستر+، الملك، والسوفرين، وتُعاد حسابات الأرقام يوميًا.',
      faq2_q: 'لماذا الخادم الصيني؟',
      faq2_a: 'لأنه أكثر المناطق تنافسية في Wild Rift. ميتا تتقدّم بأسابيع على بقية العالم، فما يلعبه أفضل لاعبيه هو أسرع إشارة لما سيأتي في كل مكان.',
      wr_stats_title: 'إحصاءات الخادم الصيني', wr_abilities: 'المهارات',
      fact_roles: 'الأدوار', fact_lanes: 'المسارات', fact_difficulty: 'الصعوبة',
      fact_damage: 'الضرر', fact_survivability: 'القدرة على البقاء', fact_assist: 'المساعدة',
      crumbs_home: 'الرئيسية', skip: 'تخطَّ إلى المحتوى',
      notify: 'التنبيهات', share: 'مشاركة', install_app: 'تثبيت التطبيق',
      foot_note: 'مرجع غير رسمي. بيانات Wild Rift من إحصاءات تينسنت للخادم الصيني، وبيانات موبايل Legends من إحصاءات الترتيب الرسمية. غير معتمد من Riot Games أو Tencent أو Moonton.',
      foot_about: 'حول', foot_privacy: 'الخصوصية', foot_sitemap: 'خريطة الموقع'
    }
  };

  /* ---------------------------------------------------------
     Resolution + apply
     --------------------------------------------------------- */

  function pickLanguage() {
    var q = new URLSearchParams(location.search).get('lang');
    if (q && LANGS.indexOf(q) >= 0) return q;
    try {
      var saved = localStorage.getItem('wrlang');
      if (saved && LANGS.indexOf(saved) >= 0) return saved;
    } catch (e) {}
    var nav = navigator.languages || [navigator.language || 'en'];
    for (var i = 0; i < nav.length; i++) {
      var base = String(nav[i]).slice(0, 2).toLowerCase();
      if (LANGS.indexOf(base) >= 0) return base;
    }
    return 'en';
  }

  var LANG = pickLanguage();

  function t(key) {
    var pack = DICT[LANG] || DICT.en;
    return pack[key] || DICT.en[key] || key;
  }

  function apply() {
    if (LANG === 'en') return;
    var root = document.documentElement;
    root.setAttribute('lang', LANG);
    if (RTL[LANG]) root.setAttribute('dir', 'rtl');
    else root.removeAttribute('dir');

    Array.prototype.forEach.call(document.querySelectorAll('[data-i18n]'), function (el) {
      var key = el.getAttribute('data-i18n');
      var val = t(key);
      if (val && val !== key) el.textContent = val;
    });
    Array.prototype.forEach.call(document.querySelectorAll('[data-i18n-html]'), function (el) {
      var key = el.getAttribute('data-i18n-html');
      var val = t(key);
      if (val && val !== key) el.innerHTML = val;
    });
    Array.prototype.forEach.call(document.querySelectorAll('[data-i18n-ph]'), function (el) {
      var key = el.getAttribute('data-i18n-ph');
      var val = t(key);
      if (val && val !== key) el.setAttribute('placeholder', val);
    });
    Array.prototype.forEach.call(document.querySelectorAll('[data-i18n-aria]'), function (el) {
      var key = el.getAttribute('data-i18n-aria');
      var val = t(key);
      if (val && val !== key) el.setAttribute('aria-label', val);
    });
  }

  function buildLangSwitch() {
    var sel = document.getElementById('langSel');
    if (!sel) return;
    sel.innerHTML = LANGS.map(function (l) {
      return '<option value="' + l + '"' + (l === LANG ? ' selected' : '') + '>' + LANG_NAMES[l] + '</option>';
    }).join('');
    sel.addEventListener('change', function () {
      var v = sel.value;
      try { localStorage.setItem('wrlang', v); } catch (e) {}
      var q = new URLSearchParams(location.search);
      if (v === 'en') q.delete('lang'); else q.set('lang', v);
      var s = q.toString();
      location.href = s ? '/?' + s : '/';
    });
  }

  window.i18n = { LANG: LANG, t: t, apply: apply, LANGS: LANGS };
  window.applyStaticI18n = apply;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () { apply(); buildLangSwitch(); });
  } else {
    apply();
    buildLangSwitch();
  }
})();
