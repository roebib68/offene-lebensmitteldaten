"""Sammelt offene Daten rund um Lebensmittel und hängt neue Zeilen an CSV-Dateien an. Nur Python-Standard, kein Schlüssel nötig.
Aufruf: python sammeln.py [Tage zurück, Standard 7]"""
import csv, datetime as dt, json, pathlib, sys, time, urllib.request as u

HIER = pathlib.Path(__file__).resolve().parent
KOPF = ["nummer", "datum", "titel", "auftraggeber", "land", "frist", "cpv", "adresse"]


def eins(x):
    """TED liefert je Sprache ein Feld, manchmal als Liste: Deutsch zuerst, dann Englisch"""
    if isinstance(x, dict):
        x = x.get("deu") or x.get("eng") or next(iter(x.values()), "")
    if isinstance(x, list):
        x = x[0] if x else ""
    return " ".join(str(x or "").split())


def ted(frage, seite=1):
    d = {"query": frage, "fields": ["publication-number", "publication-date", "notice-title", "buyer-name", "buyer-country", "deadline-receipt-tender-date-lot", "classification-cpv"],
         "limit": 100, "page": seite, "scope": "ALL", "paginationMode": "PAGE_NUMBER"}
    r = u.Request("https://api.ted.europa.eu/v3/notices/search", data=json.dumps(d).encode(), headers={"Content-Type": "application/json", "User-Agent": "offene-lebensmitteldaten"})
    for n in range(3):
        try:
            return json.loads(u.urlopen(r, timeout=60).read())
        except OSError:
            if n == 2:
                raise
            time.sleep(10 * (n + 1))


def main(tage):
    ab = f"{dt.date.today() - dt.timedelta(days=tage):%Y%m%d}"
    for q in json.loads((HIER / "suchen.json").read_text(encoding="utf-8")):
        ziel = HIER / "daten" / f"{q['name']}.csv"
        ziel.parent.mkdir(exist_ok=True)
        alt = list(csv.DictReader(ziel.open(encoding="utf-8", newline=""))) if ziel.exists() else []
        kennt, neu, seite = {x["nummer"] for x in alt}, [], 1
        while True:
            r = ted(f"{q['frage']} AND publication-date >= {ab}", seite)
            for x in r["notices"]:
                nr = x["publication-number"]
                if nr in kennt:
                    continue
                kennt.add(nr)
                neu.append({"nummer": nr, "datum": eins(x.get("publication-date"))[:10], "titel": eins(x.get("notice-title")), "auftraggeber": eins(x.get("buyer-name")), "land": eins(x.get("buyer-country")),
                            "frist": eins(x.get("deadline-receipt-tender-date-lot"))[:10], "cpv": " ".join(sorted(set(x.get("classification-cpv") or []))), "adresse": f"https://ted.europa.eu/de/notice/-/detail/{nr}"})
            if seite * 100 >= r["totalNoticeCount"] or seite >= 20:
                break
            seite += 1
            time.sleep(1)
        with ziel.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, KOPF, lineterminator="\n")
            w.writeheader()
            w.writerows(sorted(alt + neu, key=lambda x: (x["datum"], x["nummer"]), reverse=True))
        print(f"{q['name']}: {len(neu)} neu, {len(alt) + len(neu)} gesamt")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 7)
