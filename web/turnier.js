/* RF4 Spot-Datenbank – Turnier-Tabelle (Excel für Team-Turniere)
 * Nutzt Hilfsfunktionen aus app.js ($, esc, api, toast, auswahlFeld, heuteISO, kollator).
 * Die Excel-Datei wird hier mit ExcelJS (web/exceljs.min.js, offline) gebaut und
 * vom Server in daten/turniere/ gespeichert und geöffnet.
 */
"use strict";

const TURNIER_SPALTEN = [
  { h: "Fisch", w: 26 }, { h: "Gewicht (kg)", w: 14 }, { h: "Trophäe", w: 11 }, { h: "Supertrophäe", w: 14 },
  { h: "Koordinaten", w: 16 }, { h: "Köder", w: 28 }, { h: "Notizen", w: 42 },
];

const turnier = {
  name: "", team: "", datum: "", zeilen: 5, gewaesser: "",
  fische: {}, // Gewässer -> gewählte Zielfische (Reihenfolge = Reihenfolge in der Tabelle)
  geladen: false,
  feld: null,
  exportLaeuft: false,
  ansicht: "neu",       // "neu" oder "archiv"
  dateien: [],          // erstellte Tabellen vom Server
  gewaehlt: "",         // Dateiname der angezeigten Tabelle
  inhalt: null,         // gelesener Inhalt der angezeigten Tabelle
};

const turnierFischeVon = (g) => (zustand.meta.gewaesser_fische || {})[g] || [];
const turnierGewaehlt = () => turnier.fische[turnier.gewaesser] || [];
const turnierZeilen = () => Math.min(50, Math.max(1, parseInt(turnier.zeilen, 10) || 1));

// Alle Fische, die für das Gewässer angezeigt werden: hinterlegte + selbst hinzugefügte
function turnierListe() {
  const hinterlegt = turnierFischeVon(turnier.gewaesser);
  const extra = turnierGewaehlt().filter((f) => !hinterlegt.includes(f));
  return [...hinterlegt.map((f) => ({ f, eigen: false })), ...extra.map((f) => ({ f, eigen: true }))];
}

const turnierMerken = entprellen(() => {
  const { name, team, datum, zeilen, gewaesser, fische } = turnier;
  api("PUT", "einstellungen", { turnier: JSON.stringify({ name, team, datum, zeilen, gewaesser, fische }) }).catch(() => {});
}, 400);

async function turnierZeigen() {
  if (!turnier.geladen) {
    turnier.geladen = true;
    try {
      const e = await api("GET", "einstellungen");
      Object.assign(turnier, JSON.parse(e.turnier || "{}"));
    } catch { /* ohne gespeicherte Werte starten */ }
    if (!turnier.datum) turnier.datum = heuteISO();
    turnierVerbinden();
  }
  const g = zustand.meta.gewaesser || [];
  const auswahl = $("#t-gewaesser");
  auswahl.innerHTML = g.map((w) => {
    const n = turnierFischeVon(w).length;
    return `<option value="${esc(w)}">${esc(w)}${n ? ` (${n} Fische)` : ""}</option>`;
  }).join("");
  if (!g.includes(turnier.gewaesser)) turnier.gewaesser = g[0] || "";
  auswahl.value = turnier.gewaesser;
  $("#t-name").value = turnier.name;
  $("#t-team").value = turnier.team;
  $("#t-datum").value = turnier.datum;
  $("#t-zeilen").value = turnier.zeilen;
  turnierFischeZeichnen();
  turnierVorschau();
  turnierAnsicht(turnier.ansicht);
}

function turnierVerbinden() {
  $$(".t-reiter [data-t-ansicht]").forEach((b) => b.addEventListener("click", () => turnierAnsicht(b.dataset.tAnsicht)));
  $("#t-datei-suche").addEventListener("input", turnierDateienZeichnen);
  $("#t-dateiliste").addEventListener("click", (e) => {
    const b = e.target.closest("[data-datei]");
    if (b) turnierDateiZeigen(b.dataset.datei);
  });
  $("#a-nur-gefangen").addEventListener("change", turnierInhaltZeichnen);
  $("#a-excel").addEventListener("click", async () => {
    if (!turnier.gewaehlt) return;
    try {
      const r = await api("POST", "turnier/oeffnen", { name: turnier.gewaehlt });
      toast(r.geoeffnet ? `${turnier.gewaehlt} in Excel geöffnet` : `Datei: ${r.pfad}`);
    } catch (e) { toast(e.message, "fehler"); }
  });
  $("#a-ordner").addEventListener("click", () => $("#t-ordner").click());
  $("#a-loeschen").addEventListener("click", turnierLoeschen);
  // Entf in der Dateiliste löscht die gewählte Tabelle (mit Rückfrage)
  $("#t-dateiliste").addEventListener("keydown", (e) => {
    if (e.key === "Delete" && turnier.gewaehlt) { e.preventDefault(); turnierLoeschen(); }
  });

  [["#t-name", "name"], ["#t-team", "team"], ["#t-datum", "datum"], ["#t-zeilen", "zeilen"]].forEach(([sel, k]) =>
    $(sel).addEventListener("input", (e) => { turnier[k] = e.target.value; turnierMerken(); turnierVorschau(); }));
  $("#t-zeilen").addEventListener("change", (e) => { e.target.value = turnierZeilen(); });
  $("#t-gewaesser").addEventListener("change", (e) => {
    turnier.gewaesser = e.target.value;
    turnierMerken(); turnierFischeZeichnen(); turnierVorschau();
  });

  turnier.feld = auswahlFeld($("#auswahl-turnier-fisch"), {
    optionen: () => {
      const gewaehlt = turnierGewaehlt();
      return (zustand.meta.fischarten || []).filter((f) => !gewaehlt.includes(f)).map((wert) => ({ wert }));
    },
    beiWahl: (f) => {
      if (!f) return;
      turnier.fische[turnier.gewaesser] = [...turnierGewaehlt(), f];
      turnier.feld.setzen("");
      turnierMerken(); turnierFischeZeichnen(); turnierVorschau();
    },
    meldungUnbekannt: "Diese Fischart gibt es nicht in der Liste – bitte auswählen.",
  });

  const liste = $("#t-fische");
  liste.addEventListener("change", (e) => {
    if (!e.target.matches("input[type=checkbox]")) return;
    const f = turnierListe()[Number(e.target.dataset.i)]?.f;
    if (!f) return;
    const gewaehlt = turnierGewaehlt().filter((x) => x !== f);
    if (e.target.checked) gewaehlt.push(f);
    // Reihenfolge wie in der Liste halten
    const reihenfolge = turnierListe().map((o) => o.f);
    turnier.fische[turnier.gewaesser] = gewaehlt.sort((a, b) => {
      const ia = reihenfolge.indexOf(a), ib = reihenfolge.indexOf(b);
      return (ia < 0 ? 1e9 : ia) - (ib < 0 ? 1e9 : ib);
    });
    turnierMerken(); turnierVorschau();
  });
  liste.addEventListener("click", (e) => {
    const knopf = e.target.closest("[data-aktion]");
    if (!knopf) return;
    e.preventDefault();
    const aktion = knopf.dataset.aktion;
    if (aktion === "entfernen") {
      const f = turnierListe()[Number(knopf.dataset.i)]?.f;
      turnier.fische[turnier.gewaesser] = turnierGewaehlt().filter((x) => x !== f);
    } else if (aktion === "alle") {
      turnier.fische[turnier.gewaesser] = turnierListe().map((o) => o.f);
    } else if (aktion === "keine") {
      turnier.fische[turnier.gewaesser] = [];
    }
    turnierMerken(); turnierFischeZeichnen(); turnierVorschau();
  });

  $("#t-export").addEventListener("click", turnierExport);
  $("#t-ordner").addEventListener("click", async () => {
    try {
      const r = await api("POST", "turnier/ordner");
      if (!r.geoeffnet) toast(`Ordner: ${r.pfad}`);
    } catch (e) { toast(e.message, "fehler"); }
  });
}

function turnierFischeZeichnen() {
  const liste = turnierListe(), gewaehlt = turnierGewaehlt();
  const hinterlegt = turnierFischeVon(turnier.gewaesser).length;
  const hinweis = hinterlegt ? "" : `<div class="t-hinweis">Für ${esc(turnier.gewaesser)} sind noch keine Fische hinterlegt. Füge die Zielfische unten aus der Fischliste hinzu.</div>`;
  if (!liste.length) { $("#t-fische").innerHTML = hinweis; return; }
  $("#t-fische").innerHTML = hinweis
    + (liste.length > 1 ? `<div class="t-links"><button type="button" class="btn btn-text" data-aktion="alle">Alle wählen</button><button type="button" class="btn btn-text" data-aktion="keine">Keine</button></div>` : "")
    + `<div class="t-fische">${liste.map((o, i) => `
      <label class="t-fisch">
        <input type="checkbox" data-i="${i}"${gewaehlt.includes(o.f) ? " checked" : ""}>
        <span>${esc(o.f)}</span>
        ${o.eigen && hinterlegt ? "<small>hinzugefügt</small>" : ""}
        ${o.eigen ? `<button type="button" class="btn-icon" data-aktion="entfernen" data-i="${i}" title="${esc(o.f)} entfernen">${ICON.muell}</button>` : ""}
      </label>`).join("")}</div>`;
}

function turnierVorschau() {
  const fische = turnierGewaehlt(), n = turnierZeilen();
  $("#t-titel").textContent = turnier.name.trim() || "Team-Turnier";
  $("#t-meta").textContent = [turnier.gewaesser, turnier.team.trim() && `Team ${turnier.team.trim()}`, turnier.datum && datumDE(turnier.datum)]
    .filter(Boolean).join(" · ");
  $("#t-anz-fische").textContent = fische.length;
  $("#t-anz-zeilen").textContent = fische.length * n;
  const box = '<span class="t-box"></span>';
  $("#t-zeilen-vorschau").innerHTML = fische.length
    ? fische.map((f, gi) => Array.from({ length: n }, (_, k) =>
        `<tr class="t-g${gi % 2}${k === 0 && gi ? " t-neu" : ""}"><td class="t-fischname">${esc(f)}</td><td></td><td class="t-mitte">${box}</td><td class="t-mitte">${box}</td><td></td><td></td><td></td></tr>`).join("")).join("")
    : '<tr><td colspan="7" class="t-leer">Noch keine Zielfische gewählt.</td></tr>';
  $("#t-export").disabled = !fische.length;
}

/* ---------------- Excel erzeugen ---------------- */
async function turnierExcel() {
  const fische = turnierGewaehlt(), n = turnierZeilen();
  const wb = new ExcelJS.Workbook();
  wb.creator = "RF4 Spot-Datenbank";
  const ws = wb.addWorksheet("Turnier", { views: [{ state: "frozen", ySplit: 8 }] });
  const listen = wb.addWorksheet("Listen", { state: "hidden" });
  fische.forEach((f, i) => { listen.getCell(i + 1, 1).value = f; });

  ws.columns = TURNIER_SPALTEN.map((c) => ({ width: c.w }));
  const DUNKEL = "FF18202B", GELB = "FFFCC400", BLAU = "FF79C0FF";
  const fill = (argb) => ({ type: "pattern", pattern: "solid", fgColor: { argb } });
  const linie = { style: "thin", color: { argb: "FFC9CED6" } };
  const rahmen = { top: linie, left: linie, bottom: linie, right: linie };

  ws.mergeCells("A1:G1");
  Object.assign(ws.getCell("A1"), {
    value: turnier.name.trim() || "Team-Turnier",
    font: { bold: true, size: 18, color: { argb: "FFFFFFFF" } },
    fill: fill(DUNKEL), alignment: { vertical: "middle", indent: 1 },
  });
  ws.getRow(1).height = 32;

  const erste = 9, letzte = erste + fische.length * n - 1;
  const info = [["Gewässer", turnier.gewaesser], ["Team", turnier.team.trim()],
    ["Datum", turnier.datum ? new Date(`${turnier.datum}T12:00`) : ""], ["Zielfische", fische.join(", ")]];
  const summen = [
    ["Gesamtgewicht (kg)", { formula: `SUM(B${erste}:B${letzte})` }],
    ["Gefangene Fische", { formula: `COUNT(B${erste}:B${letzte})` }],
    ["Trophäen", { formula: `COUNTIF(C${erste}:C${letzte},"✓")` }],
    ["Supertrophäen", { formula: `COUNTIF(D${erste}:D${letzte},"✓")` }],
  ];
  info.forEach(([k, v], i) => {
    const r = i + 3;
    ws.getCell(r, 1).value = k; ws.getCell(r, 1).font = { bold: true };
    ws.getCell(r, 2).value = v;
    ws.getCell(r, 2).alignment = { horizontal: "left" };
    if (k === "Datum") ws.getCell(r, 2).numFmt = "dd.mm.yyyy";
    if (k === "Zielfische") ws.mergeCells(r, 2, r, 4);
  });
  summen.forEach(([k, v], i) => {
    const r = i + 3;
    Object.assign(ws.getCell(r, 6), { value: k, font: { bold: true }, alignment: { horizontal: "right" } });
    Object.assign(ws.getCell(r, 7), { value: v, alignment: { horizontal: "left" } });
    if (i === 0) ws.getCell(r, 7).numFmt = "0.000";
  });

  const kopf = ws.getRow(8);
  kopf.values = TURNIER_SPALTEN.map((c) => c.h);
  kopf.height = 22;
  kopf.eachCell((c, i) => {
    const farbe = i === 3 ? GELB : i === 4 ? BLAU : DUNKEL;
    c.font = { bold: true, color: { argb: i === 3 || i === 4 ? "FF10140A" : "FFFFFFFF" } };
    c.fill = fill(farbe);
    c.alignment = { vertical: "middle", horizontal: i === 3 || i === 4 ? "center" : "left" };
    c.border = rahmen;
  });

  let r = erste;
  fische.forEach((f, gi) => {
    for (let k = 0; k < n; k++, r++) {
      const zeile = ws.getRow(r);
      zeile.getCell(1).value = f;
      for (let c = 1; c <= 7; c++) {
        const zelle = zeile.getCell(c);
        zelle.border = rahmen;
        if (gi % 2) zelle.fill = fill("FFF2F4F7");
      }
      zeile.getCell(1).font = { bold: true };
      zeile.getCell(1).dataValidation = { type: "list", allowBlank: true, formulae: [`Listen!$A$1:$A$${fische.length}`] };
      zeile.getCell(2).numFmt = "0.000";
      zeile.getCell(2).dataValidation = {
        type: "decimal", operator: "greaterThanOrEqual", allowBlank: true, formulae: [0],
        showErrorMessage: true, errorTitle: "Gewicht", error: "Bitte ein Gewicht in kg eingeben (z. B. 1,250).",
      };
      [3, 4].forEach((c) => {
        zeile.getCell(c).alignment = { horizontal: "center" };
        zeile.getCell(c).dataValidation = { type: "list", allowBlank: true, formulae: ['"✓"'] };
      });
      zeile.getCell(7).alignment = { wrapText: true, vertical: "top" };
    }
  });

  const markierung = (spalte, hinter, schrift) => ws.addConditionalFormatting({
    ref: `${spalte}${erste}:${spalte}${letzte}`,
    rules: [{ type: "cellIs", operator: "equal", formulae: ['"✓"'],
      style: { fill: { type: "pattern", pattern: "solid", bgColor: { argb: hinter } }, font: { bold: true, color: { argb: schrift } } } }],
  });
  markierung("C", "FFFFF0B3", "FF8A6A00");
  markierung("D", "FFD6ECFF", "FF1F5F99");
  ws.autoFilter = { from: { row: 8, column: 1 }, to: { row: letzte, column: 7 } };
  ws.pageSetup = { orientation: "landscape", fitToPage: true, fitToWidth: 1, fitToHeight: 0, printTitlesRow: "8:8" };

  return wb.xlsx.writeBuffer();
}

function turnierDateiname() {
  const sauber = (s) => String(s || "").trim().replace(/[^\p{L}\p{N}\s_-]/gu, "").replace(/\s+/g, "_");
  return ["Turnier", sauber(turnier.name), sauber(turnier.gewaesser), turnier.datum].filter(Boolean).join("_") + ".xlsx";
}

function base64(puffer) {
  const bytes = new Uint8Array(puffer);
  let text = "";
  for (let i = 0; i < bytes.length; i += 0x8000) text += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(text);
}

async function turnierExport() {
  if (!turnierGewaehlt().length || turnier.exportLaeuft) return;
  if (!window.ExcelJS) return toast("Die Excel-Funktion ist noch nicht geladen. Bitte kurz warten.", "fehler");
  turnier.exportLaeuft = true;
  $("#t-export").disabled = true;
  try {
    const puffer = await turnierExcel();
    const r = await api("POST", "turnier/export", { dateiname: turnierDateiname(), daten: base64(puffer) });
    toast(r.geoeffnet ? `${r.name} erstellt und geöffnet` : `Gespeichert: ${r.pfad}`, "ok");
    turnier.gewaehlt = r.name; // beim Wechsel zu „Erstellte Tabellen“ gleich die neue zeigen
    turnierDateienLaden(false);
  } catch (e) {
    toast(e.message || "Die Excel-Tabelle konnte nicht erstellt werden.", "fehler");
  } finally {
    turnier.exportLaeuft = false;
    $("#t-export").disabled = !turnierGewaehlt().length;
  }
}

/* ---------------- Erstellte Tabellen ansehen ---------------- */
function turnierAnsicht(ansicht) {
  turnier.ansicht = ansicht === "archiv" ? "archiv" : "neu";
  $$(".t-reiter [data-t-ansicht]").forEach((b) => {
    const aktiv = b.dataset.tAnsicht === turnier.ansicht;
    b.classList.toggle("aktiv", aktiv);
    b.setAttribute("aria-selected", String(aktiv));
  });
  $("#t-neu").hidden = turnier.ansicht !== "neu";
  $("#t-archiv").hidden = turnier.ansicht !== "archiv";
  turnierDateienLaden(turnier.ansicht === "archiv");
}

async function turnierDateienLaden(anzeigen = true) {
  try {
    turnier.dateien = await api("GET", "turnier/dateien");
  } catch (e) {
    toast(e.message, "fehler");
    return;
  }
  $("#t-archiv-anz").textContent = turnier.dateien.length;
  if (!anzeigen) return;
  turnierDateienZeichnen();
  const vorhanden = turnier.dateien.some((d) => d.name === turnier.gewaehlt);
  if (vorhanden) turnierDateiZeigen(turnier.gewaehlt, true);
  else if (turnier.dateien.length) turnierDateiZeigen(turnier.dateien[0].name);
  else turnierInhaltLeeren("Noch keine Tabellen erstellt", "Erstelle unter „Neue Tabelle“ deine erste Turnier-Tabelle.");
}

const zeitDE_ = (t) => { // "2026-12-09 11:47" -> "09.12.2026, 11:47"
  const [d, z] = String(t).split(" ");
  return `${datumDE(d)}${z ? `, ${z}` : ""}`;
};

function turnierDateienZeichnen() {
  const q = normal($("#t-datei-suche").value.trim());
  const liste = turnier.dateien.filter((d) => !q || normal(`${d.name} ${zeitDE_(d.geaendert)}`).includes(q));
  $("#t-dateiliste").innerHTML = liste.length
    ? liste.map((d) => `
      <button type="button" class="t-datei${d.name === turnier.gewaehlt ? " aktiv" : ""}" data-datei="${esc(d.name)}">
        <b>${esc(d.name.replace(/\.xlsx$/i, "").replace(/_/g, " "))}</b>
        <small>${esc(zeitDE_(d.geaendert))} · ${Math.max(1, Math.round(d.bytes / 1024))} KB</small>
      </button>`).join("")
    : `<div class="t-hinweis">${turnier.dateien.length ? "Keine Tabelle passt zur Suche." : "Noch keine Tabellen erstellt."}</div>`;
}

function turnierInhaltLeeren(titel, text = "") {
  turnier.inhalt = null;
  $("#a-titel").textContent = titel;
  $("#a-meta").textContent = text;
  $("#a-zahlen").innerHTML = "";
  $("#a-infos").innerHTML = "";
  $("#a-kopf").innerHTML = "";
  $("#a-zeilen").innerHTML = "";
  $("#a-excel").disabled = true;
  $("#a-loeschen").disabled = true;
}

// Zellwert als Text (Formeln: berechnetes Ergebnis, falls Excel es gespeichert hat)
function zellText(zelle) {
  let v = zelle.value;
  if (v && typeof v === "object" && !(v instanceof Date)) {
    if (v.richText) v = v.richText.map((t) => t.text).join("");
    else if ("result" in v) v = v.result;
    else if ("text" in v) v = v.text;
    else if ("formula" in v || "sharedFormula" in v) v = "";
    else if ("error" in v) v = v.error;
  }
  if (v === null || v === undefined) return "";
  if (v instanceof Date) return v.toLocaleDateString("de-DE", { timeZone: "UTC" });
  return String(v).trim();
}
function zellZahl(zelle) {
  const v = zelle.value && typeof zelle.value === "object" && "result" in zelle.value ? zelle.value.result : zelle.value;
  if (typeof v === "number") return v;
  const n = parseFloat(String(v ?? "").replace(/\s/g, "").replace(",", "."));
  return Number.isFinite(n) ? n : null;
}

async function turnierDateiZeigen(name, still = false) {
  turnier.gewaehlt = name;
  turnierDateienZeichnen();
  if (!window.ExcelJS) return turnierInhaltLeeren(name, "Die Excel-Funktion lädt noch. Bitte gleich noch einmal anklicken.");
  if (!still) $("#a-meta").textContent = "Wird gelesen …";
  try {
    const antwort = await fetch(`/api/turnier/datei?name=${encodeURIComponent(name)}`, { headers: { "X-RF4": "1" } });
    if (!antwort.ok) throw new Error((await antwort.json().catch(() => ({}))).fehler || `Fehler ${antwort.status}`);
    const wb = new ExcelJS.Workbook();
    await wb.xlsx.load(await antwort.arrayBuffer());
    if (turnier.gewaehlt !== name) return; // inzwischen andere Datei gewählt
    const ws = wb.getWorksheet("Turnier") || wb.worksheets[0];
    if (!ws) throw new Error("Die Datei enthält kein Tabellenblatt.");

    // Kopfzeile suchen (Zeile, in der Spalte A „Fisch“ steht), sonst Zeile 1
    let kopfNr = 1;
    for (let r = 1; r <= Math.min(ws.rowCount, 40); r++) {
      if (zellText(ws.getRow(r).getCell(1)).toLowerCase() === "fisch") { kopfNr = r; break; }
    }
    const spalten = Math.max(ws.columnCount, 1);
    let kopf = Array.from({ length: spalten }, (_, i) => zellText(ws.getRow(kopfNr).getCell(i + 1)));
    while (kopf.length > 1 && !kopf[kopf.length - 1]) kopf.pop();

    // Angaben über der Tabelle (Gewässer, Team, Datum, Zielfische …)
    const infos = [];
    for (let r = 2; r < kopfNr; r++) {
      const k = zellText(ws.getRow(r).getCell(1)), v = zellText(ws.getRow(r).getCell(2));
      if (k && v) infos.push([k, v]);
    }
    const zeilen = [];
    for (let r = kopfNr + 1; r <= ws.rowCount; r++) {
      const row = ws.getRow(r);
      const zellen = kopf.map((_, i) => row.getCell(i + 1));
      const texte = zellen.map(zellText);
      if (texte.every((t) => !t)) continue;
      zeilen.push({ texte, zellen });
    }
    const datei = turnier.dateien.find((d) => d.name === name);
    turnier.inhalt = {
      name, titel: kopfNr > 1 ? zellText(ws.getRow(1).getCell(1)) : "", kopf, infos, zeilen,
      geaendert: datei ? zeitDE_(datei.geaendert) : "",
    };
    turnierInhaltZeichnen();
  } catch (e) {
    if (turnier.gewaehlt === name) turnierInhaltLeeren(name, e.message || "Die Datei konnte nicht gelesen werden.");
  }
}

function turnierInhaltZeichnen() {
  const t = turnier.inhalt;
  if (!t) return;
  const finde = (re) => t.kopf.findIndex((h) => re.test(h));
  const iGewicht = finde(/^gewicht/i), iTroph = finde(/^troph/i), iSuper = finde(/^super/i);
  const gewicht = (z) => (iGewicht >= 0 ? zellZahl(z.zellen[iGewicht]) : null);
  const gefangen = t.zeilen.filter((z) => gewicht(z) !== null && gewicht(z) > 0);
  const summe = gefangen.reduce((a, z) => a + gewicht(z), 0);
  const zaehle = (i) => (i < 0 ? 0 : t.zeilen.filter((z) => z.texte[i]).length);

  $("#a-titel").textContent = t.titel || t.name.replace(/\.xlsx$/i, "");
  $("#a-meta").textContent = `${t.name}${t.geaendert ? ` · zuletzt geändert ${t.geaendert}` : ""}`;
  const zahl = (wert, text, klasse = "") => `<div><b class="${klasse}">${esc(wert)}</b><span>${esc(text)}</span></div>`;
  $("#a-zahlen").innerHTML = zahl(summe.toLocaleString("de-DE", { minimumFractionDigits: 3, maximumFractionDigits: 3 }), "kg gesamt")
    + zahl(gefangen.length, "Fische gefangen")
    + (iTroph >= 0 ? zahl(zaehle(iTroph), "Trophäen", "gelb") : "")
    + (iSuper >= 0 ? zahl(zaehle(iSuper), "Supertrophäen", "blau") : "");
  $("#a-infos").innerHTML = t.infos.map(([k, v]) => `<span>${esc(k)}: <b>${esc(v)}</b></span>`).join("");
  $("#a-kopf").innerHTML = `<tr>${t.kopf.map((h, i) =>
    `<th class="${i === iTroph ? "t-gelb" : i === iSuper ? "t-blau" : ""}">${esc(h || "")}</th>`).join("")}</tr>`;

  const nurGefangen = $("#a-nur-gefangen").checked;
  const liste = nurGefangen ? gefangen : t.zeilen;
  let gruppe = -1, letzter = null;
  $("#a-zeilen").innerHTML = liste.length
    ? liste.map((z) => {
        if (z.texte[0] !== letzter) { gruppe++; letzter = z.texte[0]; }
        return `<tr class="t-g${gruppe % 2}">${z.texte.map((txt, i) => {
          if (i === iTroph || i === iSuper) return `<td class="${txt ? (i === iTroph ? "a-haken-t" : "a-haken-s") : "t-mitte"}">${txt ? "✓" : ""}</td>`;
          if (i === iGewicht) {
            const n = zellZahl(z.zellen[i]);
            return `<td class="a-zahl">${n !== null ? esc(n.toLocaleString("de-DE", { minimumFractionDigits: 3, maximumFractionDigits: 3 })) : esc(txt)}</td>`;
          }
          return `<td class="${i === 0 ? "t-fischname" : "a-text"}">${esc(txt)}</td>`;
        }).join("")}</tr>`;
      }).join("")
    : `<tr><td colspan="${t.kopf.length}" class="t-leer">${nurGefangen ? "In dieser Tabelle ist noch kein Gewicht eingetragen." : "Die Tabelle ist leer."}</td></tr>`;
  $("#a-excel").disabled = false;
  $("#a-loeschen").disabled = false;
}

async function turnierLoeschen() {
  const name = turnier.gewaehlt;
  if (!name || !turnier.dateien.some((d) => d.name === name)) return;
  const ok = await bestaetigen("Tabelle löschen?",
    `„${name}“ wird endgültig gelöscht und kann nicht wiederhergestellt werden.`, "Löschen");
  if (!ok) return;
  try {
    await api("DELETE", `turnier/datei?name=${encodeURIComponent(name)}`);
    toast(`${name} gelöscht`);
    // Nächste Tabelle in der Liste auswählen
    const i = turnier.dateien.findIndex((d) => d.name === name);
    const rest = turnier.dateien.filter((d) => d.name !== name);
    turnier.gewaehlt = rest.length ? rest[Math.min(i, rest.length - 1)].name : "";
    await turnierDateienLaden(true);
  } catch (e) {
    toast(e.message, "fehler");
  }
}
