"""Gleicht dokumente/Messreihe_Innerste.csv täglich mit der Messtabelle ab.

Übernommen werden nur die unten festgelegten Spalten. Kopfzeilen und
Bemerkungen der Tabelle bleiben außen vor, weil sie persönliche Angaben
enthalten können. Protokolle sind öffentlich, deshalb werden auch dort nur
Zeilennummern genannt, nie Inhalte.

Aufruf:  python werkzeuge/messreihe.py [tabelle.xlsx]
Ohne Datei wird die Tabelle über die Umgebungsvariable MESSREIHE_ID geladen.
Fehlt auch diese, werden nur fehlende Pegelwerte ergänzt.
"""
import csv
import datetime as dt
import io
import json
import os
import re
import sys
import urllib.request
from pathlib import Path

ORDNER = Path(__file__).resolve().parent.parent
CSV = ORDNER / "dokumente" / "Messreihe_Innerste.csv"
SEITE = ORDNER / "index.html"

KOPF = [
    "Zeit (MEZ)",
    "Wassertemperatur am Johanniswehr in °C",
    "Wassertemperatur Brücke Jo-Bad in °C",
    "Wassertemperatur Eselsgraben in °C",
    "Differenz Johanniswehr minus Eselsgraben in K",
    "Lufttemperatur in °C",
    "Wetter",
    "Wasser",
    "Wasserstand Pegel Heinde 13 Uhr in cm (Quelle: www.pegelonline.nlwkn.niedersachsen.de)",
]
# Anfang der Spaltenüberschrift in der Tabelle
SPALTEN = {
    "datum": "Datum",
    "uhrzeit": "Uhrzeit",
    "wehr": "Temp. Oberwasser",
    "jobad": "Temp. Brücke Jo-Bad",
    "esel": "Temp. Eselsgraben",
    "luft": "Lufttemp",
    "wetter": "Wetter",
    "pegel": "Wasserstand Heinde",
}
# Nur diese Wörter werden aus der Spalte „Wetter / Wasser“ übernommen
WOERTER = {
    "sonnig", "klar", "bewölkt", "bedeckt", "regnerisch", "regen", "schnee",
    "schneeregen", "nebel", "neblig", "frost", "eis", "sturm", "windig",
    "trüb", "leicht", "stark", "wechselhaft", "heiter",
}
MEZ = dt.timezone(dt.timedelta(hours=1))
# Öffentlicher Schlüssel aus dem Benutzerhandbuch von NLWKN Pegelonline, 320 = Heinde
PEGEL = ("https://bis.azure-api.net/PegelonlinePublic/REST/station/320/datenspuren/"
         "parameter/1/tage/-{tage}?key=9dc05f4e3b4a43a9988d747825b39f43")


def warnung(text):
    print(f"::warning::{text}")


def laden(url):
    anfrage = urllib.request.Request(url, headers={"User-Agent": "flusswaerme-hildesheim.de"})
    with urllib.request.urlopen(anfrage, timeout=60) as antwort:
        return antwort.read()


def zahl(wert, unten, oben):
    """Zahl oder None bei leerer Zelle. ValueError bei Text oder unplausiblem Wert."""
    if wert is None or str(wert).strip() == "":
        return None
    z = float(str(wert).strip().replace(",", "."))
    if not unten <= z <= oben:
        raise ValueError
    return z


def zeitpunkt(datum, uhrzeit):
    if isinstance(datum, dt.datetime):
        tag = datum.date()
    else:
        t, m, j = re.fullmatch(r"(\d{1,2})\.(\d{1,2})\.(\d{4})", str(datum).strip()).groups()
        tag = dt.date(int(j), int(m), int(t))
    if isinstance(uhrzeit, (dt.time, dt.datetime)):
        h, m = uhrzeit.hour, uhrzeit.minute
    else:
        h, m = re.match(r"(\d{1,2})[:.](\d{2})", str(uhrzeit).strip()).groups()
    return dt.datetime(tag.year, tag.month, tag.day, int(h), int(m))


def woerter(text):
    text = " ".join(str(text or "").split())
    return text if all(w.lower() in WOERTER for w in text.split()) else ""


def aus_tabelle(inhalt):
    import openpyxl
    blatt = openpyxl.load_workbook(io.BytesIO(inhalt), data_only=True).worksheets[0]
    lage, zeilen = None, []
    heute = dt.datetime.now(MEZ).replace(tzinfo=None) + dt.timedelta(hours=2)
    for nr, werte in enumerate(blatt.iter_rows(values_only=True), 1):
        if lage is None:
            if str(werte[0]).strip() == "Datum":
                lage = {}
                for name, anfang in SPALTEN.items():
                    treffer = [i for i, w in enumerate(werte) if str(w or "").startswith(anfang)]
                    if len(treffer) != 1:
                        sys.exit(f"Spalte „{anfang}“ in der Tabelle nicht eindeutig gefunden.")
                    lage[name] = treffer[0]
            continue
        z = {name: werte[i] for name, i in lage.items()}
        if z["datum"] in (None, "") or all(z[k] in (None, "") for k in ("wehr", "jobad", "esel")):
            continue
        try:
            zeit = zeitpunkt(z["datum"], z["uhrzeit"])
            if not dt.datetime(2026, 11, 1) <= zeit <= heute:
                raise ValueError
            wehr, jobad, esel = (zahl(z[k], -1, 30) for k in ("wehr", "jobad", "esel"))
            luft = zahl(z["luft"], -35, 45)
            pegel = zahl(z["pegel"], 100, 900)
        except (ValueError, AttributeError):
            warnung(f"Zeile {nr} der Tabelle übersprungen: Datum, Uhrzeit oder Zahl nicht plausibel.")
            continue
        wetter, _, wasser = str(z["wetter"] or "").partition("/")
        zeilen.append({"zeit": zeit, "wehr": wehr, "jobad": jobad, "esel": esel, "luft": luft,
                       "wetter": woerter(wetter), "wasser": woerter(wasser), "pegel": pegel})
    if not zeilen:
        sys.exit("In der Tabelle wurden keine Messungen gefunden.")
    return sorted(zeilen, key=lambda z: z["zeit"])


def aus_csv():
    def z(text):
        return float(text.replace(",", ".")) if text else None
    with CSV.open(encoding="utf-8-sig", newline="") as f:
        daten = list(csv.reader(f, delimiter=";"))[1:]
    return [{"zeit": dt.datetime.strptime(d[0], "%Y-%m-%d %H:%M"), "wehr": z(d[1]), "jobad": z(d[2]),
             "esel": z(d[3]), "luft": z(d[5]), "wetter": d[6], "wasser": d[7], "pegel": z(d[8])}
            for d in daten if len(d) == len(KOPF)]


def pegel_ergaenzen(zeilen, bisher):
    """Ein Wert je Tag, in der letzten Zeile des Tages. Eingetragene Werte haben Vorrang."""
    werte = {z["zeit"].date(): z["pegel"] for z in bisher if z["pegel"] is not None}
    werte.update({z["zeit"].date(): z["pegel"] for z in zeilen if z["pegel"] is not None})
    jetzt = dt.datetime.now(MEZ)
    offen = [t for t in {z["zeit"].date() for z in zeilen} - set(werte)
             if (jetzt.date() - t).days < 30
             and jetzt >= dt.datetime(t.year, t.month, t.day, 13, 15, tzinfo=MEZ)]
    if offen:
        try:
            tage = min(30, (jetzt.date() - min(offen)).days + 1)
            spur = json.loads(laden(PEGEL.format(tage=tage)))["getPegelDatenspurenResult"]
            staende = spur["Parameter"][0]["Datenspuren"][0]["Pegelstaende"]
            nach_zeit = {int(re.search(r"\d+", s["DatumUTC"])[0]) // 1000: s["Wert"] for s in staende}
            for t in offen:
                ein_uhr = int(dt.datetime(t.year, t.month, t.day, 13, tzinfo=MEZ).timestamp())
                for versatz in (0, -900, 900):
                    w = nach_zeit.get(ein_uhr + versatz)
                    if w is not None and 100 <= w <= 900:
                        werte[t] = w
                        print(f"Pegel Heinde {t:%d.%m.%Y}: {w:g} cm ergänzt.")
                        break
        except Exception as fehler:
            warnung(f"Pegel Heinde nicht abrufbar ({type(fehler).__name__}), nächster Versuch beim nächsten Lauf.")
    letzte = {z["zeit"].date(): z for z in zeilen}
    for z in zeilen:
        t = z["zeit"].date()
        z["pegel"] = werte.get(t) if letzte[t] is z else None


def schreiben(zeilen):
    def k(wert, stellen=1):
        return "" if wert is None else f"{wert:.{stellen}f}".replace(".", ",").replace("-0,0", "0,0")
    with CSV.open("w", encoding="utf-8-sig", newline="") as f:
        aus = csv.writer(f, delimiter=";", lineterminator="\r\n")
        aus.writerow(KOPF)
        for z in zeilen:
            diff = None if None in (z["wehr"], z["esel"]) else round(z["wehr"] - z["esel"], 1)
            aus.writerow([f"{z['zeit']:%Y-%m-%d %H:%M}", k(z["wehr"]), k(z["jobad"]), k(z["esel"]), k(diff),
                          k(z["luft"]), z["wetter"], z["wasser"], k(z["pegel"], 0)])

    a, b = zeilen[0]["zeit"], zeilen[-1]["zeit"]
    von = f"{a:%d.%m.}" if a.year == b.year else f"{a:%d.%m.%Y}"
    text = SEITE.read_text(encoding="utf-8")
    neu, treffer = re.subn(
        r'(href="dokumente/Messreihe_Innerste\.csv"><b>[^<]*</b><i>CSV, )\d+( Messungen</i><span>)[\d.]+ bis [\d.]+\d{4}',
        lambda m: f"{m[1]}{len(zeilen)}{m[2]}{von} bis {b:%d.%m.%Y}", text)
    if treffer != 1:
        sys.exit("Eintrag der Messreihe in index.html nicht gefunden.")
    if neu != text:
        SEITE.write_text(neu, encoding="utf-8")
    print(f"{len(zeilen)} Messungen, {von} bis {b:%d.%m.%Y}.")


def main():
    bisher = aus_csv()
    kennung = os.environ.get("MESSREIHE_ID", "").strip()
    if len(sys.argv) > 1:
        zeilen = aus_tabelle(Path(sys.argv[1]).read_bytes())
    elif kennung:
        m = re.search(r"/d/([\w-]+)", kennung)
        try:
            inhalt = laden("https://drive.google.com/uc?export=download&id=" + (m[1] if m else kennung))
        except Exception as fehler:
            sys.exit(f"Tabelle nicht abrufbar ({type(fehler).__name__}). Ist sie noch per Link freigegeben?")
        if not inhalt.startswith(b"PK"):
            sys.exit("Statt der Tabelle kam eine Webseite. Ist sie noch per Link freigegeben?")
        zeilen = aus_tabelle(inhalt)
        if len(zeilen) < 0.9 * len(bisher):
            sys.exit("Die Tabelle enthält deutlich weniger Messungen als bisher. Nichts geändert.")
    else:
        print("::notice::MESSREIHE_ID ist nicht hinterlegt, es werden nur Pegelwerte ergänzt.")
        zeilen = bisher
    pegel_ergaenzen(zeilen, bisher)
    schreiben(zeilen)


if __name__ == "__main__":
    main()
