#!/usr/bin/env python3
"""Notifiche automatiche del Gruppo di Preghiera (OneSignal).
Gira ogni ora con GitHub Actions: se a Roma e' l'ora giusta, invia la notifica prevista in notifiche.json.
La chiave OneSignal sta solo nei Secrets di GitHub (ONESIGNAL_API_KEY), mai nel codice."""
import json, os, sys, datetime, urllib.request
from zoneinfo import ZoneInfo
APP_ID = "1dcd9bf9-24d9-49e6-883e-cb0d30fd95cf"
CFG = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "notifiche.json"), encoding="utf-8"))
GIORNI = {"lunedi": 0, "martedi": 1, "mercoledi": 2, "giovedi": 3, "venerdi": 4, "sabato": 5, "domenica": 6}

def pasqua(y):
    a=y%19;b=y//100;c=y%100;d=b//4;e=b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i=c//4;k=c%4
    l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;mo=(h+l-7*m+114)//31;da=(h+l-7*m+114)%31+1
    return datetime.date(y,mo,da)

def ultima_domenica(d):
    return d.weekday()==6 and (d+datetime.timedelta(days=7)).month!=d.month

def da_inviare(now):
    d, h, out = now.date(), now.hour, []
    md = d.strftime("%m-%d")
    spec = [s for s in CFG["speciali"] if s["data"] == md or (s["data"] == "pasqua" and d == pasqua(d.year))]
    for s in spec:
        if s["ora_avviso"] == h: out.append(s)
    for s in CFG["settimanali"]:
        if not s.get("attivo"): continue
        if s["giorno"] != "ogni giorno" and GIORNI[s["giorno"]] != d.weekday(): continue
        if d.month in s.get("salta_mesi", []): continue
        if spec and s["id"] in ("angelus", "udienza"): continue  # nei giorni speciali vale l'avviso speciale
        if s["ora_avviso"] == h: out.append(s)
    mg = CFG["musei_gratis"]
    if mg.get("attivo") and ultima_domenica(d) and md not in mg["escludi"] and d != pasqua(d.year) and mg["ora_avviso"] == h:
        out.append(mg)
    return out

def invia(n, prova=False):
    tit, tes = dict(n["titolo"]), dict(n["testo"])
    tit.setdefault("en", tit["it"]); tes.setdefault("en", tes["it"])
    body = {"app_id": APP_ID, "headings": tit, "contents": tes, "url": CFG["link"],
            "included_segments": ["Total Subscriptions"], "chrome_web_icon": "https://briceatembina-official.github.io/gruppo/icon-192.png"}
    key = os.environ.get("ONESIGNAL_API_KEY", "").strip()
    if prova or not key:
        print("[prova, nessun invio]", json.dumps({"headings": tit["it"], "contents": tes["it"]}, ensure_ascii=False)); return
    req = urllib.request.Request("https://api.onesignal.com/notifications", data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json", "Authorization": "Key " + key}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        print("inviata:", tit["it"], r.status, r.read().decode()[:200])

if __name__ == "__main__":
    args = sys.argv[1:]
    if args and args[0] == "--test":   # invio manuale di prova (pulsante in GitHub)
        invia({"titolo": {"it": "🔔 Prova notifiche del Gruppo", "en": "🔔 Group notifications test"},
               "testo": {"it": "Se leggi questo messaggio, le notifiche automatiche funzionano. 🙏", "en": "If you can read this, automatic notifications work. 🙏"}}); sys.exit()
    if args and args[0] == "--calendario":  # elenco delle prossime notifiche, senza inviare nulla
        t = datetime.datetime.now(ZoneInfo("Europe/Rome")).replace(minute=0, second=0, microsecond=0)
        for _ in range(24 * int(args[1] if len(args) > 1 else 14)):
            for n in da_inviare(t): print(t.strftime("%a %d/%m %H:00"), "→", n["titolo"]["it"])
            t += datetime.timedelta(hours=1)
        sys.exit()
    now = datetime.datetime.now(ZoneInfo("Europe/Rome"))
    todo = da_inviare(now)
    print("Ora di Roma:", now.strftime("%Y-%m-%d %H:%M"), "· notifiche:", len(todo))
    for n in todo: invia(n)
