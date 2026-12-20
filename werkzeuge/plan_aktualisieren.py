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
  4. Es legt auf jedes Standfeld (grünes Rechteck) eine unsichtbare Klickfläche
     und eine orange Hervorhebung. Steht eine Nummer im Feld, gehört es ganz zu
     diesem Stand; stehen zwei darin, gehört die linke Hälfte dem linken Stand.
  5. Es schreibt die Liste STAENDE (unten) als Daten in die Seite.

Voraussetzungen im SVG (so wie es in Inkscape aufgebaut ist):
  - Jedes Standfeld ist ein grünes Rechteck (Füllung #004900), gefolgt von seiner
    Nummer als Text (entsteht automatisch, wenn man ein bestehendes Feld kopiert).
    Felder dürfen verschoben, gedreht und gruppiert sein.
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
    (19, 'Einzelstand', 'dis Voguhuus',
     'Selber hergestellte Vogelhäuser, Nistkästen und Futterstationen die mit viel Liebe bemalt wurden. Dazu Insektenhotels.'),
    (20, 'Doppelstand', "Ursi's Gewürzwelt & Lilo's Art",
     "Gewürze, Risotto's, Backmischungen, Konfis, Chutneys"),
    (21, 'Einzelstand', 'Lostorfer Natur Produkte',
     'getrocknete Früchte, Gemüse, Tee, Pilze, verschiedenes Gebäck, Sirup, Konfitüre und Likör'),
    (22, 'Einzelstand', 'Bücherverkauf Kirche',
     'Bücher, Karten, kleine Geschenke, Bhaltis'),
    (23, 'Doppelstand', "GUBU'S HANDWÄRCH",
     'Kinderstühle (gehäkelt), Oberteile, Holzbrand (kein Laser), Gestricktes, Genähtes, Gutes aus Küche und Garten.'),
    (24, 'Doppelstand', 'NatURkraft Kristalle und Kräuter',
     'selbstgemachte Pflegeprodukte Salbe, Massageöle, Roll-ons, Räucherpralinen, Badekugeln, Naturschmuck, Bergkristalle, Edelsteine'),
    (25, 'Einzelstand', 'E&A',
     'Karten (fotografie und design), Weihnachtsdeko, second Hand sylvanian Families figuren, gehäkelte Mützen/Körbe/Stirnbänder'),
    (26, 'Einzelstand', 'Are you Nuts?',
     'Gebrannte Mandeln und Cashews'),
]

# Was im Festzelt angeboten wird (erscheint beim Klick aufs Zelt, mit Links zu den Karten-PDFs).
FESTZELT = [
    'Müüsmäucher-Schüblig',
    'Chäsprägu',
    'Verschiedene heisse und kalte Getränke',
]
FESTZELT_RECT_ID = 'rect470'
# =====================================================================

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
    #    Ein Standfeld ist ein grünes Rechteck (fill:#004900). Seine Nummer(n) sind die
    #    Texte, die danach auf derselben Ebene folgen, bis zum nächsten grünen Rechteck
    #    oder bis die Gruppe endet. Eine Nummer: das ganze Rechteck gehört dem Stand.
    #    Zwei Nummern (Doppelfeld mit Trennstrich): links ein Stand, rechts der andere.
    #    Klickfläche und Hervorhebung übernehmen Lage und Drehung des Rechtecks, darum
    #    dürfen Felder in Inkscape frei verschoben, gedreht und verschachtelt sein.
    s = re.sub(r'<rect\b[^>]*\bclass="(?:hit|hl)"[^>]*/>', '', s)   # alte Klickflächen weg
    gefunden = []
    gruen = re.compile(r'<rect\b[^>]*fill:#004900[^>]*/>')
    text_re = re.compile(r'<text\b[^>]*>(?:(?!</text>).)*?<tspan[^>]*>\s*(\d+)\s*</tspan>\s*</text>', re.S)
    einfuegen = []   # (position, text)

    def attr(el, name):
        m = re.search(r'\s%s="([^"]*)"' % name, el)
        return m.group(1) if m else None

    for m in gruen.finditer(s):
        el = m.group(0)
        if attr(el, 'id') == FESTZELT_RECT_ID:
            continue
        # Bereich des Feldes: bis zum nächsten grünen Rechteck oder Ende der Gruppe
        tiefe = 0
        naechstes = gruen.search(s, m.end())
        grenze = naechstes.start() if naechstes else len(s)
        texte = []
        for t in re.finditer(r'<g\b|</g>|<text\b', s[m.end():grenze]):
            pos = m.end() + t.start()
            if t.group(0) == '<g':
                tiefe += 1
            elif t.group(0) == '</g>':
                tiefe -= 1
                if tiefe < 0:
                    break
            elif tiefe == 0:
                tm = text_re.match(s, pos)
                if tm:
                    texte.append(tm)
        if not texte:
            continue
        x, y = float(attr(el, 'x') or 0), float(attr(el, 'y') or 0)
        b, h = float(attr(el, 'width')), float(attr(el, 'height'))
        tf = attr(el, 'transform')
        tf = ' transform="%s"' % tf if tf else ''
        if len(texte) == 1:
            plaetze = [(x, b, int(texte[0].group(1)))]
        elif len(texte) == 2:
            mitte = x + b / 2
            plaetze = [(x if float(attr(t.group(0), 'x')) < mitte else mitte, b / 2, int(t.group(1)))
                       for t in texte]
            if plaetze[0][0] == plaetze[1][0]:
                abbrechen('Im Doppelfeld %s stehen beide Nummern auf derselben Seite.' % '/'.join(t.group(1) for t in texte))
        else:
            abbrechen('Ein Standfeld enthält mehr als zwei Nummern: %s' % [t.group(1) for t in texte])
        hl, hit = '', ''
        for px, pb, nr in plaetze:
            if nr not in index_von:
                abbrechen('Im Plan steht Stand %d, aber in STAENDE fehlt er.' % nr)
            gefunden.append(nr)
            geo = 'x="%s" y="%s" width="%s" height="%s"%s' % (zahl(px), zahl(y), zahl(pb), zahl(h), tf)
            label = html.escape('Stand %d %s' % (nr, STAENDE[index_von[nr]][2]), quote=True)
            hl += '<rect class="hl" data-i="%d" %s rx="5"/>' % (index_von[nr], geo)
            hit += ('<rect class="hit" data-i="%d" %s tabindex="0" role="button" aria-label="%s"/>'
                    % (index_von[nr], geo, label))
        einfuegen.append((m.end(), hl))            # Hervorhebung direkt über dem grünen Feld
        einfuegen.append((texte[-1].end(), hit))   # Klickfläche über der Nummer
    for pos, text in sorted(einfuegen, key=lambda e: e[0], reverse=True):
        s = s[:pos] + text + s[pos:]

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
