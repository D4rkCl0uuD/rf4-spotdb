"""Lokaler Server (nur 127.0.0.1) zwischen Web-Oberfläche und SQLite-Datenbank.

Es gibt keine Verbindung ins Internet: der Server ist nur auf diesem PC erreichbar.
"""
import base64
import binascii
import json
import os
import re
import threading
import uuid
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

from db import SPALTEN, SpotDB
from fischarten import FISCHARTEN
from turnier_fische import GEWAESSER_FISCHE

BILD_FELDER = ["bild_trophaee", "bild_montage", "bild_kescher"]
BILD_NAME = re.compile(r"^[0-9a-f]{32}\.(png|jpg|jpeg|gif|bmp|webp)$")
BILD_TYPEN = {
    "image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif",
    "image/bmp": ".bmp", "image/webp": ".webp",
}
TROPHAEE_WERTE = ["Trophäe", "Seltene Trophäe"]
# Adresse in der API -> Tabelle in der Datenbank
BEREICHE = {"spots": "spots", "farmspots": "farm_spots"}
MAX_SILBER = 10**12
MAX_DAUER_MIN = 24 * 60 * 7
MAX_ANFRAGE = 150 * 1024 * 1024  # 3 Bilder als Base64 passen sicher hinein
MAX_TEXT = 500
MAX_NOTIZEN = 20000

STATISCH = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/index.html": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "application/javascript; charset=utf-8"),
    "/logo.png": ("logo.png", "image/png"),
    "/turnier.js": ("turnier.js", "application/javascript; charset=utf-8"),
    "/exceljs.min.js": ("exceljs.min.js", "application/javascript; charset=utf-8"),
}
TURNIER_NAME = re.compile(r"[^\w\s\-.]", re.UNICODE)
MAX_EXCEL = 50 * 1024 * 1024
BILD_MIME = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
             ".gif": "image/gif", ".bmp": "image/bmp", ".webp": "image/webp"}


class Fehler(Exception):
    """Fehler mit verständlicher Meldung für die Oberfläche."""

    def __init__(self, meldung, status=400):
        super().__init__(meldung)
        self.status = status


class SpotDienst:
    """Geschäftslogik: prüft Eingaben, speichert Bilder, spricht mit der DB."""

    def __init__(self, data_dir: Path, gewaesser: list):
        self.data_dir = data_dir
        self.img_dir = data_dir / "bilder"
        self.img_dir.mkdir(parents=True, exist_ok=True)
        self.einstellungen_datei = data_dir / "einstellungen.json"
        self.turnier_dir = data_dir / "turniere"
        self.gewaesser = gewaesser
        self.db = SpotDB(data_dir / "spots.db")
        self.lock = threading.Lock()

    # ---------- Lesen ----------
    def meta(self):
        with self.lock:
            eigene = [g for g in self.db.alle_gewaesser() if g not in self.gewaesser]
            # Ältere Einträge mit anderer Schreibweise: nur zum Filtern anbieten
            alt_fische = [f for f in self.db.alle_fischarten() if f not in FISCHARTEN]
        return {"gewaesser": self.gewaesser + sorted(eigene), "trophaeen": TROPHAEE_WERTE,
                "fischarten": FISCHARTEN, "fischarten_alt": alt_fische,
                "gewaesser_fische": GEWAESSER_FISCHE}

    def liste(self, filter_, tabelle="spots"):
        with self.lock:
            zeilen = self.db.suchen(filter_.get("text", "").strip(),
                                    filter_.get("gewaesser", "").strip(),
                                    filter_.get("fischart", "").strip(),
                                    filter_.get("trophaee", "").strip(),
                                    tabelle)
            grenzen = self._farbgrenzen() if tabelle == "farm_spots" else None
        spots = [dict(z) for z in zeilen]
        if grenzen:
            for s in spots:
                s["stufe"] = self._stufe(s["silber_h"], grenzen)
        return spots

    def holen(self, spot_id, tabelle="spots"):
        with self.lock:
            spot = self.db.holen(spot_id, tabelle)
            grenzen = self._farbgrenzen() if tabelle == "farm_spots" else None
        if not spot:
            raise Fehler("Spot nicht gefunden.", 404)
        spot = dict(spot)
        if grenzen:
            spot["stufe"] = self._stufe(spot["silber_h"], grenzen)
        return spot

    # ---------- Farbskala Silber/h (relativ zu allen eigenen Farm Spots) ----------
    def _farbgrenzen(self):
        """Alle Silber/h-Werte, absteigend sortiert (Grundlage für die Ränge)."""
        werte = sorted(self.db.silber_h_werte(), reverse=True)
        return werte or None

    @staticmethod
    def _stufe(wert, werte):
        """Bestes Drittel grün, mittleres gelb, schwächstes rot.
        Gleiche Werte bekommen den Durchschnittsrang, damit sie gleich gefärbt sind."""
        besser = sum(1 for w in werte if w > wert)
        gleich = sum(1 for w in werte if w == wert)
        anteil = (besser + (gleich - 1) / 2) / len(werte)
        return "gruen" if anteil < 1 / 3 else "gelb" if anteil < 2 / 3 else "rot"

    # ---------- Schreiben ----------
    def speichern(self, daten, spot_id=None, tabelle="spots"):
        alt = self.holen(spot_id, tabelle) if spot_id else None
        sauber = self._pruefen(daten)
        if tabelle == "farm_spots":
            sauber.update(self._farm_pruefen(daten))
        fisch = sauber.get("fischart")
        # Nur Fischarten aus der Liste – ein bestehender Spot darf seine alte Schreibweise behalten
        if fisch and fisch not in FISCHARTEN and not (alt and alt["fischart"] == fisch):
            raise Fehler(f"Unbekannte Fischart: {fisch}. Bitte aus der Liste wählen.")

        # Bilder: vorhandenen Namen behalten, None = entfernt, data:-URL = neues Bild
        neu_geschrieben, zu_loeschen = [], []
        try:
            for feld in BILD_FELDER:
                wert = daten.get(feld)
                alter_name = alt[feld] if alt else None
                if isinstance(wert, str) and wert.startswith("data:"):
                    name = self._bild_schreiben(wert)
                    neu_geschrieben.append(name)
                    sauber[feld] = name
                    if alter_name:
                        zu_loeschen.append(alter_name)
                elif wert and wert == alter_name:
                    sauber[feld] = alter_name
                else:  # entfernt oder nie vorhanden
                    sauber[feld] = None
                    if alter_name:
                        zu_loeschen.append(alter_name)

            with self.lock:
                if spot_id:
                    self.db.aktualisieren(spot_id, sauber, tabelle)
                else:
                    spot_id = self.db.einfuegen(sauber, tabelle)
        except Exception:
            for name in neu_geschrieben:  # nichts Halbes zurücklassen
                (self.img_dir / name).unlink(missing_ok=True)
            raise

        for name in zu_loeschen:
            self._bild_loeschen(name)
        return self.holen(spot_id, tabelle)

    def loeschen(self, spot_id, tabelle="spots"):
        spot = self.holen(spot_id, tabelle)
        with self.lock:
            self.db.loeschen(spot_id, tabelle)
        for feld in BILD_FELDER:
            if spot[feld]:
                self._bild_loeschen(spot[feld])

    # ---------- Einstellungen der Oberfläche (z. B. Ansicht) ----------
    def einstellungen(self):
        try:
            return json.loads(self.einstellungen_datei.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return {}

    def einstellungen_speichern(self, neu):
        if not isinstance(neu, dict):
            raise Fehler("Ungültige Einstellungen.")
        werte = self.einstellungen()
        werte.update({k: v for k, v in neu.items() if isinstance(v, (str, int, bool))})
        self.einstellungen_datei.write_text(json.dumps(werte, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
        return werte

    # ---------- Turnier-Tabellen ----------
    def turnier_speichern(self, daten):
        """Speichert eine in der Oberfläche erzeugte Excel-Datei in daten/turniere/ und öffnet sie."""
        if not isinstance(daten, dict) or not isinstance(daten.get("daten"), str):
            raise Fehler("Ungültige Anfrage.")
        try:
            inhalt = base64.b64decode(daten["daten"], validate=True)
        except (binascii.Error, ValueError):
            raise Fehler("Die Excel-Datei ist beschädigt.")
        if not inhalt.startswith(b"PK") or len(inhalt) > MAX_EXCEL:
            raise Fehler("Die Excel-Datei ist ungültig.")
        name = TURNIER_NAME.sub("", str(daten.get("dateiname") or "")).strip().strip(".")
        name = re.sub(r"\s+", " ", name)[:120] or "Turnier"
        if name.lower().endswith(".xlsx"):
            name = name[:-5]
        self.turnier_dir.mkdir(parents=True, exist_ok=True)
        ziel, nr = self.turnier_dir / f"{name}.xlsx", 2
        while ziel.exists():  # nie eine (vielleicht gerade geöffnete) Datei überschreiben
            ziel, nr = self.turnier_dir / f"{name}_{nr}.xlsx", nr + 1
        ziel.write_bytes(inhalt)
        geoeffnet = self._oeffnen(ziel) if daten.get("oeffnen", True) else False
        return {"name": ziel.name, "pfad": str(ziel), "geoeffnet": geoeffnet}

    def turnier_ordner(self):
        self.turnier_dir.mkdir(parents=True, exist_ok=True)
        return {"pfad": str(self.turnier_dir), "geoeffnet": self._oeffnen(self.turnier_dir)}

    def turnier_liste(self):
        """Alle erstellten Turnier-Tabellen, neueste zuerst."""
        try:
            dateien = [d for d in self.turnier_dir.glob("*.xlsx") if d.is_file()]
        except OSError:
            return []
        dateien.sort(key=lambda d: d.stat().st_mtime, reverse=True)
        return [{"name": d.name, "bytes": d.stat().st_size,
                 "geaendert": datetime.fromtimestamp(d.stat().st_mtime).strftime("%Y-%m-%d %H:%M")}
                for d in dateien]

    def _turnier_pfad(self, name):
        name = str(name or "")
        if not name.lower().endswith(".xlsx") or "/" in name or "\\" in name or name.startswith("."):
            raise Fehler("Ungültiger Dateiname.")
        pfad = self.turnier_dir / name
        if pfad.resolve().parent != self.turnier_dir.resolve() or not pfad.is_file():
            raise Fehler("Die Tabelle wurde nicht gefunden. Wurde sie gelöscht oder umbenannt?", 404)
        return pfad

    def turnier_datei(self, name):
        return self._turnier_pfad(name).read_bytes()

    def turnier_loeschen(self, name):
        pfad = self._turnier_pfad(name)
        try:
            pfad.unlink()
        except PermissionError:
            raise Fehler("Die Tabelle ist noch in Excel geöffnet. Bitte Excel schließen und nochmal versuchen.", 409)
        return {"ok": True, "name": pfad.name}

    def turnier_oeffnen(self, daten):
        pfad = self._turnier_pfad((daten or {}).get("name"))
        return {"pfad": str(pfad), "geoeffnet": self._oeffnen(pfad)}

    def turnier_anzahl(self):
        try:
            return len(list(self.turnier_dir.glob("*.xlsx")))
        except OSError:
            return 0

    @staticmethod
    def _oeffnen(pfad: Path):
        """Öffnet Datei/Ordner mit dem Standardprogramm (nur Windows)."""
        if not hasattr(os, "startfile"):
            return False
        try:
            os.startfile(str(pfad))
            return True
        except OSError:
            return False

    # ---------- Hilfen ----------
    def _pruefen(self, daten):
        if not isinstance(daten, dict):
            raise Fehler("Ungültige Daten.")
        sauber = {}
        for spalte in SPALTEN:
            if spalte in BILD_FELDER:
                continue
            wert = daten.get(spalte)
            if wert is None:
                sauber[spalte] = None
                continue
            if not isinstance(wert, str):
                wert = str(wert)
            wert = wert.strip()
            grenze = MAX_NOTIZEN if spalte == "notizen" else MAX_TEXT
            if len(wert) > grenze:
                raise Fehler(f"Das Feld '{spalte}' ist zu lang.")
            sauber[spalte] = wert or None

        if not sauber.get("gewaesser"):
            raise Fehler("Bitte ein Gewässer angeben.")
        if not re.fullmatch(r"\d{4}", sauber.get("port") or ""):
            raise Fehler("Der Port muss genau 4 Ziffern haben.")
        if sauber.get("datum"):
            try:
                datetime.strptime(sauber["datum"], "%Y-%m-%d")
            except ValueError:
                raise Fehler("Ungültiges Datum.")
        if sauber.get("trophaee") not in (None, *TROPHAEE_WERTE):
            raise Fehler("Ungültige Trophäen-Auswahl.")
        return sauber

    @staticmethod
    def _farm_pruefen(daten):
        """Silber (ganze Zahl) und Dauer in Minuten prüfen."""
        silber, dauer = daten.get("silber"), daten.get("dauer_min")
        if isinstance(silber, bool) or not isinstance(silber, int) or not 0 <= silber <= MAX_SILBER:
            raise Fehler("Bitte das verdiente Silber als ganze Zahl angeben.")
        if isinstance(dauer, bool) or not isinstance(dauer, int) or not 0 < dauer <= MAX_DAUER_MIN:
            raise Fehler("Bitte eine Dauer größer als 0:00 angeben (Stunden:Minuten).")
        return {"silber": silber, "dauer_min": dauer}

    def _bild_schreiben(self, data_url):
        kopf, _, inhalt = data_url.partition(",")
        mime = kopf[5:].split(";")[0].lower()
        if mime not in BILD_TYPEN or ";base64" not in kopf:
            raise Fehler("Nur Bilder (PNG, JPG, GIF, BMP, WebP) sind erlaubt.")
        try:
            roh = base64.b64decode(inhalt, validate=True)
        except (binascii.Error, ValueError):
            raise Fehler("Bild konnte nicht gelesen werden.")
        name = f"{uuid.uuid4().hex}{BILD_TYPEN[mime]}"
        (self.img_dir / name).write_bytes(roh)
        return name

    def _bild_loeschen(self, name):
        if BILD_NAME.match(name or ""):
            (self.img_dir / name).unlink(missing_ok=True)


def handler_fuer(dienst: SpotDienst, web_dir: Path):
    class Handler(BaseHTTPRequestHandler):
        server_version = "RF4SpotDB"

        def log_message(self, *args):  # Konsole ruhig halten
            pass

        # ---------- Antworten ----------
        def _senden(self, status, inhalt: bytes, typ, cache=False):
            self.send_response(status)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(inhalt)))
            self.send_header("Cache-Control", "max-age=31536000, immutable" if cache else "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.end_headers()
            self.wfile.write(inhalt)

        def _json(self, status, daten):
            self._senden(status, json.dumps(daten, ensure_ascii=False).encode("utf-8"),
                         "application/json; charset=utf-8")

        def _body(self):
            laenge = int(self.headers.get("Content-Length") or 0)
            if laenge > MAX_ANFRAGE:
                raise Fehler("Die Bilder sind zu groß.", 413)
            try:
                return json.loads(self.rfile.read(laenge) or b"{}")
            except ValueError:
                raise Fehler("Ungültige Anfrage.")

        def _api(self, methode):
            # Eigener Header: fremde Webseiten im Browser dürfen die API so nicht benutzen
            if self.headers.get("X-RF4") != "1":
                raise Fehler("Nicht erlaubt.", 403)
            pfad = urlparse(self.path)
            teile = [t for t in pfad.path.split("/") if t][1:]  # ohne 'api'

            if teile == ["meta"] and methode == "GET":
                return self._json(200, dienst.meta())
            if teile == ["einstellungen"]:
                if methode == "GET":
                    return self._json(200, dienst.einstellungen())
                if methode == "PUT":
                    return self._json(200, dienst.einstellungen_speichern(self._body()))
            if teile == ["turnier", "export"] and methode == "POST":
                return self._json(201, dienst.turnier_speichern(self._body()))
            if teile == ["turnier", "ordner"] and methode == "POST":
                return self._json(200, dienst.turnier_ordner())
            if teile == ["turnier", "dateien"] and methode == "GET":
                return self._json(200, dienst.turnier_liste())
            if teile == ["turnier", "datei"] and methode == "GET":
                name = parse_qs(pfad.query).get("name", [""])[0]
                return self._senden(200, dienst.turnier_datei(name),
                                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
            if teile == ["turnier", "datei"] and methode == "DELETE":
                name = parse_qs(pfad.query).get("name", [""])[0]
                return self._json(200, dienst.turnier_loeschen(name))
            if teile == ["turnier", "oeffnen"] and methode == "POST":
                return self._json(200, dienst.turnier_oeffnen(self._body()))
            if teile == ["turnier"] and methode == "GET":
                return self._json(200, {"anzahl": dienst.turnier_anzahl()})
            tabelle = BEREICHE.get(teile[0]) if teile else None
            if tabelle and len(teile) == 1:
                if methode == "GET":
                    q = {k: v[0] for k, v in parse_qs(pfad.query).items()}
                    return self._json(200, dienst.liste(q, tabelle))
                if methode == "POST":
                    return self._json(201, dienst.speichern(self._body(), None, tabelle))
            if tabelle and len(teile) == 2 and teile[1].isdigit():
                spot_id = int(teile[1])
                if methode == "GET":
                    return self._json(200, dienst.holen(spot_id, tabelle))
                if methode == "PUT":
                    return self._json(200, dienst.speichern(self._body(), spot_id, tabelle))
                if methode == "DELETE":
                    dienst.loeschen(spot_id, tabelle)
                    return self._json(200, {"ok": True})
            raise Fehler("Unbekannte Anfrage.", 404)

        def _anfrage(self, methode):
            try:
                pfad = urlparse(self.path).path
                if pfad.startswith("/api/"):
                    return self._api(methode)
                if methode != "GET":
                    raise Fehler("Nicht erlaubt.", 405)
                if pfad.startswith("/bilder/"):
                    name = unquote(pfad[len("/bilder/"):])
                    datei = dienst.img_dir / name
                    if not BILD_NAME.match(name) or not datei.is_file():
                        raise Fehler("Bild nicht gefunden.", 404)
                    return self._senden(200, datei.read_bytes(),
                                        BILD_MIME[datei.suffix.lower()], cache=True)
                if pfad in STATISCH:
                    datei, typ = STATISCH[pfad]
                    return self._senden(200, (web_dir / datei).read_bytes(), typ)
                raise Fehler("Nicht gefunden.", 404)
            except ConnectionError:  # Fenster hat die Anfrage abgebrochen – egal
                return
            except Fehler as f:
                self._antwort_versuchen(f.status, str(f))
            except Exception as e:  # unerwartet: Meldung trotzdem anzeigen
                self._antwort_versuchen(500, f"Interner Fehler: {e}")

        def _antwort_versuchen(self, status, meldung):
            try:
                self._json(status, {"fehler": meldung})
            except ConnectionError:
                pass

        def do_GET(self):
            self._anfrage("GET")

        def do_POST(self):
            self._anfrage("POST")

        def do_PUT(self):
            self._anfrage("PUT")

        def do_DELETE(self):
            self._anfrage("DELETE")

    return Handler


def starte_server(data_dir: Path, web_dir: Path, gewaesser: list):
    """Startet den Server auf einem freien Port und gibt (server, url) zurück."""
    dienst = SpotDienst(data_dir, gewaesser)
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler_fuer(dienst, web_dir))
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://127.0.0.1:{server.server_address[1]}/"
