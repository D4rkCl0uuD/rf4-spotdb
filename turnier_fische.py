"""Welche Fische es an welchem Gewässer gibt – für die Turnier-Tabelle.

Abgeschrieben aus den Fischlisten im Spiel (Stand: 09.12.2026).
Die Fischnamen müssen genau so geschrieben sein wie in fischarten.py.
Kommen Fische dazu, hier einfach ergänzen. Fische, die hier fehlen, kann man
in der App trotzdem über „Zielfisch hinzufügen“ aus der kompletten Liste wählen.
"""

GEWAESSER_FISCHE = {
    # Mosquito Lake (20 Fische)
    "Mosquito Lake": [
        "Aland", "Brachse", "Döbel", "Flussbarsch", "Giebel", "Goldschleie", "Grasfrosch", "Güster",
        "Hecht", "Karausche", "Kaulbarsch", "Laube", "Midori goi", "Rotauge", "Schläfergrundel",
        "Schlammpeitzger", "Schleie", "Schuppenkarpfen", "Spiegelkarpfen", "Wels",
    ],
    # Winding Rivulet (29 Fische)
    "Winding Rivulet": [
        "Aland", "Brachse", "Döbel", "Don-Kaulbarsch", "Fluss - Wandermuschel", "Flussbarsch",
        "Flusskrebs", "Flussmuschel", "Giebel", "Grasfrosch", "Gründling", "Güster", "Hasel",
        "Hecht", "Karausche", "Kaulbarsch", "Laube", "Nase", "Quappe", "Rapfen", "Rotauge",
        "Schläfergrundel", "Schleie", "Schuppenkarpfen", "Steinschill", "Wels", "Zander", "Zobel",
        "Zope",
    ],
    # Old Burg Lake (21 Fische)
    "Old Burg Lake": [
        "Aal", "Aland", "Brachse", "Döbel", "Flussbarsch", "Giebel", "Grasfrosch", "Güster",
        "Hecht", "Karausche", "Kaulbarsch", "Laube", "Ostrog Felchen", "Quappe", "Rotauge",
        "Schläfergrundel", "Schleie", "Schuppenkarpfen", "Schwarzer Amur", "Weißer Amur", "Wels",
    ],
    # Belaya River (29 Fische)
    "Belaya River": [
        "Aland", "Arktische Äsche", "Bachforelle", "Brachse", "Döbel", "Europäische Äsche",
        "Flussbarsch", "Flusskrebs", "Flussmuschel", "Giebel", "Grasfrosch", "Gründling", "Güster",
        "Hasel", "Hecht", "Karausche", "Kaulbarsch", "Kleine Bodenrenke", "Laube", "Nase", "Quappe",
        "Rapfen", "Rotauge", "Schuppenkarpfen", "Sterlet", "Taimen", "Wels", "Zander", "Zobel",
    ],
    # Kuori Lake (24 Fische)
    "Kuori Lake": [
        "Aland", "Bachforelle", "Bachsaibling", "Brachse", "Europäische Äsche", "Flussbarsch",
        "Giebel", "Grasfrosch", "Güster", "Hecht", "Karausche", "Kaulbarsch", "Kuori Felchen",
        "Peledmaräne", "Quappe", "Regenbogenforelle", "Rotauge", "Schuppenkarpfen", "Seeforelle",
        "Seesaibling", "Seesaibling Kuorsky", "Sewan-Forelle", "Sumpfelritze", "Zwergmaräne",
    ],
    # Bear Lake (25 Fische)
    "Bear Lake": [
        "Aland", "Albino-Barbe", "Albino-Graskarpfen", "Barbe", "Brachse", "Döbel", "Flussbarsch",
        "Flussmuschel", "Giebel", "Goldschleie", "Grasfrosch", "Güster", "Hecht", "Karausche",
        "Kaulbarsch", "Laube", "Lederkarpfen", "Quappe", "Rotauge", "Schläfergrundel", "Schleie",
        "Schuppenkarpfen", "Schwarzer Amur", "Spiegelkarpfen", "Weißer Amur",
    ],
    # Volkhov River (32 Fische)
    "Volkhov River": [
        "Aal", "Aland", "Atlantischer Lachs", "Brachse", "Döbel", "Fluss - Wandermuschel",
        "Flussbarsch", "Flusskrebs", "Flussmuschel", "Giebel", "Grasfrosch", "Gründling", "Güster",
        "Hasel", "Hecht", "Karausche", "Kaulbarsch", "Ladoga Lachs", "Laube", "Nase", "Quappe",
        "Rapfen", "Rotauge", "Schläfergrundel", "Schleie", "Schuppenkarpfen", "Wels", "Zährte",
        "Zander", "Zobel", "Zope", "Zwergmaräne",
    ],
    # Northern Donets River (41 Fische)
    "Northern Donets River": [
        "Aland", "Brachse", "Döbel", "Don-Kaulbarsch", "Donauhering", "Fluss - Wandermuschel",
        "Flussbarsch", "Flusskrebs", "Flussmuschel", "Giebel", "Grasfrosch", "Gründling", "Güster",
        "Hasel", "Hecht", "Karausche", "Kaulbarsch", "Kürbiskernbarsch", "Laube", "Nase", "Quappe",
        "Rapfen", "Rotauge", "Rotfeder", "Russischer Stör", "Schleie", "Schuppenkarpfen",
        "Schwarzmeer-Beluga", "Schwarzmeer-Kutum", "Schwarzmeer-Seelaube", "Schwarzmeerforelle",
        "Sibirische Plötze", "Sichling", "Steinschill", "Tyulka-Sardine",
        "Ukrainisches Bachneunauge", "Weißer Amur", "Wels", "Wildkarpfen", "Zander", "Zobel",
    ],
    # Sura River (37 Fische)
    "Sura River": [
        "Aal", "Aland", "Brachse", "Döbel", "Fluss - Wandermuschel", "Flussbarsch", "Flusskrebs",
        "Flussmuschel", "Giebel", "Grasfrosch", "Gründling", "Güster", "Hasel", "Hecht",
        "Karausche", "Kaulbarsch", "Laube", "Marmorkarpfen", "Nase", "Quappe", "Rapfen", "Rotauge",
        "Rotfeder", "Russischer Stör", "Schläfergrundel", "Schleie", "Schuppenkarpfen", "Sichling",
        "Silberkarpfen", "Steinschill", "Sterlet", "Wels", "Wildkarpfen", "Zährte", "Zander",
        "Zobel", "Zope",
    ],
    # Ladoga Lake (38 Fische)
    "Ladoga Lake": [
        "Aal", "Aland", "Atlantischer Lachs", "Bachsaibling", "Baltischer Stör", "Brachse", "Döbel",
        "Dreistachliger Stichling", "Europäische Äsche", "Flussbarsch", "Giebel", "Grasfrosch",
        "Güster", "Hasel", "Hecht", "Karausche", "Kaulbarsch", "Klotzsaibling", "Ladoga Lachs",
        "Laube", "Ludoga-Renke", "Ludoga-Saibling", "Quappe", "Ripus-Maräne", "Rotauge",
        "Schuppenkarpfen", "Seeforelle", "Stint", "Sumpfelritze", "Valaam-Buckelmaräne",
        "Vuoksi-Renke", "Wels", "Wolchow-Renke", "Zährte", "Zander", "Zobel", "Zope", "Zwergmaräne",
    ],
    # Amber Lake (36 Fische)
    "Amber Lake": [
        "Aal", "Aland", "Albino Gerahmter Spiegelkarpfen", "Albino-Lederkarpfen",
        "Albino-Schuppenkarpfen", "Albino-Spiegelkarpfen", "Albino-Zeilkarpfen", "Barbe", "Brachse",
        "Döbel", "Flussbarsch", "Geister Zeilkarpfen", "Geister-Gerahmter Spiegelkarpfen",
        "Geister-Lederkarpfen", "Geister-Schuppenkarpfen", "Geister-Spiegelkarpfen",
        "Gerahmter Spiegelkarpfen", "Giebel", "Goldener Spiegelkarpfen", "Goldkarpfen",
        "Grasfrosch", "Güster", "Hecht", "Karausche", "Kaulbarsch", "Laube", "Lederkarpfen",
        "Quappe", "Rotauge", "Schläfergrundel", "Schleie", "Schuppenkarpfen", "Spiegelkarpfen",
        "Weißer Amur", "Wels", "Zeilkarpfen",
    ],
    # Ladoga Archipelago (42 Fische)
    "Ladoga Archipelago": [
        "Aal", "Aland", "Atlantischer Lachs", "Bachsaibling", "Baikal-Maräne", "Baltischer Stör",
        "Brachse", "Döbel", "Dreistachliger Stichling", "Europäische Äsche", "Flussbarsch",
        "Giebel", "Güster", "Hasel", "Hecht", "Karausche", "Kaulbarsch", "Klotzsaibling",
        "Ladoga Lachs", "Ladoga-Stör", "Ladogasee Felchen", "Laube", "Ludoga-Renke",
        "Ludoga-Saibling", "Quappe", "Ripus-Maräne", "Rotauge", "Schuppenkarpfen",
        "Schwarzes Felchen", "Seeforelle", "Stint", "Sumpfelritze", "Svir Felchen",
        "Valaam-Buckelmaräne", "Vuoksi-Renke", "Wels", "Wolchow-Renke", "Zährte", "Zander", "Zobel",
        "Zope", "Zwergmaräne",
    ],
    # Akhtuba River (53 Fische)
    "Akhtuba River": [
        "Aland", "Albino-Wels", "Aral-Barbe", "Beluga-Stör", "Brachse", "Braschnikow-Hering",
        "Döbel", "Fluss - Wandermuschel", "Flussbarsch", "Flusskrebs", "Flussmuschel", "Giebel",
        "Glatt-Stör", "Grasfrosch", "Großmäuliger Büffelfisch", "Gründling", "Güster", "Hasel",
        "Hecht", "Karausche", "Kaspi-Maifisch", "Kaspineunauge", "Kaspische Forelle",
        "Kaspischer Schwarzrücken-Hering", "Kaulbarsch", "Kutum", "Laube", "Marmorkarpfen", "Nase",
        "Ostbrasse", "Persischer Stör", "Quappe", "Rapfen", "Rotauge", "Russischer Stör", "Scherg",
        "Schlammpeitzger", "Schleie", "Schuppenkarpfen", "Schwarzer Büffelfisch", "Seelaube",
        "Sichling", "Silberkarpfen", "Sterlet", "Südl. Neunstachliger Stichling", "Weißer Amur",
        "Weißlachs", "Wels", "Wildkarpfen", "Wobla", "Zander", "Zobel", "Zope",
    ],
    # Copper Lake (30 Fische)
    "Copper Lake": [
        "Aland", "Barbe", "Brachse", "C2 SuperFreak", "Dinkelsbühler Lederkarpfen",
        "Dinkelsbühler Spiegelkarpfen", "Dinkelsbühler Zeilenkarpfen", "Döbel", "F1 Karpfen",
        "Flussbarsch", "Giebel", "Grasfrosch", "Güster", "Hecht", "Hi Utsuri", "Karausche",
        "Kaulbarsch", "Kohaku", "Kvolsdorfsky-Schleie", "Laube", "Lederkarpfen",
        "Mameshibori Goshiki", "Narumi Asagi", "Orenji Ogon", "Rotauge", "Schläfergrundel",
        "Schleie", "Schuppenkarpfen", "Spiegelkarpfen", "Yotsushiro",
    ],
    # Lower Tunguska River (41 Fische)
    "Lower Tunguska River": [
        "Aland", "Amurwels", "Arktische Äsche", "Arktische Maräne", "Bachforelle", "Bachschmerle",
        "Baikal-Maräne", "Buckellachs", "Dreistachliger Stichling", "Dryagin-Saibling",
        "Flussbarsch", "Flussmuschel", "Giebel", "Grasfrosch", "Große Bodenrenke", "Hecht",
        "Karausche", "Kaulbarsch", "Kleine Bodenrenke", "Kleine Sibirische Maräne", "Lenok",
        "Muksun", "Nelma", "Ostbrasse", "Ostsibirische Äsche", "Peledmaräne", "Prosopium", "Quappe",
        "Regenbogenstint", "Schleie", "See-Elritze", "Seesaibling", "Sibirische Groppe",
        "Sibirischer Gründling", "Sibirischer Hasel", "Sibirischer Sterlet", "Sibirischer Stör",
        "Sibirisches Bachneunauge", "Taimen", "Tugun", "Tunguska Rotauge",
    ],
    # Yama River (28 Fische)
    "Yama River": [
        "Bachschmerle", "Brachymystax", "Buckellachs", "Chereshnev Saibling",
        "Dolly-Varden-Forelle", "Fernöstliches Neunauge", "Flussbarsch", "Japanischer Saibling",
        "Kaluga-Hausen", "Kamtschatka-Regenbogenforelle", "Keta-Lachs", "Königslachs",
        "Langnasen-Saugdöbel", "Lenok", "Masu-Lachs", "Masu-Lachs (Sesshaft)",
        "Mongolische Rotfeder", "Neiva", "Neunstachliger Stichling", "Ostsibirische Äsche",
        "Pazifisches Neunauge", "Prosopium", "Quappe", "Regenbogenstint", "Rotlachs", "Seesaibling",
        "Silberlachs", "Ugui",
    ],
    # Norwegian Sea (57 Fische)
    "Norwegian Sea": [
        "Aalmutter", "Adlerfisch", "Alfonsino", "Arktischer Rochen", "Atlantischer Hering",
        "Atlantischer Kabeljau", "Auster", "Blauer Seewolf", "Blauer Wittling",
        "Blauflossen-Thunfisch", "Blauleng", "Conger", "Doggerscharbe", "Dornhai",
        "Esmarks Aalmutter", "Europäische Sardine", "Europäischer Seehecht", "Fußballfisch",
        "Gefleckter Seewolf", "Gemeine Miesmuschel", "Gemeiner Kalmar", "Gestreifter Seewolf",
        "Gewöhnlicher Leng", "Gotteslachs", "Grenadierfisch", "Grönlandhai", "Heilbutt",
        "Heringshai", "Isländische Kammmuschel", "Kleiner Rotbarsch", "Kliesche", "Köhler",
        "Königskrabbe", "Kragenhai", "Langohr-Aalmutter", "Lumb", "Makrele", "Makrelenhecht",
        "Riesenhai", "Rotbarsch", "Schellfisch", "Scholle", "Schwarzer Degenfisch",
        "Schwarzer Heilbutt", "Schwarzfisch", "Schwertfisch", "Seehase", "Seekatze", "Seeskorpion",
        "Seeteufel", "Steinbutt", "Steinköhler", "Sternrochen", "Taschenkrebs", "Tiefenrotbarsch",
        "Wittling", "Wrackbarsch",
    ],
    # Elk Lake (19 Fische)
    "Elk Lake": [
        "Alligatorhecht", "Amerikanischer Maifisch", "Augenfleckenkammbarsch",
        "Blauer Sonnenbarsch", "Felsenbarsch", "Flachkopfwels", "Forellenbarsch",
        "Gefleckter Knochenhecht", "Gepunkteter Barsch", "Getüpfelter Gabelwels",
        "Rotohr-Sonnenbarsch", "Schwarzbarsch", "Schwarzer Crappie", "Streifenbarsch",
        "Süßwassertrommler", "Walleye", "Warmouth", "Weißbarsch", "Weißer Crappie",
    ],
}
