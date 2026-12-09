"""Datenbank-Schicht (SQLite) für die RF4 Spot-Datenbank."""
import shutil
import sqlite3
from datetime import datetime
from pathlib import Path

# Alle Spalten, die ein Spot hat (außer id und Zeitstempeln)
SPALTEN = [
    "gewaesser", "koordinaten", "port", "datum",
    "fischart", "gewicht", "trophaee",
    "koeder", "dip", "montage", "tiefe", "clip",
    "tageszeit", "notizen",
    "bild_trophaee", "bild_montage", "bild_kescher",
]

# Spalten, die in älteren Versionen fehlen und nachgerüstet werden
NEUE_SPALTEN = {"datum": "TEXT", "bild_kescher": "TEXT", "trophaee": "TEXT", "dip": "TEXT"}
# Spalten, die nicht mehr gebraucht werden
ALTE_SPALTEN = ["bewertung"]

# Farm Spots: alle Spalten eines normalen Spots + verdientes Silber und Dauer
FARM_SPALTEN = SPALTEN + ["silber", "dauer_min"]
TABELLEN = {"spots": SPALTEN, "farm_spots": FARM_SPALTEN}
# Silber pro Stunde wird beim Lesen berechnet (kein gespeicherter Wert, der veralten kann)
SILBER_H = "CAST(ROUND(silber * 60.0 / dauer_min) AS INTEGER)"


class SpotDB:
    def __init__(self, pfad: Path):
        self.pfad = Path(pfad)
        # check_same_thread=False: der lokale Server greift aus mehreren Threads zu (mit Lock)
        self.conn = sqlite3.connect(str(self.pfad), check_same_thread=False)
        self.conn.row_factory = sqlite3.Row
        neu_farm = not self._gibt_tabelle("farm_spots")
        if neu_farm and self._gibt_tabelle("spots"):
            self._sichern()  # Erster Start mit Farm Spots: vorher Sicherung anlegen
        self._tabelle_anlegen()
        self._migrieren()

    def _migrieren(self):
        """Bringt eine Datenbank aus einer älteren Version auf den aktuellen Stand."""
        vorhanden = {r["name"] for r in self.conn.execute("PRAGMA table_info(spots)")}
        hinzufuegen = [s for s in NEUE_SPALTEN if s not in vorhanden]
        entfernen = [s for s in ALTE_SPALTEN if s in vorhanden]
        if not hinzufuegen and not entfernen:
            return

        # Vor jeder Änderung eine Sicherungskopie anlegen
        self._sichern()

        for spalte in hinzufuegen:
            self.conn.execute(f"ALTER TABLE spots ADD COLUMN {spalte} {NEUE_SPALTEN[spalte]}")
        for spalte in entfernen:
            self.conn.execute(f"ALTER TABLE spots DROP COLUMN {spalte}")
        self.conn.commit()

    def _gibt_tabelle(self, name):
        return self.conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (name,)).fetchone() is not None

    def _sichern(self):
        self.conn.commit()
        stempel = datetime.now().strftime("%Y%m%d_%H%M%S")
        sicherung = self.pfad.with_name(f"{self.pfad.stem}_backup_{stempel}{self.pfad.suffix}")
        if not sicherung.exists():
            shutil.copy2(self.pfad, sicherung)

    def _tabelle_anlegen(self):
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS spots (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                gewaesser     TEXT NOT NULL,
                koordinaten   TEXT,
                port          TEXT NOT NULL,
                datum         TEXT,
                fischart      TEXT,
                gewicht       TEXT,
                trophaee      TEXT,
                koeder        TEXT,
                dip           TEXT,
                montage       TEXT,
                tiefe         TEXT,
                clip          TEXT,
                tageszeit     TEXT,
                notizen       TEXT,
                bild_trophaee TEXT,
                bild_montage  TEXT,
                bild_kescher  TEXT,
                erstellt      TEXT DEFAULT (datetime('now','localtime')),
                geaendert     TEXT DEFAULT (datetime('now','localtime'))
            )
            """
        )
        self.conn.execute(
            """
            CREATE TABLE IF NOT EXISTS farm_spots (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                gewaesser     TEXT NOT NULL,
                koordinaten   TEXT,
                port          TEXT NOT NULL,
                datum         TEXT,
                fischart      TEXT,
                gewicht       TEXT,
                trophaee      TEXT,
                koeder        TEXT,
                dip           TEXT,
                montage       TEXT,
                tiefe         TEXT,
                clip          TEXT,
                tageszeit     TEXT,
                notizen       TEXT,
                bild_trophaee TEXT,
                bild_montage  TEXT,
                bild_kescher  TEXT,
                silber        INTEGER NOT NULL,
                dauer_min     INTEGER NOT NULL CHECK (dauer_min > 0),
                erstellt      TEXT DEFAULT (datetime('now','localtime')),
                geaendert     TEXT DEFAULT (datetime('now','localtime'))
            )
            """
        )
        self.conn.commit()

    # ---------- Schreiben ----------
    def einfuegen(self, daten: dict, tabelle: str = "spots") -> int:
        spalten = TABELLEN[tabelle]
        werte = [daten.get(s) for s in spalten]
        platzhalter = ",".join("?" for _ in spalten)
        cur = self.conn.execute(
            f"INSERT INTO {tabelle} ({','.join(spalten)}) VALUES ({platzhalter})", werte
        )
        self.conn.commit()
        return cur.lastrowid

    def aktualisieren(self, spot_id: int, daten: dict, tabelle: str = "spots"):
        spalten = TABELLEN[tabelle]
        zuweisung = ",".join(f"{s}=?" for s in spalten)
        werte = [daten.get(s) for s in spalten] + [spot_id]
        self.conn.execute(
            f"UPDATE {tabelle} SET {zuweisung}, geaendert=datetime('now','localtime') WHERE id=?",
            werte,
        )
        self.conn.commit()

    def loeschen(self, spot_id: int, tabelle: str = "spots"):
        TABELLEN[tabelle]
        self.conn.execute(f"DELETE FROM {tabelle} WHERE id=?", (spot_id,))
        self.conn.commit()

    # ---------- Lesen ----------
    @staticmethod
    def _auswahl(tabelle):
        TABELLEN[tabelle]  # nur bekannte Tabellen
        extra = f", {SILBER_H} AS silber_h" if tabelle == "farm_spots" else ""
        return f"SELECT *{extra} FROM {tabelle}"

    def holen(self, spot_id: int, tabelle: str = "spots"):
        return self.conn.execute(f"{self._auswahl(tabelle)} WHERE id=?", (spot_id,)).fetchone()

    def silber_h_werte(self):
        """Silber/h aller Farm Spots (für die Farbskala)."""
        return [r[0] for r in self.conn.execute(f"SELECT {SILBER_H} FROM farm_spots")]

    def suchen(self, text: str = "", gewaesser: str = "", fischart: str = "", trophaee: str = "",
               tabelle: str = "spots"):
        """Filtert Spots. 'text' durchsucht alle Textfelder.
        trophaee: "" = alle, "alle_trophaeen", "keine", oder ein konkreter Wert."""
        bedingungen, parameter = [], []
        if text:
            felder = ["gewaesser", "koordinaten", "port", "fischart", "koeder", "dip",
                      "montage", "tiefe", "clip", "tageszeit", "notizen"]
            bedingungen.append("(" + " OR ".join(f"{f} LIKE ?" for f in felder) + ")")
            parameter += [f"%{text}%"] * len(felder)
        if gewaesser:
            bedingungen.append("gewaesser = ?")
            parameter.append(gewaesser)
        if fischart:  # Auswahl aus der Liste -> genaue Übereinstimmung
            bedingungen.append("fischart = ?")
            parameter.append(fischart)
        if trophaee == "alle_trophaeen":
            bedingungen.append("trophaee IS NOT NULL")
        elif trophaee == "keine":
            bedingungen.append("trophaee IS NULL")
        elif trophaee:
            bedingungen.append("trophaee = ?")
            parameter.append(trophaee)
        where = ("WHERE " + " AND ".join(bedingungen)) if bedingungen else ""
        ordnung = ("silber_h DESC, geaendert DESC" if tabelle == "farm_spots"
                   else "gewaesser, datum DESC, geaendert DESC")
        return self.conn.execute(
            f"{self._auswahl(tabelle)} {where} ORDER BY {ordnung}", parameter
        ).fetchall()

    def alle_fischarten(self):
        return [r[0] for r in self.conn.execute(
            "SELECT fischart FROM spots WHERE fischart IS NOT NULL UNION "
            "SELECT fischart FROM farm_spots WHERE fischart IS NOT NULL ORDER BY 1")]

    def alle_gewaesser(self):
        return [r[0] for r in self.conn.execute(
            "SELECT gewaesser FROM spots UNION SELECT gewaesser FROM farm_spots ORDER BY 1")]

    def schliessen(self):
        self.conn.close()
