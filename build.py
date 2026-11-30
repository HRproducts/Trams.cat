#!/usr/bin/env python3
"""Genera las páginas estáticas de Trams.cat a partir de public/events.json.

Uso:  python3 build.py

Crea o rehace:
  public/ca/ y public/es/   lista de pruebas y una página por prueba (para Google y para compartir)
  public/ics/ca|es/<id>.ics archivo de calendario de cada prueba
  public/sitemap.xml, public/robots.txt, public/404.html, public/favicon.svg
y rellena las marcas <!--SEO--> e <!--IDX--> de public/index.html.

La dirección de la web sale de site.json. Las imágenes public/og/<id>.jpg y
public/art/<id>.svg las crea og.py (opcional); si no están, se usa public/og.jpg.
Solo usa la biblioteca estándar de Python.
"""
import datetime as dt
import html
import json
import os
import re
import shutil
from urllib.parse import quote

ROOT = os.path.dirname(os.path.abspath(__file__))
PUB = os.path.join(ROOT, "public")
SITE = json.load(open(os.path.join(ROOT, "site.json"), encoding="utf-8"))["url"].rstrip("/")
LANGS = ("ca", "es")

# ---------------------------------------------------------------- textos
# Copiados de la web (objeto T de index.html) más los propios de estas páginas.
TX = {
    "ca": {
        "t_rally": "Ral·li", "t_rallysprint": "Ral·lisprint", "t_historic": "Ral·li d'històrics",
        "t_regularity": "Regularitat", "t_slalom": "Eslàlom", "t_meet": "Trobada o fira",
        "p_free": "Gratis", "p_likely": "Probablement gratis", "p_paid": "De pagament", "p_unknown": "Preu sense confirmar",
        "pd_free": "Ho confirma l'organitzador o la font.",
        "whyRoad": "Es fa per carretera: normalment es pot mirar gratis des de les zones de públic. No ho hem pogut confirmar amb l'organitzador.",
        "whyOpen": "Es fa en un espai obert i no consta cap entrada. No ho hem pogut confirmar amb l'organitzador.",
        "whyMeet": "Les trobades de clàssics solen ser d'accés lliure per mirar. Els preus que veuràs són per inscriure-hi un vehicle.",
        "whyUnk": "Consulta l'organitzador abans d'anar-hi.",
        "pl_road": "Per carretera", "pl_urban": "Carrer o espai obert", "pl_circuit": "Circuit", "pl_tbc": "Lloc per confirmar",
        "lPrice": "Entrada per al públic", "lWhere": "On", "lTime": "Horari", "lEntry": "Per participar", "lOrg": "Organitza",
        "dir": "Com arribar-hi", "ics": "Calendari (.ics)", "src": "Font de la informació", "checked": "revisat el {d}",
        "lLinks": "Webs, xarxes i fotos", "lk_web": "Web oficial", "lk_ig": "Instagram", "lk_fb": "Facebook",
        "lk_x": "X (Twitter)", "lk_yt": "YouTube", "lk_photos": "Fotos oficials", "lk_doc": "Informació",
        "lk_tickets": "Entrades", "lk_form": "Inscripció", "lk_gphotos": "Fotos d'altres edicions",
        "artCap": "Il·lustració orientativa", "provNote": "Data provisional: encara no està confirmada oficialment.",
        "gSafe": "Si vas a veure un ral·li",
        "s1": "Arriba d'hora: les carreteres dels trams es tanquen abans de la primera passada.",
        "s2": "Mira-ho només des de les zones de públic marcades, mai a l'exterior d'una corba ni en un lloc més baix que la carretera.",
        "s3": "Fes cas dels comissaris: si el públic està mal situat, el tram es pot endarrerir o anul·lar.",
        "s4": "Aparca sense tallar camins ni accessos i endú-te les escombraries.",
        "s5": "Confirma els horaris amb l'organitzador: poden canviar a última hora.",
        "foot1": "Trams.cat · Projecte independent, sense relació oficial amb les federacions ni amb els organitzadors.",
        "foot2": "Confirma sempre la informació amb l'organitzador abans d'anar-hi.",
        # propios de las páginas estáticas
        "all": "Totes les proves", "seeMap": "Veure-ho al mapa", "openMap": "Obrir el mapa",
        "more": "Altres proves properes", "past": "Aquesta prova ja s'ha fet. Mira les properes a la llista.",
        "calTitle": "Calendari de ral·lis i motor a Catalunya",
        "calLead": "{n} proves programades: ral·lis, ral·lisprints, regularitat, eslàloms i trobades de clàssics. Amb la data, el lloc i si són gratis o de pagament.",
        "calNone": "Ara mateix no hi ha cap prova programada.",
        "updated": "Última revisió: {d}.", "home": "Ral·lis i motor a Catalunya: mapa i calendari",
        "nfT": "No hem trobat aquesta pàgina", "nfP": "Pot ser que la prova ja s'hagi fet o que l'enllaç estigui malament.",
        "langLabel": "Idioma", "og": "ca_ES",
    },
    "es": {
        "t_rally": "Rally", "t_rallysprint": "Rallysprint", "t_historic": "Rally de históricos",
        "t_regularity": "Regularidad", "t_slalom": "Eslalon", "t_meet": "Concentración o feria",
        "p_free": "Gratis", "p_likely": "Probablemente gratis", "p_paid": "De pago", "p_unknown": "Precio sin confirmar",
        "pd_free": "Lo confirma el organizador o la fuente.",
        "whyRoad": "Se hace por carretera: normalmente se puede ver gratis desde las zonas de público. No lo hemos podido confirmar con el organizador.",
        "whyOpen": "Se hace en un espacio abierto y no consta ninguna entrada. No lo hemos podido confirmar con el organizador.",
        "whyMeet": "Las concentraciones de clásicos suelen ser de acceso libre para mirar. Los precios que verás son para inscribir un vehículo.",
        "whyUnk": "Consulta al organizador antes de ir.",
        "pl_road": "Por carretera", "pl_urban": "Calle o espacio abierto", "pl_circuit": "Circuito", "pl_tbc": "Lugar por confirmar",
        "lPrice": "Entrada para el público", "lWhere": "Dónde", "lTime": "Horario", "lEntry": "Para participar", "lOrg": "Organiza",
        "dir": "Cómo llegar", "ics": "Calendario (.ics)", "src": "Fuente de la información", "checked": "revisado el {d}",
        "lLinks": "Webs, redes y fotos", "lk_web": "Web oficial", "lk_ig": "Instagram", "lk_fb": "Facebook",
        "lk_x": "X (Twitter)", "lk_yt": "YouTube", "lk_photos": "Fotos oficiales", "lk_doc": "Información",
        "lk_tickets": "Entradas", "lk_form": "Inscripción", "lk_gphotos": "Fotos de otras ediciones",
        "artCap": "Ilustración orientativa", "provNote": "Fecha provisional: aún no está confirmada oficialmente.",
        "gSafe": "Si vas a ver un rally",
        "s1": "Llega con tiempo: las carreteras de los tramos se cierran antes de la primera pasada.",
        "s2": "Míralo solo desde las zonas de público señalizadas, nunca en el exterior de una curva ni en un lugar más bajo que la carretera.",
        "s3": "Haz caso a los comisarios: si el público está mal situado, el tramo se puede retrasar o anular.",
        "s4": "Aparca sin cortar caminos ni accesos y llévate la basura.",
        "s5": "Confirma los horarios con el organizador: pueden cambiar a última hora.",
        "foot1": "Trams.cat · Proyecto independiente, sin relación oficial con las federaciones ni con los organizadores.",
        "foot2": "Confirma siempre la información con el organizador antes de ir.",
        "all": "Todas las pruebas", "seeMap": "Verlo en el mapa", "openMap": "Abrir el mapa",
        "more": "Otras pruebas próximas", "past": "Esta prueba ya se ha celebrado. Mira las próximas en la lista.",
        "calTitle": "Calendario de rallyes y motor en Catalunya",
        "calLead": "{n} pruebas programadas: rallyes, rallysprints, regularidad, eslálones y concentraciones de clásicos. Con la fecha, el lugar y si son gratis o de pago.",
        "calNone": "Ahora mismo no hay ninguna prueba programada.",
        "updated": "Última revisión: {d}.", "home": "Rallyes y motor en Catalunya: mapa y calendario",
        "nfT": "No hemos encontrado esta página", "nfP": "Puede que la prueba ya se haya celebrado o que el enlace esté mal.",
        "langLabel": "Idioma", "og": "es_ES",
    },
}

MON = {"ca": ["gener", "febrer", "març", "abril", "maig", "juny", "juliol", "agost", "setembre", "octubre", "novembre", "desembre"],
       "es": ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]}
MS = {"ca": ["gen.", "febr.", "març", "abr.", "maig", "juny", "jul.", "ag.", "set.", "oct.", "nov.", "des."],
      "es": ["ene.", "feb.", "mar.", "abr.", "may.", "jun.", "jul.", "ago.", "sept.", "oct.", "nov.", "dic."]}
WD = {"ca": ["dilluns", "dimarts", "dimecres", "dijous", "divendres", "dissabte", "diumenge"],
      "es": ["lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo"]}
WS = {"ca": ["dl.", "dt.", "dc.", "dj.", "dv.", "ds.", "dg."], "es": ["lun.", "mar.", "mié.", "jue.", "vie.", "sáb.", "dom."]}
PROV = {"08": "Barcelona", "17": "Girona", "25": "Lleida", "43": "Tarragona"}
LINK_ICON = {"web": "globe", "ig": "camera", "fb": "users", "x": "at", "yt": "play", "photos": "image",
             "doc": "file", "tickets": "ticket", "form": "pen"}
TYPE_ICON = {"rally": "flag", "rallysprint": "bolt", "historic": "car", "regularity": "watch", "slalom": "cone", "meet": "users"}

esc = lambda s: html.escape(str(s), quote=True)


def t(lang, key, **kw):
    s = TX[lang][key]
    for k, v in kw.items():
        s = s.replace("{" + k + "}", str(v))
    return s


def pd(s):
    return dt.date.fromisoformat(s)


def cap(s):
    return s[:1].upper() + s[1:]


def de_m(lang, m):
    if lang == "ca":
        return ("d'" if MON["ca"][m][0] in "aeiou" else "de ") + MON["ca"][m]
    return "de " + MON["es"][m]


def f_day(lang, s):
    d = pd(s)
    return f"{WD[lang][d.weekday()]} {d.day} {de_m(lang, d.month - 1)} de {d.year}"


def f_range(lang, e):
    if e["start"] == e["end"]:
        return f_day(lang, e["start"])
    a, b = pd(e["start"]), pd(e["end"])
    same = a.month == b.month
    if lang == "ca":
        v1 = lambda n: n in (1, 11)
        de = "de l'" if v1(a.day) else "del "
        al = "a l'" if v1(b.day) else "al "
        if same:
            return f"{de}{a.day} {al}{b.day} {de_m('ca', b.month - 1)} de {b.year}"
        return f"{de}{a.day} {de_m('ca', a.month - 1)} {al}{b.day} {de_m('ca', b.month - 1)} de {b.year}"
    if same:
        return f"del {a.day} al {b.day} de {MON['es'][b.month - 1]} de {b.year}"
    return f"del {a.day} de {MON['es'][a.month - 1]} al {b.day} de {MON['es'][b.month - 1]} de {b.year}"


def f_short(lang, e):
    a, b = pd(e["start"]), pd(e["end"])
    if e["start"] == e["end"]:
        return f"{a.day} {MS[lang][a.month - 1]} {a.year}"
    if a.month == b.month:
        return f"{a.day}–{b.day} {MS[lang][b.month - 1]} {b.year}"
    return f"{a.day} {MS[lang][a.month - 1]}–{b.day} {MS[lang][b.month - 1]} {b.year}"


def f_checked(lang, s):
    d = pd(s)
    return f"{d.day} {MS[lang][d.month - 1]} {d.year}"


def ok_url(u):
    return u if isinstance(u, str) and u.startswith("https://") else ""


def dest(e):
    return f"{e['venue']}, {e['town']}" if e.get("venue") else f"{e['town']}, Catalunya"


def why(lang, e):
    if e.get("priceWhy"):
        return e["priceWhy"][lang]
    p = e["price"]
    if p == "likely":
        return t(lang, "whyMeet") if e["type"] == "meet" else t(lang, "whyRoad") if e["place"] == "road" else t(lang, "whyOpen")
    if p == "unknown":
        return t(lang, "whyUnk")
    if p == "free":
        return t(lang, "pd_free")
    return ""


def price_text(lang, e):
    s = t(lang, "p_" + e["price"])
    if e["price"] == "paid" and e.get("priceNote"):
        s += " · " + e["priceNote"][lang]
    return s


def page_path(lang, e):
    return f"/{lang}/{e['id']}/"


def add_days(s, n):
    return (pd(s) + dt.timedelta(days=n)).isoformat()


def has(path):
    return os.path.exists(os.path.join(PUB, path.lstrip("/")))


def og_image(e):
    return f"/og/{e['id']}.jpg" if has(f"/og/{e['id']}.jpg") else "/og.jpg"


# ---------------------------------------------------------------- iconos
INDEX = open(os.path.join(PUB, "index.html"), encoding="utf-8").read()
SYMBOLS = {m.group(1): m.group(0) for m in re.finditer(r'<symbol id="i-([\w-]+)"[^>]*>.*?</symbol>', INDEX, flags=re.S)}
LOGO = re.search(r'<svg class="logo".*?</svg>', INDEX, flags=re.S).group(0)


def sprite(names):
    return ('<svg width="0" height="0" style="position:absolute" aria-hidden="true">'
            + "".join(SYMBOLS[n] for n in names if n in SYMBOLS) + "</svg>")


def icon(n):
    return f'<svg class="i" aria-hidden="true"><use href="#i-{n}"/></svg>'


# ---------------------------------------------------------------- piezas comunes
def head(lang, title, desc, path, image, alts=None, extra=""):
    url = SITE + path
    alt_tags = ""
    if alts:
        alt_tags = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{p}">' for l, p in alts.items())
        alt_tags += f'<link rel="alternate" hreflang="x-default" href="{SITE}{alts["ca"]}">'
    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">{alt_tags}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Trams.cat">
<meta property="og:title" content="{esc(title.replace(' | Trams.cat', ''))}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}{image}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{TX[lang]['og']}">
<meta name="twitter:card" content="summary_large_image">
<link rel="preload" href="/assets/fonts/barlow-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="/assets/site.css">
{extra}</head>
"""


def topbar(lang, self_path, other_path, show_lang=True):
    other = "es" if lang == "ca" else "ca"
    paths = {lang: self_path, other: other_path}
    sw = (f'<nav class="lang" aria-label="{esc(t(lang, "langLabel"))}">'
          + "".join(f'<a href="{paths[l]}" lang="{l}" hreflang="{l}"{" aria-current=" + chr(34) + "page" + chr(34) if l == lang else ""}>'
                    f'{l.upper()}</a>' for l in LANGS) + "</nav>") if show_lang else ""
    return (f'<header class="top"><div class="wrap"><a class="brand" href="/?lang={lang}" aria-label="Trams.cat">'
            f'{LOGO}<span class="bt">Trams<span>.cat</span></span></a>{sw}</div></header>')


def footer(lang):
    return (f'<footer><div class="wrap"><p>{esc(t(lang, "foot1"))}</p><p>{esc(t(lang, "foot2"))}</p>'
            f'<p class="idx"><a href="/ca/">Totes les proves</a><a href="/es/">Todas las pruebas</a>'
            f'<a href="/?lang={lang}">{esc(t(lang, "openMap"))}</a></p></div></footer>')


PAST_JS = ("<script>(function(){var d=new Date(),p=function(n){return(n<10?'0':'')+n},"
           "t=d.getFullYear()+'-'+p(d.getMonth()+1)+'-'+p(d.getDate());"
           "document.querySelectorAll('[data-end]').forEach(function(el){if(el.getAttribute('data-end')<t){"
           "if(el.hasAttribute('data-past'))el.hidden=false;else el.hidden=true}});"
           "document.querySelectorAll('[data-month]').forEach(function(g){if(!g.querySelector('li:not([hidden])'))g.hidden=true})"
           "})()</script>")


def tile(lang, e):
    a, b = pd(e["start"]), pd(e["end"])
    multi = e["start"] != e["end"]
    wd = f"{WS[lang][a.weekday()]}–{WS[lang][b.weekday()]}" if multi else WS[lang][a.weekday()]
    d = f"{a.day}–{b.day}" if multi else str(a.day)
    m = MS[lang][a.month - 1] if a.month == b.month else f"{MS[lang][a.month - 1]}–{MS[lang][b.month - 1]}"
    return (f'<span class="tile" aria-hidden="true"><span class="wd">{esc(wd)}</span>'
            f'<span class="d{" r" if multi else ""}">{esc(d)}</span><span class="m">{esc(m)}</span></span>')


def item(lang, e):
    meta = f"{t(lang, 't_' + e['type'])} · {e['town']}"
    prov = (f'<span class="tag st-prov">{esc(t(lang, "provNote").split(":")[0])}</span>'
            if e["status"] == "provisional" else "")
    return (f'<li data-end="{e["end"]}"><a class="card" href="{page_path(lang, e)}">{tile(lang, e)}'
            f'<span class="ct"><span class="ttl">{esc(e["name"][lang])}</span>'
            f'<span class="meta">{esc(meta)}</span>'
            f'<span class="tags"><span class="tag pr-{e["price"]}"><span class="dot"></span>'
            f'{esc(price_text(lang, e))}</span>{prov}</span></span></a></li>')


# ---------------------------------------------------------------- datos estructurados
def event_ld(lang, e):
    web = next((l["url"] for l in e.get("links", []) if l["k"] == "web" and ok_url(l["url"])), ok_url(e.get("src")))
    ld = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": e["name"][lang],
        "description": e["desc"][lang],
        "startDate": e["start"],
        "endDate": e["end"],
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "inLanguage": lang,
        "url": SITE + page_path(lang, e),
        "image": [SITE + og_image(e)],
        "location": {
            "@type": "Place",
            "name": e.get("venue") or e["town"],
            "address": {"@type": "PostalAddress", "addressLocality": e["town"],
                        "addressRegion": "Catalunya", "addressCountry": "ES"},
            "geo": {"@type": "GeoCoordinates", "latitude": e["lat"], "longitude": e["lon"]},
        },
    }
    if e.get("org"):
        ld["organizer"] = {"@type": "Organization", "name": e["org"]}
        if web:
            ld["organizer"]["url"] = web
    if e["price"] == "free":
        ld["isAccessibleForFree"] = True
        ld["offers"] = {"@type": "Offer", "price": 0, "priceCurrency": "EUR", "url": SITE + page_path(lang, e)}
    elif e["price"] == "paid" and e.get("priceNote"):
        m = re.search(r"(\d+(?:[.,]\d+)?)", e["priceNote"]["es"])
        if m:
            tickets = next((l["url"] for l in e.get("links", []) if l["k"] == "tickets" and ok_url(l["url"])), web)
            ld["offers"] = {"@type": "Offer", "price": float(m.group(1).replace(",", ".")), "priceCurrency": "EUR",
                            "url": tickets or SITE + page_path(lang, e)}
    return '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>"


# ---------------------------------------------------------------- calendario .ics
def fold(line):
    out, cur = [], b""
    for ch in line:
        c = ch.encode("utf-8")
        if len(cur) + len(c) > (75 if not out else 74):
            out.append(cur.decode("utf-8"))
            cur = b""
        cur += c
    out.append(cur.decode("utf-8"))
    return "\r\n ".join(out)


def ics(lang, e):
    stamp = (e.get("checked") or e["start"]).replace("-", "") + "T000000Z"
    f = lambda s: str(s).replace("\\", "\\\\").replace(";", "\\;").replace(",", "\\,").replace("\n", "\\n")
    desc = e["desc"][lang] + ("\n" + ok_url(e.get("src")) if ok_url(e.get("src")) else "")
    lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//Trams.cat//" + lang.upper(), "CALSCALE:GREGORIAN",
             "METHOD:PUBLISH", "BEGIN:VEVENT", f"UID:{e['id']}@trams.cat", f"DTSTAMP:{stamp}",
             f"DTSTART;VALUE=DATE:{e['start'].replace('-', '')}",
             f"DTEND;VALUE=DATE:{add_days(e['end'], 1).replace('-', '')}",
             f"SUMMARY:{f(e['name'][lang])}", f"LOCATION:{f(dest(e))}", f"DESCRIPTION:{f(desc)}",
             f"URL:{SITE}{page_path(lang, e)}", "END:VEVENT", "END:VCALENDAR"]
    return "\r\n".join(fold(l) for l in lines) + "\r\n"


# ---------------------------------------------------------------- página de cada prueba
def event_page(lang, e, upcoming):
    other = "es" if lang == "ca" else "ca"
    name = e["name"][lang]
    title = f"{name} · {f_short(lang, e)} · {e['town']} | Trams.cat"
    desc = f"{cap(f_range(lang, e))}, {dest(e)}. {price_text(lang, e)}. {e['desc'][lang]}"
    if len(desc) > 158:
        desc = desc[:155].rsplit(" ", 1)[0] + "…"
    alts = {"ca": page_path("ca", e), "es": page_path("es", e)}
    q = lambda s: quote(s, safe="")
    url = SITE + page_path(lang, e)
    gcal = ("https://calendar.google.com/calendar/render?action=TEMPLATE&text=" + q(name)
            + f"&dates={e['start'].replace('-', '')}/{add_days(e['end'], 1).replace('-', '')}"
            + "&location=" + q(dest(e)) + "&details=" + q(e["desc"][lang] + "\n" + url))
    share = f"{name} · {cap(f_range(lang, e))} · {dest(e)}\n{url}"
    w = why(lang, e)
    rows = [
        ("ticket", t(lang, "lPrice"), f'<span class="tag pr-{e["price"]}"><span class="dot"></span>{esc(price_text(lang, e))}</span>'
         + (f'<p class="note">{esc(w)}</p>' if w else "")),
        ("pin", t(lang, "lWhere"), f'<b>{esc(dest(e) if e.get("venue") else e["town"])}</b> <span class="mut">· {esc(PROV.get(e["prov"], ""))}</span>'
         f'<br><span class="mut">{esc(t(lang, "pl_" + e["place"]))}</span>'),
    ]
    if e.get("time"):
        rows.append(("clock", t(lang, "lTime"), esc(e["time"][lang])))
    if e.get("entry"):
        rows.append(("flag", t(lang, "lEntry"), esc(e["entry"][lang])))
    if e.get("org"):
        rows.append(("users", t(lang, "lOrg"), esc(e["org"])))
    rows_html = "".join(f'<div class="row">{icon(i)}<div><span class="lab">{esc(l)}</span><div>{v}</div></div></div>' for i, l, v in rows)

    links = [l for l in e.get("links", []) if ok_url(l.get("url")) and l.get("k") in LINK_ICON]
    lk = "".join(
        f'<a class="lnk" href="{esc(l["url"])}" target="_blank" rel="noopener">{icon(LINK_ICON[l["k"]])}'
        f'<span>{esc(l["label"][lang] if l.get("label") and l["label"].get(lang) else t(lang, "lk_" + l["k"]))}</span></a>'
        for l in links)
    lk += (f'<a class="lnk wide" href="https://www.google.com/search?tbm=isch&amp;q={q(e.get("photoQ") or name)}" '
           f'target="_blank" rel="noopener">{icon("image")}<span>{esc(t(lang, "lk_gphotos"))}</span></a>')

    safety = ""
    if e["type"] in ("rally", "historic") and e["place"] == "road":
        safety = (f'<section class="safe"><h2>{icon("shield")}{esc(t(lang, "gSafe"))}</h2><ol>'
                  + "".join(f"<li>{esc(t(lang, 's' + str(i)))}</li>" for i in range(1, 6)) + "</ol></section>")

    src = ok_url(e.get("src"))
    src_html = (f'<a href="{esc(src)}" target="_blank" rel="noopener">{esc(e.get("srcName") or src)} {icon("ext")}</a>'
                if src else esc(e.get("srcName") or ""))
    checked = e.get("checked")
    art = (f'<figure class="art"><img src="/art/{e["id"]}.svg" alt="" width="600" height="240">'
           f'<figcaption>{esc(t(lang, "artCap"))}</figcaption></figure>') if has(f"/art/{e['id']}.svg") else ""

    others = [x for x in upcoming if x["id"] != e["id"] and x["end"] >= e["start"]][:4]
    if len(others) < 4:
        others += [x for x in upcoming if x["id"] != e["id"] and x not in others][: 4 - len(others)]
    more = (f'<section class="more"><h2>{esc(t(lang, "more"))}</h2><ul class="evs">'
            + "".join(item(lang, x) for x in others) + "</ul></section>") if others else ""

    body = f"""<body>
{sprite(['flag', 'bolt', 'watch', 'car', 'cone', 'users', 'pin', 'clock', 'ticket', 'nav', 'cal', 'down', 'msg', 'globe', 'camera', 'at', 'play', 'image', 'file', 'pen', 'ext', 'shield', 'info', 'chevL'])}
{topbar(lang, page_path(lang, e), page_path(other, e))}
<main class="wrap page">
<a class="back" href="/{lang}/">{icon('chevL')}{esc(t(lang, 'all'))}</a>
<article>
{art}
<p class="kind">{icon(TYPE_ICON[e['type']])}{esc(t(lang, 't_' + e['type']))}</p>
<h1>{esc(name)}</h1>
<p class="when"><b>{esc(cap(f_range(lang, e)))}</b> · {esc(e['town'])}</p>
<p class="warn past" data-end="{e['end']}" data-past hidden>{icon('info')}<span>{esc(t(lang, 'past'))}</span></p>
{f'<p class="warn">{icon("info")}<span>{esc(t(lang, "provNote"))}</span></p>' if e['status'] == 'provisional' else ''}
<p class="desc">{esc(e['desc'][lang])}</p>
<div class="acts">
<a class="btn pri" href="/?lang={lang}#{e['id']}">{icon('pin')}{esc(t(lang, 'seeMap'))}</a>
<a class="btn" href="https://www.google.com/maps/dir/?api=1&amp;destination={q(dest(e))}" target="_blank" rel="noopener">{icon('nav')}{esc(t(lang, 'dir'))}</a>
<a class="btn" href="{esc(gcal)}" target="_blank" rel="noopener">{icon('cal')}Google Calendar</a>
<a class="btn" href="/ics/{lang}/{e['id']}.ics" rel="nofollow">{icon('down')}{esc(t(lang, 'ics'))}</a>
<a class="btn" href="https://wa.me/?text={q(share)}" target="_blank" rel="noopener">{icon('msg')}WhatsApp</a>
</div>
<div class="rows">{rows_html}</div>
<section class="links"><h2>{esc(t(lang, 'lLinks'))}</h2><div class="lgrid">{lk}</div></section>
{safety}
<p class="src">{esc(t(lang, 'src'))}: {src_html}{' · ' + esc(t(lang, 'checked', d=f_checked(lang, checked))) if checked else ''}</p>
</article>
{more}
</main>
{footer(lang)}
{PAST_JS}
</body>
</html>
"""
    return head(lang, title, desc, page_path(lang, e), og_image(e), alts, event_ld(lang, e) + "\n") + body


# ---------------------------------------------------------------- lista por idioma
def list_page(lang, events, checked):
    other = "es" if lang == "ca" else "ca"
    title = f"{t(lang, 'calTitle')} | Trams.cat"
    desc = t(lang, "calLead", n=len(events))
    groups, order = {}, []
    for e in events:
        k = e["start"][:7]
        if k not in groups:
            groups[k] = []
            order.append(k)
        groups[k].append(e)
    secs = ""
    for k in order:
        y, m = map(int, k.split("-"))
        secs += (f'<section class="month" data-month="{k}"><h2>{esc(cap(MON[lang][m - 1]))} {y}</h2><ul class="evs">'
                 + "".join(item(lang, e) for e in groups[k]) + "</ul></section>")
    if not events:
        secs = f'<p class="empty">{esc(t(lang, "calNone"))}</p>'
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": t(lang, "calTitle"),
          "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": SITE + page_path(lang, e)}
                              for i, e in enumerate(events)]}
    ld_tag = '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False).replace("</", "<\\/") + "</script>\n"
    body = f"""<body>
{sprite(['chevL', 'pin'])}
{topbar(lang, f'/{lang}/', f'/{other}/')}
<main class="wrap page">
<h1>{esc(t(lang, 'calTitle'))}</h1>
<p class="lead">{esc(desc)}</p>
<div class="acts"><a class="btn pri" href="/?lang={lang}">{icon('pin')}{esc(t(lang, 'openMap'))}</a></div>
{secs}
{f'<p class="src">{esc(t(lang, "updated", d=f_checked(lang, checked)))}</p>' if checked else ''}
</main>
{footer(lang)}
{PAST_JS}
</body>
</html>
"""
    return head(lang, title, desc, f"/{lang}/", "/og.jpg", {"ca": "/ca/", "es": "/es/"}, ld_tag) + body


def not_found():
    return f"""<!DOCTYPE html>
<html lang="ca">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>404 · Trams.cat</title>
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/assets/fonts.css">
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
{topbar('ca', '/', '/', show_lang=False)}
<main class="wrap page nf">
<h1>{esc(t('ca', 'nfT'))}</h1>
<p class="lead">{esc(t('ca', 'nfP'))}</p>
<p class="lead" lang="es">{esc(t('es', 'nfT'))}. {esc(t('es', 'nfP'))}</p>
<div class="acts"><a class="btn pri" href="/">{esc(t('ca', 'openMap'))} · {esc(t('es', 'openMap'))}</a>
<a class="btn" href="/ca/">Totes les proves</a><a class="btn" href="/es/">Todas las pruebas</a></div>
</main>
</body>
</html>
"""


# ---------------------------------------------------------------- portada (index.html)
def fill(html_text, mark, content):
    pat = re.compile(r"<!--" + mark + r"-->.*?<!--/" + mark + r"-->", flags=re.S)
    assert len(pat.findall(html_text)) == 1, mark
    return pat.sub(lambda _: f"<!--{mark}-->{content}<!--/{mark}-->", html_text)


def home_seo():
    desc = re.search(r'<meta name="description" content="([^"]*)">', INDEX).group(1)
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": "Trams.cat", "url": SITE + "/",
          "inLanguage": ["ca", "es"], "description": desc}
    return ("\n"
            f'<link rel="canonical" href="{SITE}/">\n'
            '<link rel="icon" href="/favicon.svg" type="image/svg+xml">\n'
            '<meta property="og:type" content="website">\n'
            '<meta property="og:site_name" content="Trams.cat">\n'
            '<meta property="og:title" content="Trams.cat · Ral·lis i motor a Catalunya">\n'
            f'<meta property="og:description" content="{esc(desc)}">\n'
            f'<meta property="og:url" content="{SITE}/">\n'
            f'<meta property="og:image" content="{SITE}/og.jpg">\n'
            '<meta property="og:image:width" content="1200">\n'
            '<meta property="og:image:height" content="630">\n'
            '<meta property="og:locale" content="ca_ES">\n'
            '<meta property="og:locale:alternate" content="es_ES">\n'
            '<meta name="twitter:card" content="summary_large_image">\n'
            '<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>\n")


HOME_IDX = ('<p class="idx"><a href="/ca/">Totes les proves, en llista</a>'
            '<a href="/es/">Todas las pruebas, en lista</a></p>')


# ---------------------------------------------------------------- todo junto
def main():
    data = json.load(open(os.path.join(PUB, "events.json"), encoding="utf-8"))
    checked = data.get("checked", "")
    events = sorted([e for e in data["events"] if e.get("id") and e.get("start") and e.get("end")],
                    key=lambda e: (e["start"], e["name"]["ca"]))
    ids = [e["id"] for e in events]
    assert len(ids) == len(set(ids)), "ids repetidos"
    for e in events:
        assert re.fullmatch(r"[a-z0-9-]+", e["id"]), e["id"]

    for d in ("ca", "es", "ics"):
        shutil.rmtree(os.path.join(PUB, d), ignore_errors=True)

    for lang in LANGS:
        os.makedirs(os.path.join(PUB, lang), exist_ok=True)
        os.makedirs(os.path.join(PUB, "ics", lang), exist_ok=True)
        with open(os.path.join(PUB, lang, "index.html"), "w", encoding="utf-8") as f:
            f.write(list_page(lang, events, checked))
        for e in events:
            p = os.path.join(PUB, lang, e["id"])
            os.makedirs(p, exist_ok=True)
            with open(os.path.join(p, "index.html"), "w", encoding="utf-8") as f:
                f.write(event_page(lang, e, events))
            with open(os.path.join(PUB, "ics", lang, e["id"] + ".ics"), "w", encoding="utf-8", newline="") as f:
                f.write(ics(lang, e))

    # sitemap y robots
    urls = [f"<url><loc>{SITE}/</loc>{f'<lastmod>{checked}</lastmod>' if checked else ''}</url>"]
    for lang in LANGS:
        urls.append(f'<url><loc>{SITE}/{lang}/</loc>{f"<lastmod>{checked}</lastmod>" if checked else ""}'
                    f'<xhtml:link rel="alternate" hreflang="ca" href="{SITE}/ca/"/>'
                    f'<xhtml:link rel="alternate" hreflang="es" href="{SITE}/es/"/></url>')
    for e in events:
        for lang in LANGS:
            lm = e.get("checked") or checked
            urls.append(f"<url><loc>{SITE}{page_path(lang, e)}</loc>{f'<lastmod>{lm}</lastmod>' if lm else ''}"
                        f'<xhtml:link rel="alternate" hreflang="ca" href="{SITE}{page_path("ca", e)}"/>'
                        f'<xhtml:link rel="alternate" hreflang="es" href="{SITE}{page_path("es", e)}"/></url>')
    with open(os.path.join(PUB, "sitemap.xml"), "w", encoding="utf-8") as f:
        f.write('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">\n'
                + "\n".join(urls) + "\n</urlset>\n")
    with open(os.path.join(PUB, "robots.txt"), "w", encoding="utf-8") as f:
        f.write(f"User-agent: *\nDisallow: /ics/\n\nSitemap: {SITE}/sitemap.xml\n")
    with open(os.path.join(PUB, "404.html"), "w", encoding="utf-8") as f:
        f.write(not_found())
    with open(os.path.join(PUB, "favicon.svg"), "w", encoding="utf-8") as f:
        f.write(LOGO.replace('class="logo" ', 'xmlns="http://www.w3.org/2000/svg" ')
                .replace(' aria-hidden="true"', "").replace("var(--acc)", "#d7191c"))

    idx = fill(INDEX, "SEO", home_seo())
    idx = fill(idx, "IDX", HOME_IDX)
    with open(os.path.join(PUB, "index.html"), "w", encoding="utf-8") as f:
        f.write(idx)
    print(f"OK: {len(events)} pruebas, {len(events) * 2} páginas, web {SITE}")


if __name__ == "__main__":
    main()
