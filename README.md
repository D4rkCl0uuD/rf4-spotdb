# RF4 Spot-Datenbank

Lokale App zum Speichern und Wiederfinden von Spots in Russian Fishing 4.
Python verwaltet im Hintergrund die SQLite-Datenbank und die Screenshots, die Oberfläche ist HTML/CSS/JavaScript und läuft in einem eigenen Fenster.
Alles läuft offline: Der kleine Server ist nur auf diesem PC erreichbar (127.0.0.1).

## Download für Windows (ohne Python)
1. Unter **[Releases](https://github.com/D4rkCl0uuD/rf4-spotdb/releases/latest)** die Datei `RF4SpotDB-Windows.zip` herunterladen.
2. ZIP entpacken (Rechtsklick → *Alle extrahieren*), z. B. auf den Desktop.
3. Im Ordner `RF4SpotDB` die **`RF4SpotDB.exe`** starten. Der erste Start dauert ein paar Sekunden.

Deine Spots werden im Ordner `daten` neben der `.exe` gespeichert. Den Ordner beim Update auf eine neue Version einfach in den neuen Ordner kopieren.

> Windows zeigt beim ersten Start evtl. „Der Computer wurde durch Windows geschützt“. Dann auf **Weitere Informationen → Trotzdem ausführen** klicken. Die App ist nicht signiert, deshalb kommt diese Meldung.
>
> Benötigt die WebView2-Laufzeit von Microsoft. Die ist bei Windows 10/11 normalerweise schon installiert.

## Aus dem Quellcode starten
- Python 3.8 oder neuer
- `pip install -r requirements.txt` (installiert pywebview für das eigene App-Fenster;
  ohne pywebview öffnet sich die App automatisch im Standard-Browser)
- Windows: Doppelklick auf `start.bat`
  (nutzt automatisch die PyCharm-Umgebung `..\.venv`, falls vorhanden)
- oder im Ordner: `python main.py`

Die alte Tkinter-Oberfläche gibt es weiterhin als `main_tkinter.py`. Sie nutzt dieselbe Datenbank.

## Dateien
- `main.py` – Start, öffnet das Fenster
- `server.py` – lokale Schnittstelle zwischen Oberfläche und Datenbank
- `db.py` – Datenbank (SQLite)
- `fischarten.py` – alle 252 Fischarten aus dem Spiel (bei Spiel-Updates hier ergänzen)
- `turnier_fische.py` – welche Fische es an welchem Gewässer gibt (für die Turnier-Tabelle)
- `web/` – Oberfläche (`index.html`, `style.css`, `app.js`, `turnier.js`, `exceljs.min.js` für die Excel-Dateien)

## Daten
- `daten/spots.db` – die Datenbank
- `daten/bilder/` – Kopien der Screenshots (Trophäe, Montage, Kescher)
- `daten/einstellungen.json` – z. B. ob Karten- oder Tabellenansicht und die letzten Turnier-Einstellungen
- `daten/turniere/` – erstellte Turnier-Tabellen (.xlsx)

Zum Sichern einfach den ganzen Ordner `daten/` kopieren.
Ältere Datenbanken werden beim Start automatisch auf den neuen Stand gebracht. Vorher legt die App eine Sicherung `spots_backup_<Datum>_<Uhrzeit>.db` an.

## Felder
Gewässer (Pflicht, Auswahlliste + eigene Eingabe), Port (Pflicht, genau 4 Ziffern), Koordinaten, Datum (bei neuen Spots heute vorausgefüllt), Tageszeit, Fischart (Auswahl aus der Liste), Gewicht, Trophäe (Keine / Trophäe / Seltene Trophäe), Köder/Futter, Dip, Montage, Tiefe, Clip/Wurfweite, Notizen, Screenshots von Trophäe, Montage und Kescher.

## Bedienung
- **Karten / Tabelle** oben rechts umschalten. Die Wahl wird gespeichert.
- In der Tabelle sortiert ein Klick auf eine Spaltenüberschrift.
- Spot anklicken öffnet den Editor rechts.
- **Fischart**: Feld anklicken, die Liste klappt auf. Beim Tippen wird gefiltert (z. B. „spieg“ zeigt alle Spiegelkarpfen). Mit ↑/↓ und Enter wählen. Es sind nur Fischarten aus der Liste erlaubt. Ältere Einträge mit anderer Schreibweise bleiben erhalten.
- Der **Fischart-Filter** oben funktioniert genauso, das × entfernt ihn wieder.
- **Screenshots hinzufügen**: über den **+**-Knopf, durch Hineinziehen oder Feld anklicken und **Strg+V** (Screenshot direkt aus der Zwischenablage).
- **Klick auf einen Screenshot** öffnet ihn im Vollbild (Esc oder Klick schließt). Das kleine **+** am Bild ersetzt ihn, der Papierkorb entfernt ihn.
- Trophäen sind farbig wie im Spiel: Gelb = Trophäe, Blau = Seltene Trophäe.
- Tastenkürzel: **Strg+N** neuer Spot, **Strg+S** speichern, **Strg+F** suchen, **Esc** schließen.

Die Gewässerliste steht oben in `main.py` (`GEWAESSER`) und kann dort angepasst werden.

## Startseite und Farm Spots
Die App startet auf der **Startseite** mit den Kacheln **Trophy Spots** (deine normalen Spots), **Farm Spots**, **Turnier-Tabelle** und **Fähigkeiten skillen**. Die Kacheln zeigen eine kurze Übersicht, z. B. deinen besten Farm Spot. Zurück zur Startseite geht es mit dem Knopf **Startseite** oben links, einem Klick auf das Logo oder **Alt+Pos1**.

Farm Spots haben dieselben Felder wie Trophy Spots, dazu:
- **Verdientes Silber** (Pflicht), z. B. `450.000`, `450000` oder `450k`
- **Dauer** (Pflicht) als Stunden:Minuten, z. B. `1:30`

Die App rechnet daraus **Silber pro Stunde** aus. Die Liste ist nach Silber/h sortiert, der beste Spot steht oben. Die Farbe vergleicht jeden Farm Spot mit deinen anderen: grün = bestes Drittel, gelb = mittleres Drittel, rot = schwächstes Drittel.
Farm Spots liegen in derselben Datenbank (`daten/spots.db`, Tabelle `farm_spots`).

## Turnier-Tabelle
Die dritte Kachel auf der Startseite erstellt eine Excel-Tabelle für Team-Turniere:
1. Turniername, Team, Datum und Leerzeilen pro Fisch eintragen
2. Gewässer wählen und die Zielfische anhaken. Ist für ein Gewässer noch nichts hinterlegt, Zielfische über „Zielfisch hinzufügen“ aus der Fischliste wählen.
3. **Excel-Tabelle erstellen** (oder **Strg+S**): Die Datei wird in `daten/turniere/` gespeichert und direkt in Excel geöffnet. Eine vorhandene Datei wird nie überschrieben, es kommt dann `_2`, `_3` usw. an den Namen.

In der Excel-Datei:
- Spalten: Fisch, Gewicht (kg), Trophäe, Supertrophäe, Koordinaten, Köder, Notizen
- Trophäe/Supertrophäe per Auswahlliste mit ✓ ankreuzen, die Zelle färbt sich dann gelb bzw. blau
- Oben stehen Gesamtgewicht, Anzahl Fische, Trophäen und Supertrophäen als Formeln
- Kopfzeile bleibt beim Scrollen stehen, Filter sind eingeschaltet

**Erstellte Tabellen ansehen:** Oben im Bereich Turnier-Tabelle gibt es den Reiter **Erstellte Tabellen**. Links stehen alle Dateien aus `daten/turniere/` (neueste zuerst, mit Suche), rechts der Inhalt der gewählten Tabelle mit Gesamtgewicht, Anzahl Fische, Trophäen und Supertrophäen. Auch Änderungen, die du in Excel gespeichert hast, werden angezeigt. „Nur Zeilen mit Gewicht“ blendet leere Zeilen aus, **In Excel öffnen** öffnet die Datei zum Bearbeiten. **Löschen** (oder **Entf** in der Liste) löscht die gewählte Tabelle nach einer Rückfrage endgültig. Ist sie noch in Excel geöffnet, erst Excel schließen.

Die Fische pro Gewässer stehen in `turnier_fische.py` (Namen genau wie in `fischarten.py`). Alle 18 Gewässer sind eingetragen (Stand 09.12.2026). Beim Wählen eines Gewässers sind dann nur dessen Fische zum Anhaken da, weitere Fische lassen sich trotzdem über „Zielfisch hinzufügen“ ergänzen.

## Bedienung
- **Karten / Tabelle** oben rechts umschalten. Die Wahl wird gespeichert.
- In der Tabelle sortiert ein Klick auf eine Spaltenüberschrift.
- Spot anklicken öffnet den Editor rechts.
- **Fischart**: Feld anklicken, die Liste klappt auf. Beim Tippen wird gefiltert (z. B. „spieg“ zeigt alle Spiegelkarpfen). Mit ↑/↓ und Enter wählen. Es sind nur Fischarten aus der Liste erlaubt. Ältere Einträge mit anderer Schreibweise bleiben erhalten.
- Der **Fischart-Filter** oben funktioniert genauso, das × entfernt ihn wieder.
- **Screenshots hinzufügen**: über den **+**-Knopf, durch Hineinziehen oder Feld anklicken und **Strg+V** (Screenshot direkt aus der Zwischenablage).
- **Klick auf einen Screenshot** öffnet ihn im Vollbild (Esc oder Klick schließt). Das kleine **+** am Bild ersetzt ihn, der Papierkorb entfernt ihn.
- Trophäen sind farbig wie im Spiel: Gelb = Trophäe, Blau = Seltene Trophäe.
- Tastenkürzel: **Strg+N** neuer Spot, **Strg+S** speichern, **Strg+F** suchen, **Esc** schließen.

Die Gewässerliste steht oben in `main.py` (`GEWAESSER`) und kann dort angepasst werden.

## Fähigkeiten skillen
Die vierte Kachel auf der Startseite zeigt, welche Gegenstände man zum Leveln der Fähigkeiten herstellt: **Köderbeschaffung**, **Angelfutterzubereitung**, **Kunstköder-Herstellung** und **Kochkunst**. Jede Fähigkeit hat eine Tabelle mit den Levelstufen (Fortschritt in % → was man herstellen soll). Die Daten stehen in `web/app.js` in der Liste `FAEHIGKEITEN` und können dort ergänzt werden.

