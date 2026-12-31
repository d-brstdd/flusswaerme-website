# Website Flusswärme am Johanniswehr

Eine ruhige Projektseite mit kurzer Einführung und Dokumenten. Reines HTML und CSS, ohne JavaScript und ohne Build-Schritt. Unabhängig vom Simulationsprojekt.

## Ansehen

    python3 -m http.server 8080

Danach http://localhost:8080 öffnen.

## Aufbau

| Datei oder Ordner | Inhalt |
|---|---|
| `index.html` | alle Texte, die Balken und die Lageskizze (SVG) |
| `stil.css` | Gestaltung, nach Abschnitten geordnet, Farben ganz oben |
| `bilder/` | Foto vom Johanniswehr, Trassenplan |
| `dokumente/` | PDFs und Messreihe zum Herunterladen |
| `werkzeuge/` | Skript für den täglichen Abgleich der Messreihe |
| `schriften/` | IBM Plex Sans und Source Serif 4 mit Lizenzen |

## Häufige Änderungen

- **Dokument ersetzen:** neue Datei unter gleichem Namen in `dokumente/` legen. Seitenzahl in `index.html` prüfen.
- **Dokument ergänzen:** einen `<li>`-Block im Abschnitt `id="dokumente"` kopieren.
- **Interaktive Ansicht verlinken:** im Abschnitt `id="ansicht"` den Satz „Wird vorbereitet“ durch einen Link ersetzen.
- **Datum:** steht im Fuß der Seite.

## Messreihe

`dokumente/Messreihe_Innerste.csv` wird jeden Abend gegen 18:37 Uhr (MEZ) automatisch mit der Messtabelle abgeglichen (`.github/workflows/messreihe.yml`). Anzahl und Zeitraum in `index.html` ändern sich mit. Die aus der Reihe berechneten Werte in `index.html` und den PDFs (verfügbare Leistung, Anteile) ändern sich nicht von selbst, sie haben den Stand 31.12.2026. Die Datei nicht von Hand bearbeiten, Korrekturen gehören in die Tabelle.

- **Einrichten:** Tabelle in Google Drive für alle mit dem Link zum Lesen freigeben. Den Link in GitHub unter Settings, Secrets and variables, Actions als Secret `MESSREIHE_ID` hinterlegen. Der Link gehört nicht in dieses Repository.
- **Sofort abgleichen:** in GitHub unter Actions „Messreihe aktualisieren“ wählen, dann „Run workflow“.
- **Übernommen werden** Zeit, vier Temperaturen, Wetter und Pegelstand. Kopfzeilen und Bemerkungen der Tabelle bleiben außen vor.
- **Automatisch gesetzt werden** die Temperaturdifferenz und der Wasserstand am Pegel Heinde um 13 Uhr, wenn er in der Tabelle fehlt. Das geht bis 30 Tage rückwirkend. Es sind ungeprüfte Rohwerte.
- **Überschriften** der Tabelle nicht umbenennen, daran erkennt das Skript die Spalten.

## Woher die Zahlen stammen

| Angabe | Quelle |
|---|---|
| 15 / 20 MW, rund 80 GWh/a, rund 4.000 Volllaststunden | eigene Projektunterlagen, grobe Schätzung |
| 94–98 % verfügbare Leistung | berechnet aus der eigenen Messreihe vom 18.11. bis 31.12.2026: 20 MW, COP 3,5, Entnahme 1,6 m³/s, mindestens 2 °C und höchstens 1,5 K Abkühlung nach Durchmischung, Abfluss 2,3 bis 4,0 m³/s |
| 10,4 und knapp 70 GWh/a, 15 %, 1.600 Stunden, Zitat | Erläuterungsbericht Kommunale Wärmeplanung Hildesheim, Stand 10.06.2026, S. 63 |
| Wasserstand Pegel Heinde in der Messreihe | NLWKN Pegelonline, www.pegelonline.nlwkn.niedersachsen.de |
| mindestens 2 °C | Seidel, Ostermann, Clausen: Wärmegewinnung aus Flusswasser, Borderstep Institut 2025 |
| Netz von 20 auf 60 km bis 2031 | EVI Hildesheim |
| bis 40 %, bis zu 10 Jahre | Bundesförderung für effiziente Wärmenetze (BEW), BAFA |

## Rechte

- Foto: Johanniswehr
- Trassenplan: Luftbild © GeoBasis-DE/LGLN 2026, CC BY 4.0, bearbeitet
- Lageskizze: eigene Zeichnung
- Schriften: SIL Open Font License 1.1

## Vor der Veröffentlichung

- [ ] Lageskizze prüfen
- [ ] Impressum und Datenschutz prüfen
- [ ] Einverständnis der namentlich genannten Personen
- [ ] Adresse und Telefonnummer auf der Seite und in den PDFs: gewollt?
- [ ] Interaktive Ansicht verlinken oder den Abschnitt entfernen
