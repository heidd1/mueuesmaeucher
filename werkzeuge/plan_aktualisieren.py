"""
Standplan des Weihnachtsmarkts aktualisieren
============================================

Baut einen in Inkscape bearbeiteten Plan (SVG) in die Webseite
261119_Weihnachtsmarkt_Plan.html ein und schreibt die Standliste neu.

Aufruf (im Projektordner):

    python werkzeuge/plan_aktualisieren.py Pfad/zum/Plan.svg

Was das Skript macht:
  1. Es ersetzt das SVG in der Plan-Seite durch das neue SVG.
  2. Es übernimmt den Bildausschnitt der Webseite (der Plan beginnt bei x=300).
  3. Es entfernt die gedruckte Legende "Stände" (die Webseite hat eine klickbare Liste).
  4. Es legt in jedes Standfeld eine unsichtbare Klickfläche und eine orange
     Hervorhebung. Ob das Feld links, rechts oder ganz zu einem Stand gehört,
     liest es aus der Position der Nummer im Feld.
  5. Es schreibt die Liste STAENDE (unten) als Daten in die Seite.

Voraussetzungen im SVG (so wie es in Inkscape aufgebaut ist):
  - Jedes Standfeld ist eine Gruppe mit einer id, die mit "g3" beginnt
    (entsteht automatisch, wenn man ein bestehendes Feld kopiert).
  - Die Standnummer steht als Text im Feld.
  - Das Festzelt ist das Rechteck mit der id FESTZELT_RECT_ID und trägt den Text "Festzelt".

Die übrige Seite (Design, Schriften, Klick-Logik, PDF-Links) bleibt unverändert.
"""
import html
import json
import re
import sys
from pathlib import Path

PLAN_HTML = Path(__file__).resolve().parent.parent / '261119_Weihnachtsmarkt_Plan.html'

# =====================================================================
#  HIER ANPASSEN: alle Stände (Nummer, Grösse, Name, Angebot).
#  Die Nummer muss gleich sein wie die Nummer im Plan.
# =====================================================================
STAENDE = [
    (1, 'Einzelstand', 'Müüsmäucher',
     'Müüsmäucher-Schüblig und Chääsprägu'),
    (2, 'Einzelstand', 'Drechsel-Meister',
     'Kleinere Drechselarbeiten: Schalen, Mühlen, Schreibgeräte, etc.'),
    (3, 'Doppelstand', 'Kreativ-Stöbli',
     'Handgefertigte Girlanden, Lampen, Kerzen, etc.'),
    (4, 'Einzelstand', 'Viva Italia',
     'Limoncello, Gebäck'),
    (5, 'Einzelstand', 'Amigos del Gulasch',
     'Gulasch und Flammlachs'),
    (6, 'Doppelstand', "Moni's Backstube",
     'Backwaren, Brot, Zopf und andere Naschereien'),
    (7, 'Doppelstand', 'Elvira & Therese',
     'Diverse Strickwaren (Socken und Bettsocken), Konfitüre, Magnete, Magnetwände, Karten, Spülschwämme'),
    (8, 'Doppelstand', 'Magicvofi',
     'Holzbastelarbeiten'),
    (9, 'Einzelstand', 'Bienen-Summ',
     'Winznauer Bienenhonig'),
    (10, 'Einzelstand', 'Glühwein',
     'Glühwein'),
    (11, 'Doppelstand', 'Jubla Winznau',
     'Crèpes, Popkorn'),
    (12, 'Einzelstand', 'Tschinscher',
     'Ingwer-Zitronen Likör in 35cl und 75cl Flaschen sowie Hot Apple Tschinscher'),
    (13, 'Einzelstand', 'NuKaNe',
     'Häkeltiere, Schmuck und Holzarbeiten'),
    (14, 'Doppelstand', 'Gönnerapéro',
     'Gönnerapéro für die Gönnerinnen und Gönner der Müüsmäucher.'),
    (15, 'Doppelstand', 'GUBLER.ch',
     'Gewinnspiel, Geschenksets, Gutscheine, Snacks, etc.'),
    (16, 'Doppelstand', 'Amilu Herzensstück / Drehmoment Keramik',
     'Selbstgenähte Taschen, Beautybags, Scrunchies'),
    (17, 'Einzelstand', 'Sälbergmachts',
     'Handarbeiten aus Stoff, Wolle und anderen Materialien: Taschen, Etuis, Kissen, Dekosachen, etc.'),
    (18, 'Einzelstand', "Waldy's Honky Tonk",
     'Hot Toddy, Whiskydegustation'),
    (19, 'Einzelstand', 'Saanaryx',
     'Handgemachte Naturseifen, feste Shampoos und Conditioner, Körperbutter, Balsame, natürliche Pflegeprodukte sowie liebevoll zusammengestellte Geschenksets und kleine Wohlfühlrituale – sorgfältig von Hand in der Schweiz hergestellt.'),
    (20, 'Einzelstand', 'dis Voguhuus',
     'Selber hergestellte Vogelhäuser, Nistkästen und Futterstationen die mit viel Liebe bemalt wurden. Dazu Insektenhotels.'),
    (21, 'Doppelstand', "Ursi's Gewürzwelt & Lilo's Art",
     "Gewürze, Risotto's, Backmischungen, Konfis, Chutneys"),
    (22, 'Einzelstand', 'Lostorfer Natur Produkte',
     'getrocknete Früchte, Gemüse, Tee, Pilze, verschiedenes Gebäck, Sirup, Konfitüre und Likör'),
    (23, 'Einzelstand', 'Bücherverkauf Kirche',
     'Bücher, Karten, kleine Geschenke, Bhaltis'),
    (24, 'Doppelstand', "GUBU'S HANDWÄRCH",
     'Kinderstühle (gehäkelt), Oberteile, Holzbrand (kein Laser), Gestricktes, Genähtes, Gutes aus Küche und Garten.'),
    (25, 'Doppelstand', 'NatURkraft Kristalle und Kräuter',
     'selbstgemachte Pflegeprodukte Salbe, Massageöle, Roll-ons, Räucherpralinen, Badekugeln, Naturschmuck, Bergkristalle, Edelsteine'),
    (26, 'Einzelstand', 'E&A',
     'Karten (fotografie und design), Weihnachtsdeko, second Hand sylvanian Families figuren, gehäkelte Mützen/Körbe/Stirnbänder'),
    (27, 'Einzelstand', 'Are you Nuts?',
     'Gebrannte Mandeln und Cashews'),
    (28, 'Einzelstand', 'La maison d’amour by nila',
     'Mini Pancakes'),
]

# Was im Festzelt angeboten wird (erscheint beim Klick aufs Zelt, mit Links zu den Karten-PDFs).
FESTZELT = [
    'Müüsmäucher-Schüblig',
    'Chäsprägu',
    'Verschiedene heisse und kalte Getränke',
    'Dessert',
    'Kaffee und Kuchen',
]
FESTZELT_RECT_ID = 'rect470'
# =====================================================================

FELD_BREITE, FELD_HOEHE, HALB = 90.708664, 37.795277, 45.354332


def abbrechen(meldung):
    sys.exit('FEHLER: ' + meldung)


def zahl(v):
    """Zahl so schreiben, wie sie im SVG steht (ohne unnötige Nullen)."""
    return str(int(v)) if float(v).is_integer() else ('%.6f' % v).rstrip('0').rstrip('.')


def gruppe_entfernen(svg, gruppen_id):
    """Entfernt eine <g>-Gruppe samt allen verschachtelten Gruppen."""
    start = svg.find('<g id="%s"' % gruppen_id)
    if start < 0:
        return svg, False
    tiefe, i = 0, start
    while True:
        auf, zu = svg.find('<g', i), svg.find('</g>', i)
        if auf != -1 and auf < zu:
            tiefe, i = tiefe + 1, auf + 2
        else:
            tiefe, i = tiefe - 1, zu + 4
            if tiefe == 0:
                return svg[:start] + svg[i:], True


def main():
    if len(sys.argv) != 2:
        abbrechen('Bitte den Pfad zum SVG angeben, z. B.:\n  python werkzeuge/plan_aktualisieren.py Plan.svg')
    svg_pfad = Path(sys.argv[1])
    if not svg_pfad.exists():
        abbrechen('SVG nicht gefunden: %s' % svg_pfad)

    seite = PLAN_HTML.read_text(encoding='utf-8')
    neu = svg_pfad.read_text(encoding='utf-8')
    alt_svg = seite[seite.find('<svg'):seite.find('</svg>') + 6]
    s = neu[neu.find('<svg'):neu.rfind('</svg>') + 6]
    if not alt_svg or not s.startswith('<svg'):
        abbrechen('Kein <svg> gefunden (in der Plan-Seite oder im neuen SVG).')

    nummern = [nr for nr, *_ in STAENDE]
    if len(set(nummern)) != len(nummern):
        abbrechen('Eine Standnummer kommt in STAENDE doppelt vor.')
    index_von = {nr: i for i, nr in enumerate(nummern)}

    # Standdaten für die Seite (Festzelt als letzter Eintrag)
    D = [{'old': str(nr), 'nr': str(nr), 'size': grösse, 'name': name, 'offer': angebot, 'nopos': False}
         for nr, grösse, name, angebot in STAENDE]
    D.append({'old': '', 'nr': '', 'size': 'Festzelt', 'name': 'Festzelt', 'offer': '',
              'tent': True, 'items': FESTZELT, 'nopos': False})
    zelt_i = len(D) - 1

    # 1. Wurzel-Element der Webseite übernehmen (Ausschnitt ab x=300, id="plan")
    s = alt_svg[:alt_svg.find('>') + 1] + s[s.find('>') + 1:]

    # 2. Ausblend-Maske an den Ausschnitt anpassen
    for tag in ('mask id="fade1"', 'rect id="fm1"', 'rect id="fL1"'):
        alt_el = re.search(r'<%s[^>]*>' % tag, alt_svg)
        if alt_el:
            s = re.sub(r'<%s[^>]*>' % tag, lambda m: alt_el.group(0), s, count=1)

    # 3. Gedruckte Legende entfernen
    s, entfernt = gruppe_entfernen(s, 'g2')
    if not entfernt:
        print('Hinweis: keine Legende (Gruppe "g2") gefunden – nichts entfernt.')

    # 4. Standfelder mit Klickflächen versehen
    gefunden = []

    def feld(m):
        kopf, inhalt = m.group(1), m.group(2)
        texte = re.findall(r'<text[^>]*\bx="([^"]+)"[^>]*>(?:(?!</text>).)*?<tspan[^>]*>([^<]*)</tspan>', inhalt, re.S)
        plaetze = []  # (x, breite, nummer)
        for x, text in texte:
            text = text.strip()
            if not text.isdigit():
                continue
            nr = int(text)
            if nr not in index_von:
                abbrechen('Im Plan steht Stand %d, aber in STAENDE fehlt er.' % nr)
            x = abs(float(x))  # gedrehte Felder haben negative x-Werte
            if abs(x - HALB) < 2:
                plaetze.append((0.0, FELD_BREITE, nr))   # Nummer in der Mitte: ganzes Feld
            elif x < HALB:
                plaetze.append((0.0, HALB, nr))          # linke Hälfte
            else:
                plaetze.append((HALB, HALB, nr))         # rechte Hälfte
        if not plaetze:
            return m.group(0)
        hl = ''.join('<rect class="hl" data-i="%d" x="%s" y="0" width="%s" height="%s" rx="5"/>'
                     % (index_von[nr], zahl(x), zahl(b), zahl(FELD_HOEHE)) for x, b, nr in plaetze)
        hit = ''
        for x, b, nr in plaetze:
            gefunden.append(nr)
            label = html.escape('Stand %d %s' % (nr, STAENDE[index_von[nr]][2]), quote=True)
            hit += ('<rect class="hit" data-i="%d" x="%s" y="0" width="%s" height="%s" tabindex="0" '
                    'role="button" aria-label="%s"/>' % (index_von[nr], zahl(x), zahl(b), zahl(FELD_HOEHE), label))
        kopf = kopf[:-1] + ' class="stand">'
        ende_hintergrund = inhalt.find('/>') + 2   # hl direkt über dem grünen Hintergrund
        return kopf + inhalt[:ende_hintergrund] + hl + inhalt[ende_hintergrund:] + hit + '</g>'

    s = re.sub(r'(<g id="g3[^"]*"[^>]*>)(.*?)</g>', feld, s, flags=re.S)

    doppelt = sorted({nr for nr in gefunden if gefunden.count(nr) > 1})
    if doppelt:
        abbrechen('Diese Nummern stehen mehrfach im Plan: %s' % doppelt)
    ohne_feld = sorted(set(nummern) - set(gefunden))
    if ohne_feld:
        abbrechen('Diese Stände haben kein Feld im Plan: %s' % ohne_feld)

    # 5. Festzelt: Hervorhebung über dem Zelt, Klickfläche über dem Wort "Festzelt"
    zelt = re.search(r'<rect[^>]*id="%s"[^>]*/>' % FESTZELT_RECT_ID, s)
    if not zelt:
        abbrechen('Festzelt-Rechteck (id="%s") nicht gefunden.' % FESTZELT_RECT_ID)
    attr = dict(re.findall(r'\b(x|y|width|height|transform)="([^"]*)"', zelt.group(0)))
    geo = ' '.join('%s="%s"' % (k, attr[k]) for k in ('x', 'y', 'width', 'height', 'transform') if k in attr)
    s = s.replace(zelt.group(0), zelt.group(0) + '<rect %s class="hl" data-i="%d" rx="12"/>' % (geo, zelt_i), 1)
    zelt_text = re.search(r'<text[^>]*>(?:(?!</text>).)*?>Festzelt</tspan></text>', s, re.S)
    if not zelt_text:
        abbrechen('Text "Festzelt" im Plan nicht gefunden.')
    s = s.replace(zelt_text.group(0), zelt_text.group(0) +
                  '<rect %s class="hit" data-i="%d" tabindex="0" role="button" aria-label="Festzelt"/>' % (geo, zelt_i), 1)

    # Seite zusammensetzen und speichern
    seite = seite.replace(alt_svg, s, 1)
    seite = re.sub(r'const D=\[.*?\];', lambda m: 'const D=' + json.dumps(D, ensure_ascii=False) + ';',
                   seite, count=1, flags=re.S)
    PLAN_HTML.write_text(seite, encoding='utf-8', newline='')
    print('Fertig: %d Stände und das Festzelt in %s eingebaut.' % (len(STAENDE), PLAN_HTML.name))


if __name__ == '__main__':
    main()
