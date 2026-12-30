# Müüsmäucher Winznau – Website

Website des Vereins **Müüsmäucher Winznau**: [mueuesmaeucher.ch](https://mueuesmaeucher.ch)

Die Seite besteht aus reinem HTML, CSS und JavaScript. Es gibt kein Framework und keinen Build-Schritt: Was im Ordner liegt, wird genau so veröffentlicht.

---

## Technischer Überblick (für die Übernahme)

Alles Wichtige auf einen Blick. Die Kapitel danach beschreiben die wiederkehrenden Arbeiten Schritt für Schritt.

### Betrieb

| Thema | Stand |
|---|---|
| **Code** | GitHub-Repo [heidd1/mueuesmaeucher](https://github.com/heidd1/mueuesmaeucher) (Konto heidd1). Für Schreibrechte: *Settings → Collaborators*. |
| **Hosting** | GitHub Pages aus dem Branch **`neuer_branch`** (Standard-Branch), Ordner `/` (root). Jeder Push dorthin ist nach 1–2 Minuten live. Es gibt keine CI und keinen Build. |
| **Domain** | `mueuesmaeucher.ch`. Die DNS-Zone liegt bei **Infomaniak** (`ns11/ns12.infomaniak.ch`), die A-Records zeigen auf GitHub Pages (`185.199.108–111.153`). Die Datei `CNAME` im Repo gehört dazu. |
| **Andere Branches** | `main` und `backup-before-remove-neuer_branch` sind alte Stände und werden nicht veröffentlicht. |

### Externe Dienste

Diese Dienste laufen über fremde Konten. Wer die Website übernimmt, braucht Zugang dazu oder muss sie durch eigene ersetzen.

| Dienst | Wofür | Wo im Code |
|---|---|---|
| **Formspree** | Kontaktformular, schickt die Nachrichten per E-Mail | `kontakt.html`, `action="https://formspree.io/f/xrebwdvn"` |
| **Google Forms** | Anmeldeformular eines Anlasses (als `<iframe>`) | `aktuelles.html` |
| **RaiseNow** (TWINT) | Spendenknopf für Gönnerinnen und Gönner (Solution-ID `kfpgs`). Das Skript kommt von unpkg. | `goenner.html`, `initGonnerDonation()` in `script.js` |
| **Google Fonts** | Schrift Oswald | `<head>` jeder Seite |
| **Facebook, Instagram** | Nur Links im Footer | alle Seiten |

Ausser diesen Diensten gibt es kein Backend, keine Datenbank und kein Tracking.

### Aufbau des Codes

- **7 HTML-Seiten** mit gemeinsamem `style.css` und `script.js`. Header, Navigation und Footer sind in jeder Seite kopiert, es gibt keine Templates. Wenn du die Navigation änderst, musst du das in allen Seiten tun.
- **`script.js`** ist in Abschnitte gegliedert (`// ===== … =====`). Jede Funktion prüft zuerst, ob ihr Element auf der Seite vorkommt. Darum läuft die Datei auf allen Seiten.
- **`261119_Weihnachtsmarkt_Plan.html`** ist eine eigenständige Seite mit eigenem CSS, JS und eingebetteter Schrift (Agency FB als Base64). Sie wird per `<iframe>` in `weihnachtsmarkt.html` eingebunden und meldet ihre Höhe per `postMessage`. Die Seite wird nicht von Hand bearbeitet, sondern mit `werkzeuge/plan_aktualisieren.py` aus einem Inkscape-SVG erzeugt ([Anleitung](#standplan-aktualisieren)). Der Name stammt aus der Entstehung (2026-11-19); wenn du ihn änderst, musst du beide Verweise in `weihnachtsmarkt.html` anpassen.
- **Werkzeuge** (`werkzeuge/`): Python 3. `bilder_verkleinern.py` braucht Pillow (`pip install pillow`), `plan_aktualisieren.py` braucht nur die Standardbibliothek. Für den Standplan brauchst du Inkscape.

### Lokal testen

```
python -m http.server 8000
```

Danach ist die Seite unter http://localhost:8000 erreichbar. Mit einem Server statt per Doppelklick funktionieren auch das Favicon (absoluter Pfad `/favicon.svg`) und die Höhenanpassung des eingebetteten Standplans.

---

## Inhalt

1. [Seiten und Dateien](#seiten-und-dateien)
2. [Lokal ansehen](#lokal-ansehen)
3. [Veröffentlichen](#veröffentlichen)
4. [Saisonale Änderungen (Weihnachtsmarkt)](#saisonale-änderungen-weihnachtsmarkt)
   - [Vor dem Markt: Saison einschalten](#vor-dem-markt-saison-einschalten)
   - [Nach dem Markt: Saison ausschalten](#nach-dem-markt-saison-ausschalten)
5. [Häufige Aufgaben](#häufige-aufgaben)
6. [Jahreswechsel](#jahreswechsel)

---

## Seiten und Dateien

| Datei | Inhalt |
|---|---|
| `index.html` | Startseite mit dem aktuellen Anlass und den Flyer-Bildern |
| `weihnachtsmarkt.html` | **Saisonseite** Weihnachtsmarkt: Daten, Programm, Standplan, ABC zum Herunterladen, Rückblick (vor dem Markt zusätzlich die Standanmeldung) |
| `261119_Weihnachtsmarkt_Plan.html` | Interaktiver Standplan. Er wird in `weihnachtsmarkt.html` eingebettet, lässt sich aber auch einzeln öffnen. |
| `ueber-uns.html` | Verein und Mitglieder |
| `aktuelles.html` | Aktuelle Anlässe als Tabs, zum Beispiel mit Anmeldeformularen |
| `goenner.html` | Gönnerwesen mit Anmeldung und TWINT |
| `galerie.html` | Fotos und Videos, sortiert nach Jahr und Anlass |
| `kontakt.html` | Kontakt |
| `style.css` | Das gesamte Design aller Seiten |
| `script.js` | Schnee, Bild-Lightbox, Tabs, Höhe des Standplans, Gönner-Funktionen |
| `bilder_dokumente/` | Alle Fotos, Videos, Logos, Flyer-Bilder und PDFs (Aufbau siehe unten) |
| `werkzeuge/plan_aktualisieren.py` | Baut einen in Inkscape bearbeiteten Standplan in die Website ein ([Anleitung](#standplan-aktualisieren)) |
| `werkzeuge/bilder_verkleinern.py` | Verkleinert neue Galerie-Fotos und benennt sie einheitlich ([Anleitung](#neuen-anlass-in-der-galerie-hinzufügen)) |
| `favicon.svg` / `favicon.png` | Symbol im Browser-Tab. Muss im Hauptordner bleiben, weil Browser es dort suchen. |
| `CNAME` | Verknüpft die Domain `mueuesmaeucher.ch` mit GitHub Pages. **Nicht löschen.** |

### Ordner `bilder_dokumente/`

```
bilder_dokumente/
├── 2025-weihnachtsmarkt/      ← Galerie: ein Ordner pro Anlass, jahr-anlass
├── 2026-fruehlingsanlass/        darin weihnachtsmarkt-01.jpg, -02.jpg, … (1600 px)
├── 2026-weihnachtsmarkt/         und vorschau/ mit denselben Namen (800 px, für die Kacheln)
├── 2026-dorfmaeuchete/
├── logos/                     ← logo.png (normal), logo-weihnachten.png
├── vorschaubilder/            ← social-media.jpg, social-media-weihnachtsmarkt.jpg
│                                (Vorschau für geteilte Links, 1200 × 630 px)
├── flyer/                     ← seite-1.jpg … seite-4.jpg auf der Startseite
├── dokumente/                 ← abc-weihnachtsmarkt.pdf, speise-und-getraenkekarte.pdf
└── mitglieder/                ← Porträts für „Über uns“, vorname-nachname.jpg (600 × 800 px)
```

**Regeln für Dateinamen:** nur Kleinbuchstaben, Bindestriche statt Leerzeichen, keine Umlaute (`ue` statt `ü`), keine Klammern. Leerzeichen und Umlaute funktionieren zwar meistens, machen aber in Adressen und auf manchen Servern Ärger. Fotos als **JPG**, Logos mit durchsichtigem Hintergrund als **PNG**.

**Bildgrössen:** Fotos höchstens 1600 px an der längeren Seite. Jedes `<img>` bekommt `width` und `height` (die echte Grösse in Pixel) sowie `loading="lazy"`. Dann reserviert der Browser den Platz, bevor das Bild da ist, und lädt Bilder erst, wenn man in ihre Nähe scrollt.

**Vorschaubilder:** In einer `<div class="gallery">` zeigt jede Kachel ein kleines Vorschaubild aus dem Unterordner `vorschau/` (`src`). Das grosse Bild steht in `data-gross` und wird erst geladen, wenn man die Kachel anklickt. So lädt die Galerie etwa dreimal schneller. `bilder_verkleinern.py` erzeugt beides und gibt die fertigen Zeilen aus. Fehlt `data-gross`, zeigt die Lightbox einfach das `src`-Bild.

> **Wichtig:** Alle Pfade im Code sind *relativ*, zum Beispiel `bilder_dokumente/flyer/seite-1.jpg`. Wenn du eine Datei oder einen Ordner umbenennst oder verschiebst, musst du den Pfad überall im Code anpassen. Sonst fehlt das Bild auf der Website. Mit `Ctrl+Shift+F` in VS Code findest du jede Stelle, an der der alte Name noch vorkommt.

---

## Lokal ansehen

Am einfachsten öffnest du `index.html` per Doppelklick im Browser. Fast alles funktioniert so.

Ausnahmen sind das Favicon und die Höhe des eingebetteten Standplans. Wenn du die Seite genau so sehen willst wie online, starte einen lokalen Server (siehe [Lokal testen](#lokal-testen)) oder nimm die VS-Code-Erweiterung **Live Server** (Rechtsklick auf `index.html` → *Open with Live Server*).

---

## Veröffentlichen

Die Website läuft auf **GitHub Pages**. Veröffentlicht wird der Branch `neuer_branch` (Standard-Branch des Repos [heidd1/mueuesmaeucher](https://github.com/heidd1/mueuesmaeucher)). Sobald Änderungen dort landen, ist die Seite nach ein bis zwei Minuten aktualisiert.

```
Änderung machen → lokal prüfen → commit → auf neuer_branch pushen
```

Der Branch `main` ist ein veralteter Stand und wird **nicht** veröffentlicht.

---

## Saisonale Änderungen (Weihnachtsmarkt)

Ein Teil der Website ist nur während der Weihnachtsmarkt-Saison sichtbar. Dazu gehören die Seite `weihnachtsmarkt.html`, der Link dorthin in der Navigation, das Weihnachtslogo und der Schnee.

**Überblick: was saisonal ist und wo es steht**

| Was | Wo | Ein-/Ausschalten |
|---|---|---|
| Link „Weihnachtsmarkt“ in der Navigation und Button auf der Startseite | Klasse `saison-weihnachtsmarkt` in allen Seiten | **Saison-Schalter** oben in `style.css` |
| Weihnachtsmarkt-Seite mit Standplan | `weihnachtsmarkt.html`, `261119_Weihnachtsmarkt_Plan.html` | bleibt online, ist aber nicht mehr verlinkt |
| Weihnachtslogo | `src="bilder_dokumente/logos/logo-weihnachten.png"` im `<header>` jeder Seite | Suchen & Ersetzen mit `bilder_dokumente/logos/logo.png` |
| Schneefall und Schnee-Knopf | `body::before` in `style.css`, `initSnowToggle()` in `script.js` | auskommentieren |
| Weihnachtsmarkt-Text und Flyer auf der Startseite | `index.html`, Abschnitt `<section>` und `homepage-gallery` | Inhalt ersetzen |
| Tab „Weihnachtsmarkt“ | `aktuelles.html` | Tab ersetzen oder auskommentieren |
| Speise- und Getränkekarte, ABC des Markts | `bilder_dokumente/*.pdf` | neue PDFs mit gleichem Namen ablegen |
| Standanmeldung (Formular) | `weihnachtsmarkt.html`, vor dem ABC | Abschnitt einfügen bzw. entfernen |

### Der Saison-Schalter

Ganz oben in `style.css`:

```css
.saison-weihnachtsmarkt {
    /* display: none !important; */
}
```

- **Saison an** (Standard): Die Zeile ist auskommentiert. Alles mit der Klasse `saison-weihnachtsmarkt` ist sichtbar.
- **Saison aus**: Entferne `/*` und `*/`, damit die Zeile aktiv wird. Dann verschwinden *alle* Links zur Weihnachtsmarkt-Seite gleichzeitig.

So funktioniert das: Jeder Link zur Weihnachtsmarkt-Seite trägt die Klasse `saison-weihnachtsmarkt`. Eine einzige CSS-Regel blendet sie alle aus. Darum musst du nicht jede Seite einzeln bearbeiten.

> Der Tab in `aktuelles.html` und der Weihnachtsmarkt-Text auf der Startseite haben diese Klasse **nicht**. Sie musst du von Hand anpassen (siehe unten).

---

### Vor dem Markt: Saison einschalten

Am besten etwa sechs bis acht Wochen vor dem Markt, sobald Datum und Programm feststehen.

#### 1. Saison-Schalter

- [ ] In `style.css` die Zeile `display: none !important;` wieder auskommentieren (siehe oben).

#### 2. Weihnachtsmarkt-Seite (`weihnachtsmarkt.html`)

- [ ] **Im `<head>`** Jahr und Datum anpassen in: `<title>`, `description`, `og:title`, `og:description`.
- [ ] **„Auf einen Blick“** (`<dl class="wm-fakten">`): Datum, Zeit, Ort.
- [ ] **Programm** (`<ol class="wm-programm">`): Uhrzeiten und Programmpunkte. Auch das `datetime`-Attribut anpassen, zum Beispiel `datetime="2027-12-18T11:00"`. Das ist die maschinenlesbare Version der Uhrzeit.
- [ ] **Standanmeldung**, solange sie offen ist: einen Abschnitt mit dem Formular über dem ABC einfügen (Vorlage unter [Anmeldeformulare](#anmeldeformulare)). Sobald die Anmeldung geschlossen ist, den Abschnitt wieder entfernen.
- [ ] **ABC des Markts**: Falls sich etwas geändert hat (Zeiten, Parkplätze, Programm …), das neue PDF als `bilder_dokumente/dokumente/abc-weihnachtsmarkt.pdf` speichern und das alte überschreiben.
- [ ] **Rückblick**: Überschrift „Rückblick JAHR“ und die sechs Bilder auf das Vorjahr umstellen.
- [ ] Überschriften `<h2>` mit dem neuen Jahr.

#### 3. Standplan (`261119_Weihnachtsmarkt_Plan.html`)

- [ ] Plan in Inkscape anpassen und die Standliste im Werkzeug nachführen. Danach das Werkzeug laufen lassen (siehe [Standplan aktualisieren](#standplan-aktualisieren)).
- [ ] Neue **Speise- und Getränkekarte** als `bilder_dokumente/dokumente/speise-und-getraenkekarte.pdf` speichern und die alte Datei überschreiben. Der Pfad steht in der Zeile `const PDF={…}`.
- [ ] Wenn du die Plan-Datei umbenennst, zum Beispiel für ein neues Jahr: in `weihnachtsmarkt.html` **beide** Verweise anpassen, also das `src` des `<iframe>` und den Button „Plan im Vollbild öffnen“.

#### 4. Startseite (`index.html`)

- [ ] Abschnitt „Winznauer Weihnachtsmarkt JAHR“: Datum und Programmliste.
- [ ] Neue Flyer-Bilder als `bilder_dokumente/flyer/seite-1.jpg` bis `seite-4.jpg` speichern (als JPG, höchstens 1600 px hoch). Den `alt`-Text jedes Bildes an den neuen Flyer anpassen: Er beschreibt den Inhalt für Menschen, die das Bild nicht sehen können.

#### 5. Weitere Seiten

- [ ] `aktuelles.html`: Tab „Weihnachtsmarkt JAHR“ aktivieren und aktualisieren.
- [ ] **Weihnachtslogo**: In allen Seiten `src="bilder_dokumente/logos/logo.png"` durch `src="bilder_dokumente/logos/logo-weihnachten.png"` ersetzen (`Ctrl+Shift+H` in VS Code).
- [ ] **Schnee** wieder einschalten, falls er ausgeschaltet war (siehe [Schnee](#schnee)).
- [ ] **Vorschaubild** `bilder_dokumente/vorschaubilder/social-media-weihnachtsmarkt.jpg` (1200 × 630 px, als JPG) mit dem neuen Datum ersetzen.

#### 6. Prüfen

- [ ] Jede Seite lokal öffnen: Ist der Link in der Navigation da? Laden alle Bilder? Öffnen sich die PDFs im Standplan?
- [ ] Die Seite auch auf dem Handy anschauen, nachdem sie veröffentlicht ist.

---

### Nach dem Markt: Saison ausschalten

Am besten in den ersten Tagen nach dem Markt.

- [ ] **Saison-Schalter** in `style.css` umlegen: `display: none !important;` aktivieren.
- [ ] **Startseite** (`index.html`): Den Weihnachtsmarkt-Abschnitt und die Flyer-Galerie durch den nächsten Anlass oder einen Dank und Rückblick ersetzen.
- [ ] **Aktuelles** (`aktuelles.html`): Den Tab „Weihnachtsmarkt“ auskommentieren (`<!-- … -->`) oder durch den nächsten Anlass ersetzen. Genau ein Tab und ein Inhalt brauchen die Klasse `active`.
- [ ] **Standanmeldung** in `weihnachtsmarkt.html` entfernen, falls sie noch drin ist. Die Seite ist zwar nicht mehr verlinkt, aber über Suchmaschinen noch erreichbar.
- [ ] **Logo** zurückstellen: in allen Seiten `src="bilder_dokumente/logos/logo-weihnachten.png"` durch `src="bilder_dokumente/logos/logo.png"` ersetzen.
- [ ] **Schnee** ausschalten, spätestens im Frühling (siehe [Schnee](#schnee)).
- [ ] **Fotos** vom Markt in die Galerie stellen (siehe [Galerie](#neuen-anlass-in-der-galerie-hinzufügen)).

Die Datei `weihnachtsmarkt.html` wird **nicht gelöscht**. Nächstes Jahr passt du nur die Daten an und legst den Schalter wieder zurück.

---

## Häufige Aufgaben

### Schnee

Der Schneefall ist im CSS als animiertes Hintergrundbild umgesetzt (`body::before` in `style.css`). `script.js` fügt oben rechts im Header einen Knopf hinzu, mit dem Besucherinnen und Besucher den Schnee selbst ein- oder ausschalten können. Ihre Wahl wird im Browser gespeichert. Wer in den Systemeinstellungen „Bewegung reduzieren“ aktiviert hat, sieht standardmässig keinen Schnee.

**Ganz ausschalten** (zum Beispiel im Sommer):

1. In `style.css` den Block `body::before { … }` auskommentieren. Dann fällt kein Schnee mehr.
2. In `script.js` die Zeile `initSnowToggle();` auskommentieren (`// initSnowToggle();`). Dann verschwindet auch der Knopf.

Zum Einschalten machst du beides wieder rückgängig.

### Neuen Anlass in der Galerie hinzufügen

1. Fotos in einen neuen Ordner legen, zum Beispiel `bilder_dokumente/2027-weihnachtsmarkt/`. **Kopien** der Fotos verwenden, denn das Werkzeug ersetzt die Dateien. Dann im Terminal:
   ```
   python werkzeuge/bilder_verkleinern.py bilder_dokumente/2027-weihnachtsmarkt weihnachtsmarkt
   ```
   Das verkleinert alle Fotos auf 1600 px, nennt sie `weihnachtsmarkt-01.jpg`, `-02.jpg` usw., legt die Vorschaubilder in `vorschau/` an und gibt fertige `<img>`-Zeilen mit Grösse und `loading="lazy"` aus. Einmalig vorher nötig: `pip install pillow`.
2. In `galerie.html`:
   - **Neues Jahr?** Einen Knopf in `<div class="tabs years">` und einen neuen Block `<div class="year-content" data-year="…">` hinzufügen.
   - **Neuer Anlass in einem bestehenden Jahr?** Im passenden `year-content` einen Knopf in `<div class="tabs events">` und einen Block `<div class="event-content" data-event="…">` mit einer `<div class="gallery">` hinzufügen.
3. **Achtung bei den Nummern:** `data-year-index` am Knopf ist die **Position** des `year-content`-Blocks im HTML, gezählt ab 0 von oben. Das Jahr ist damit nicht gemeint. Gleich verhält es sich mit `data-event-index` und den `event-content`-Blöcken innerhalb eines Jahres.
4. Das Jahr, das beim Öffnen sichtbar sein soll, bekommt am Knopf **und** am `year-content` die Klasse `active`.
   Die Anlässe eines Jahres stehen **chronologisch** (ältester zuerst). Beim Wählen eines Jahres öffnet sich automatisch der neuste, also der letzte Anlass. Neue Anlässe kommen darum immer ans Ende.
5. Jedes Bild braucht einen `alt`-Text, zum Beispiel `alt="Impression vom Weihnachtsmarkt 2026, Bild 3 von 40"`.

Bilder in einer `<div class="gallery">` öffnen sich automatisch gross in der Lightbox. Dafür musst du nichts weiter tun.

### Standplan aktualisieren

Der Standplan (`261119_Weihnachtsmarkt_Plan.html`) enthält den Inkscape-Plan als SVG. Dazu kommen unsichtbare Klickflächen auf jedem Stand und die Standliste mit Namen und Angeboten. Das alles von Hand anzupassen wäre mühsam und fehleranfällig. Darum gibt es das Werkzeug `werkzeuge/plan_aktualisieren.py`.

**Voraussetzung:** [Python](https://www.python.org/downloads/) ist installiert. Mit `python --version` im Terminal kannst du das prüfen.

**Ablauf:**

1. **Plan in Inkscape bearbeiten** und als SVG speichern (*Datei → Speichern unter → Inkscape-SVG*). Dabei gilt:
   - Für ein neues Standfeld kopierst du ein bestehendes Feld (`Ctrl+D`) und änderst nur die Nummer. So hat das Feld den richtigen Aufbau.
   - Jedes Standfeld ist ein grünes Rechteck mit seiner Nummer. Steht eine Nummer im Feld, gehört das ganze Feld zu diesem Stand. Im Doppelfeld mit zwei Nummern gehört die linke Hälfte dem linken Stand, die rechte dem rechten.
   - Felder darfst du frei verschieben, drehen und gruppieren. Die Klickflächen auf der Website folgen dem Rechteck.
   - Die Legende «Stände» darfst du für den Druck im SVG lassen. Das Werkzeug entfernt sie auf der Website, weil dort rechts eine klickbare Liste steht.
2. **Standliste nachführen:** Öffne `werkzeuge/plan_aktualisieren.py` und passe ganz oben die Liste `STAENDE` an, einen Eintrag pro Stand:
   ```python
   (26, 'Einzelstand', 'Are you Nuts?',
    'Gebrannte Mandeln und Cashews'),
   ```
   Das sind Nummer, Grösse, Name und Angebot. Die Nummer muss gleich sein wie im Plan. Das Angebot am Festzelt steht direkt darunter in der Liste `FESTZELT`.
3. **Werkzeug laufen lassen** (im Terminal von VS Code, im Projektordner):
   ```
   python werkzeuge/plan_aktualisieren.py "C:\Pfad\zum\Plan.svg"
   ```
   Wenn alles passt, erscheint `Fertig: 26 Stände und das Festzelt … eingebaut.`
4. **Prüfen:** Öffne den Plan im Browser und klicke ein paar Stände an. Sind Name und Angebot richtig? Leuchtet das richtige Feld orange?

**Fehlermeldungen** sagen, was nicht stimmt. Zum Beispiel:
- `Diese Stände haben kein Feld im Plan: [29]`: In `STAENDE` steht ein Stand, dessen Nummer im Plan fehlt.
- `Im Plan steht Stand 29, aber in STAENDE fehlt er.`: Umgekehrt steht die Nummer im Plan, aber nicht in der Liste.

Bei einem Fehler wird die Plan-Seite **nicht** verändert. Läuft das Werkzeug zweimal mit demselben SVG, kommt dasselbe Ergebnis heraus. Du kannst es also gefahrlos wiederholen.

> Das Werkzeug ändert nur das SVG und die Standliste. Design, Schriften, Klick-Logik und die Links zu den PDFs bleiben, wie sie sind.

### Mitglieder-Fotos

Kommen als JPG in den Ordner `bilder_dokumente/mitglieder/`, zugeschnitten auf Hochformat 3:4 und verkleinert auf **600 × 800 px** (je etwa 75 KB). Der Dateiname muss genau dem Namen in `ueber-uns.html` entsprechen, zum Beispiel `daniel-heid.jpg`. Fehlt ein Foto, zeigt die Seite stattdessen die Initialen.

Ein neues Mitglied bekommt in `ueber-uns.html` eine Kopie eines bestehenden `<figure class="mitglied">`-Blocks mit angepasstem Namen, Initialen und Dateinamen.

### Anmeldeformulare

Formulare (Microsoft Forms oder Google Forms) werden mit einem `<iframe>` eingebettet. Im Formular-Werkzeug findest du unter „Teilen → Einbetten“ den Link. Davon kommt nur die Adresse in `src="…"`.

Vorlage für die Standanmeldung in `weihnachtsmarkt.html`. Sie kommt direkt nach dem Standplan, vor den Abschnitt «ABC». Die Klasse `wm-formular` sorgt in `style.css` für die passende Grösse.

```html
<section>
	<h3>Stand anmelden</h3>
	<p>Du möchtest selbst einen Stand betreiben? Melde dich hier an.</p>
	<iframe
		class="wm-formular"
		title="Anmeldeformular für einen Stand am Weihnachtsmarkt JAHR"
		src="HIER-DEN-FORMULAR-LINK-EINFÜGEN"
		loading="lazy"
		allowfullscreen></iframe>
</section>
```

Danach die Seitenbeschreibung im `<head>` (`description`, `og:description`) wieder um die Anmeldung ergänzen.

### Downloads (PDF)

Ein Download-Button ist ein normaler Link mit dem Attribut `download`:

```html
<a class="wm-button" href="bilder_dokumente/dokumente/abc-weihnachtsmarkt.pdf" download="ABC_Winznauer_Weihnachtsmarkt.pdf">ABC herunterladen (PDF)</a>
```

- `href` ist der Pfad zur Datei auf der Website.
- `download` sorgt dafür, dass der Browser die Datei **speichert**, statt sie im Tab zu öffnen. Der Wert ist der Dateiname, den die Besucherin oder der Besucher dann auf dem eigenen Gerät sieht.
- Auf manchen Handys (vor allem iPhone) öffnet sich das PDF trotzdem zuerst in der Vorschau. Von dort lässt es sich teilen oder speichern.

---

## Jahreswechsel

Die Jahreszahl im Footer (`© …`) musst du **nicht** mehr ändern: `script.js` (`setFooterYear()`) setzt beim Laden jeder Seite das aktuelle Jahr ein. Die Zahl in `<span class="jahr">` im HTML ist nur der Ersatz, falls JavaScript nicht läuft. Du kannst sie gelegentlich nachführen, nötig ist das nicht.

- [ ] In `galerie.html` ein neues Jahr anlegen, sobald es die ersten Fotos gibt (siehe [Galerie](#neuen-anlass-in-der-galerie-hinzufügen)).
