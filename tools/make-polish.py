#!/usr/bin/env python3
"""Makes the Polish home page, pl/index.html, from index.html.

Run from anywhere after changing index.html:  python3 tools/make-polish.py
Every English text needs a line in TEXTS. If one is missing, or a line no longer
matches the page, this stops and says which, and pl/index.html is left alone.
"""
import html.parser, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent

# English as it stands in index.html -> Polish
TEXTS = {
    # head
    'cotoaleksandra · Aleksandra (Ola) Grotkowska, designer in Warsaw': 'cotoaleksandra · Aleksandra (Ola) Grotkowska, projektantka z Warszawy',
    'Aleksandra (Ola) Grotkowska, aka cotoaleksandra: digital designer, web designer, video editor and art director based in Warsaw.': 'Aleksandra (Ola) Grotkowska, czyli cotoaleksandra: projektantka stron internetowych i digital designerka, montażystka wideo i art directorka z Warszawy.',
    'content="Digital designer, web designer, video editor and art director based in Warsaw."': 'content="Projektantka stron internetowych i digital designerka, montażystka wideo i art directorka z Warszawy."',
    'content="Aleksandra (Ola) Grotkowska by a window with her dog Karol"': 'content="Aleksandra (Ola) Grotkowska przy oknie z psem Karolem"',
    # menu (the menu itself stays English on both pages: Ola's choice)
    'aria-label="Categories"': 'aria-label="Kategorie"',
    # main page
    'Aleksandra (Ola) Grotkowska, digital designer in Warsaw, standing by a window with her dog Karol in her arms': 'Aleksandra (Ola) Grotkowska, projektantka z Warszawy, stoi przy oknie z psem Karolem na rękach',
    'Hi, I’m Aleksandra (Ola) Grotkowska, a designer and art director based in Warsaw.': 'Cześć, jestem Aleksandra (Ola) Grotkowska, projektantka i art directorka z Warszawy.',
    'My work covers digital design, UI/UX, visual identity, creative concepts and direction: websites, interactive invitations, campaigns and short films.': 'Zajmuję się digital designem, UI/UX, identyfikacją wizualną, konceptami kreatywnymi i art directionem. Tworzę strony internetowe, interaktywne zaproszenia, kampanie i krótkie filmy.',
    'I work with small brands, galleries and magazines, from the first concept to the finished piece.': 'Pracuję z małymi markami, galeriami i magazynami, od pierwszego pomysłu do gotowego projektu.',
    # work
    '>Previous work</h2>': '>Projekty</h2>',
    'Tarot card with an old woodcut and the name Tarocik, from the tarot website designed by Aleksandra (Ola) Grotkowska': 'Karta tarota ze starą ryciną i napisem Tarocik, ze strony o tarocie, którą zaprojektowała Aleksandra (Ola) Grotkowska',
    'Own project. Tarot website in Polish and English: concept, design and build.': 'Projekt własny. Strona o tarocie po polsku i angielsku: koncepcja, projekt i wykonanie.',
    '>Visit tarocik.com<': '>Zobacz tarocik.com<',
    'aniomalie logo: a hand-drawn framed picture hanging from a nail': 'Logo aniomalie: odręcznie narysowany obrazek w ramie, wiszący na gwoździu',
    'Portfolio website for a polymer clay artist.': 'Strona z portfolio artystki tworzącej z modeliny.',
    '>Visit aniomalie.com<': '>Zobacz aniomalie.com<',
    'artsaw logo, black on lime green': 'Logo artsaw, czarne na limonkowym tle',
    'Launch website for an art project in Warsaw.': 'Strona na start projektu artystycznego w Warszawie.',
    '>Visit artsaw.art<': '>Zobacz artsaw.art<',
    'USTA logo with the word sklep (shop), from the online shop designed by Aleksandra (Ola) Grotkowska': 'Logo USTA z napisem sklep, ze sklepu internetowego, który zaprojektowała Aleksandra (Ola) Grotkowska',
    'Uczta logo, red on linen white': 'Logo Uczty, czerwone na lnianej bieli',
    'Website for Uczta, a brand of hand-dyed tablecloths and fabrics by Emilia Walędzik. Designed and built by me.': 'Strona marki Uczta, czyli ręcznie farbowanych obrusów i tkanin Emilii Walędzik. Projekt i wykonanie.',
    '>Visit uczta.cotoaleksandra.com<': '>Zobacz uczta.cotoaleksandra.com<',
    '>USTA online shop<': '>Sklep internetowy USTA<',
    'Online shop for USTA magazine, designed and built by me.': 'Sklep internetowy magazynu USTA: projekt i wykonanie.',
    '>Visit ustamagazyn.pl/sklep<': '>Zobacz ustamagazyn.pl/sklep<',
    'Artist Edyta Hul sitting in a chair in front of a dark red and blue painting, makeup by Aleksandra (Ola) Grotkowska': 'Artystka Edyta Hul siedzi w fotelu na tle ciemnego, czerwono-niebieskiego obrazu, makijaż: Aleksandra (Ola) Grotkowska',
    '>Artist Edyta Hul makeup for photoshoot<': '>Makijaż artystki Edyty Hul do sesji zdjęciowej<',
    'Cover of the USTA magazine Warsaw guide: the Palace of Culture above the fog. Layout by Aleksandra (Ola) Grotkowska': 'Okładka przewodnika USTA po Warszawie: Pałac Kultury ponad mgłą. Skład: Aleksandra (Ola) Grotkowska',
    '>USTA Warsaw guide<': '>Przewodnik USTA po Warszawie<',
    'Layout and typesetting of the USTA Warsaw guide.': 'Układ graficzny i skład przewodnika USTA po Warszawie.',
    '>See the guide at ustamagazyn.pl<': '>Zobacz przewodnik na ustamagazyn.pl<',
    'Piękna Gallery logo, white on black': 'Logo Piękna Gallery, białe na czarnym tle',
    'SEO fixes, modernisation and visual upgrades.': 'Poprawki SEO, modernizacja i odświeżenie wyglądu.',
    'Piękna is a contemporary art gallery in Warsaw. I modernised their website, refreshed how it looks and improved its SEO. Search Google for <span lang="pl">“galeria sztuki współczesnej warszawa”</span> and it now comes up near the top, much higher than before.': 'Piękna to galeria sztuki współczesnej w Warszawie. Unowocześniłam jej stronę, odświeżyłam wygląd i poprawiłam SEO. Po wpisaniu w Google „galeria sztuki współczesnej warszawa” strona pojawia się teraz blisko początku wyników, dużo wyżej niż wcześniej.',
    '>Visit pieknagallery.pl<': '>Zobacz pieknagallery.pl<',
    'Virtual invite: a cream paper envelope closed with a red wax seal, designed by Aleksandra (Ola) Grotkowska': 'Wirtualne zaproszenie: kremowa koperta z czerwoną pieczęcią lakową, projekt: Aleksandra (Ola) Grotkowska',
    '>Virtual invites<': '>Wirtualne zaproszenia<',
    'Animated invitations with an online reply form, designed and built by me. This one is for the Xmass Ferment Christmas fair, made for USTA.': 'Animowane zaproszenia z formularzem odpowiedzi online, projekt i wykonanie. To zaproszenie powstało dla USTA, na targi świąteczne Xmass Ferment.',
    'Tap the seal to open it. This is a demo, so your reply won’t be sent.': 'Kliknij pieczęć, żeby otworzyć. To wersja demo, więc Twoja odpowiedź nie zostanie wysłana.',
    '>Open it full screen<': '>Otwórz na pełnym ekranie<',
    'Kiss the Frog logo, black on terracotta': 'Logo Kiss the Frog, czarne na ceglastym tle',
    'Newsletter system for a fashion brand in Warsaw.': 'System newslettera dla warszawskiej marki modowej.',
    'I made both parts: the sign-up form on their website and the emails subscribers get, sent with Resend.': 'Zrobiłam obie części: formularz zapisu na stronie i maile, które dostają subskrybenci, wysyłane przez Resend.',
    '>Visit kissthefrog.com.pl<': '>Zobacz kissthefrog.com.pl<',
    'Bürn Yer Boats logo with a smiley inside the O': 'Logo Bürn Yer Boats z buźką w literze O',
    'Website for a video magazine made by its members, designed and built by me.': 'Strona magazynu wideo tworzonego przez jego członków: projekt i wykonanie.',
    'This is a demo with sample stories. In the full version members can join, comment and post in the marketplace, and the editors publish everything themselves.': 'To wersja demonstracyjna z przykładowymi tekstami. W pełnej wersji można dołączyć, komentować i dodawać ogłoszenia, a redakcja publikuje wszystko samodzielnie.',
    '>Visit Burn Yer Boats<': '>Zobacz Burn Yer Boats<',
    'Crayon drawing of a smiling blue swordfish carrying a letter on its nose, from Mostly Fish by Aleksandra (Ola) Grotkowska': 'Rysunek kredką: uśmiechnięty niebieski miecznik z listem na nosie, z projektu Mostly Fish, Aleksandra (Ola) Grotkowska',
    'My own project: I make fish out of paper, wood, paint and whatever else, and they all end up here.': 'Mój własny projekt: robię ryby z papieru, drewna, farby i czego popadnie, a wszystkie trafiają tutaj.',
    'There will be a mail club too, with something fishy in your letterbox every month. Opening soon.': 'Będzie też klub pocztowy: co miesiąc coś rybnego w Twojej skrzynce. Zapisy wkrótce.',
    '>Visit Mostly Fish<': '>Zobacz Mostly Fish<',
    # creations, contact
    '>Creations</h2>': '>Rękodzieło</h2>',
    'Things I make with my hands.': 'Rzeczy, które robię własnymi rękami.',
    '>Contact</h2>': '>Kontakt</h2>',
    'Portrait of Aleksandra (Ola) Grotkowska looking at the camera, sitting at a wooden table with her dog Karol': 'Portret: Aleksandra (Ola) Grotkowska patrzy w obiektyw, siedzi przy drewnianym stole z psem Karolem',
    # pop-up
    '>close</button>': '>zamknij</button>',
    'title="Virtual invite"': 'title="Wirtualne zaproszenie"',
    "`The ${a.querySelector('h3').textContent} website`": "`Strona: ${a.querySelector('h3').textContent}`",
}

# Not texts: addresses and the switch itself
CHANGES = {
    '<html lang="en">': '<html lang="pl">',
    '<link rel="canonical" href="https://cotoaleksandra.com/">': '<link rel="canonical" href="https://cotoaleksandra.com/pl/">',
    '<meta property="og:url" content="https://cotoaleksandra.com/">': '<meta property="og:url" content="https://cotoaleksandra.com/pl/">\n  <meta property="og:locale" content="pl_PL">',
    '"@id": "https://cotoaleksandra.com/#profilepage",\n        "url": "https://cotoaleksandra.com/",': '"@id": "https://cotoaleksandra.com/pl/#profilepage",\n        "url": "https://cotoaleksandra.com/pl/",\n        "inLanguage": "pl",',
    '"Aleksandra (Ola) Grotkowska, designer and art director based in Warsaw: previous work and contact."': '"Aleksandra (Ola) Grotkowska, projektantka i art directorka z Warszawy: projekty i kontakt."',
    '<a href="/pl/" hreflang="pl" lang="pl" aria-label="Polski">PL</a> / <span aria-current="true">ENG</span>': '<span aria-current="true">PL</span> / <a href="/" hreflang="en" lang="en" aria-label="English">ENG</a>',
}

# Texts that are the same in both languages
SAME = {'Aleksandra (Ola)', 'Grotkowska', 'Aleksandra (Ola) Grotkowska', 'Tarocik', 'aniomalie', 'artsaw',
        'Piękna Gallery', 'Kiss the Frog', 'Uczta', 'Burn Yer Boats', 'Mostly Fish', 'fot. Olga Urbanek', 'cotoaleksandra@gmail.com', 'Instagram',
        'work', 'creations', 'contact', 'desktop', 'PL', 'ENG', '/', 'Polski', 'English'}


class Texts(html.parser.HTMLParser):
    """Collects the visible texts, alts and labels of the page's body."""
    def __init__(self):
        super().__init__()
        self.found, self.skip, self.body = set(), False, False
    def handle_starttag(self, tag, attrs):
        self.body = self.body or tag == 'body'
        self.skip = tag in ('script', 'style')
        if self.body:
            self.found |= {v.strip() for k, v in attrs if k in ('alt', 'title', 'aria-label') and v}
    def handle_endtag(self, tag):
        self.skip = False
    def handle_data(self, data):
        if self.body and not self.skip and data.strip():
            self.found.add(data.strip())


def texts(page):
    t = Texts()
    t.feed(page)
    return t.found


def main():
    en = (ROOT / 'index.html').read_text(encoding='utf-8')
    pl, problems = en, []
    for old, new in CHANGES.items():
        if pl.count(old) != 1:
            problems.append(f'not found once: {old}')
        pl = pl.replace(old, new)
    for old, new in sorted(TEXTS.items(), key=lambda t: -len(t[0])):
        if old not in pl:
            problems.append(f'no longer on the page: {old}')
        # no single letters left at the end of a line
        pl = pl.replace(old, re.sub(r'(?<=[ (])([aiouwzAIOUWZ]) ', '\\1\u00a0', new))
    problems += [f'needs Polish: {t}' for t in sorted((texts(en) & texts(pl)) - SAME)]
    if problems:
        sys.exit('pl/index.html not changed.\n' + '\n'.join(problems))
    # the page lives one folder down
    pl = re.sub(r'((?:src|href|data-shot)=")(work/|desktop/)', r'\1/\2', pl)
    pl = re.sub(r'<!-- The home page: a basic page.*?-->', '<!-- Made by tools/make-polish.py from /index.html. Do not edit here. -->', pl, flags=re.S)
    (ROOT / 'pl').mkdir(exist_ok=True)
    (ROOT / 'pl/index.html').write_text(pl, encoding='utf-8')
    print('pl/index.html made')


main()
