# Offene Lebensmitteldaten

Dieses Projekt sammelt einmal am Tag öffentliche Bekanntmachungen rund um Lebensmittel und legt sie als einfache CSV-Dateien ab.

| Datei | Inhalt |
|---|---|
| `daten/ausschreibungen-lebensmittel.csv` | öffentliche Aufträge in Deutschland: Lebensmittel und Verpflegung |
| `daten/ausschreibungen-allergene.csv` | Bekanntmachungen, in denen Allergene oder Kennzeichnung vorkommen |

Selbst ausführen: `python sammeln.py 30` holt die letzten 30 Tage. Neue Suchen kommen in `suchen.json`.

Quelle: [TED, Tenders Electronic Daily](https://ted.europa.eu), Amt für Veröffentlichungen der Europäischen Union. Maßgeblich ist immer die Bekanntmachung dort. Ohne Gewähr auf Vollständigkeit.
