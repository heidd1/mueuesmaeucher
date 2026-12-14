"""
Bilder für die Galerie vorbereiten: verkleinern, einheitlich benennen, HTML ausgeben.

Fotos aus Kamera oder Handy sind oft 5000 px breit und mehrere MB gross.
Auf der Website reichen 1600 px: Das sieht auch in der Lightbox scharf aus,
ist aber etwa zehnmal kleiner und lädt entsprechend schneller.

Aufruf (im Terminal von VS Code, im Projektordner):

    python werkzeuge/bilder_verkleinern.py bilder_dokumente/2027-weihnachtsmarkt weihnachtsmarkt

Das Werkzeug
  1. nimmt alle JPG- und PNG-Dateien im Ordner, sortiert nach der Zahl im Namen
     (so kommt "Bild (2)" vor "Bild (10)"),
  2. dreht sie richtig (Handyfotos speichern die Drehung oft nur als Zusatzinfo),
  3. verkleinert sie auf höchstens 1600 px an der längeren Seite,
  4. speichert sie als weihnachtsmarkt-01.jpg, weihnachtsmarkt-02.jpg, …
     und löscht die Originale im Ordner (behalte also eine Kopie anderswo!),
  5. gibt die fertigen <img>-Zeilen aus, die du in galerie.html einfügen kannst.

Voraussetzung: Python und die Bildbibliothek Pillow (einmalig: pip install pillow).
"""

import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit('Pillow fehlt. Einmalig installieren mit:  pip install pillow')

MAX_KANTE = 1600   # längere Seite in Pixel
QUALITAET = 80     # JPG-Qualität: 80 ist von blossem Auge nicht vom Original zu unterscheiden
ENDUNGEN = {'.jpg', '.jpeg', '.png'}


def zahl_im_namen(pfad):
    """Sortierschlüssel: die erste Zahl im Dateinamen, sonst der Name selbst."""
    treffer = re.search(r'\d+', pfad.stem)
    return (int(treffer.group()) if treffer else float('inf'), pfad.name.lower())


def main():
    if len(sys.argv) != 3:
        sys.exit(__doc__)

    ordner = Path(sys.argv[1])
    name = sys.argv[2].lower()
    if not ordner.is_dir():
        sys.exit(f'Ordner nicht gefunden: {ordner}')
    if not re.fullmatch(r'[a-z0-9-]+', name):
        sys.exit('Der Name darf nur Kleinbuchstaben, Zahlen und Bindestriche enthalten, z. B. weihnachtsmarkt')

    bilder = sorted((p for p in ordner.iterdir() if p.suffix.lower() in ENDUNGEN), key=zahl_im_namen)
    if not bilder:
        sys.exit(f'Keine Bilder in {ordner}')

    stellen = max(2, len(str(len(bilder))))
    # Erst alles verkleinert in Zwischendateien schreiben, dann umbenennen.
    # So kann kein Bild ein anderes überschreiben, auch wenn das Werkzeug zweimal läuft.
    zwischen = []
    for nummer, quelle in enumerate(bilder, start=1):
        with Image.open(quelle) as bild:
            bild = ImageOps.exif_transpose(bild).convert('RGB')
            bild.thumbnail((MAX_KANTE, MAX_KANTE), Image.LANCZOS)
            ziel = ordner / f'.tmp-{nummer:0{stellen}d}.jpg'
            bild.save(ziel, 'JPEG', quality=QUALITAET, optimize=True, progressive=True)
            zwischen.append((ziel, bild.size))

    for quelle in bilder:
        quelle.unlink()

    zeilen = []
    for nummer, (tmp, (breite, hoehe)) in enumerate(zwischen, start=1):
        fertig = ordner / f'{name}-{nummer:0{stellen}d}.jpg'
        tmp.rename(fertig)
        pfad = fertig.as_posix()
        zeilen.append(
            f'<img src="{pfad}" alt="Impression vom {name.capitalize()}, Bild {nummer} von {len(zwischen)}" '
            f'width="{breite}" height="{hoehe}" loading="lazy" decoding="async">'
        )

    groesse = sum(p.stat().st_size for p in ordner.glob(f'{name}-*.jpg')) / 1024 / 1024
    print(f'Fertig: {len(zwischen)} Bilder, zusammen {groesse:.1f} MB.\n')
    print('Diese Zeilen in galerie.html einfügen (alt-Text bei Bedarf anpassen):\n')
    print('\n'.join(zeilen))


if __name__ == '__main__':
    main()
