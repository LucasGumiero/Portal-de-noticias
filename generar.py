import html, pathlib, urllib.request
import xml.etree.ElementTree as ET
from email.utils import parsedate_to_datetime

NOMBRE = "Noticias al Día"   # cambiá el nombre del sitio
BASE = "https://news.google.com/rss/search?hl=es-419&gl=AR&ceid=AR:es-419&q="
SECCIONES = {"Jujuy": "Jujuy", "Argentina": "Argentina", "Deportes": "deportes+Argentina"}

def leer(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        items = ET.fromstring(r.read()).findall("./channel/item")
    notas = []
    for i in items:
        link = i.findtext("link", "")
        if link.startswith("https://"):
            fecha = parsedate_to_datetime(i.findtext("pubDate"))
            notas.append((fecha, i.findtext("title", ""), link))
    return sorted(notas, reverse=True)[:12]

cuerpo, total = "", 0
for seccion, consulta in SECCIONES.items():
    try:
        notas = leer(BASE + consulta)
    except Exception as error:
        print("No se pudo leer", seccion, error)
        continue
    total += len(notas)
    cuerpo += f"<section><h2>{seccion}</h2>" + "".join(
        f'<article><a href="{html.escape(l)}">{html.escape(t)}</a><small>{f:%d/%m}</small></article>'
        for f, t, l in notas) + "</section>"

if not total:
    raise SystemExit("Sin noticias: se mantiene la versión anterior")

pagina = f"""<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{NOMBRE}</title>
<style>:root{{color-scheme:light dark}}body{{font:17px/1.4 Georgia,serif;max-width:1000px;margin:auto;padding:16px}}
h1{{font-size:2.5rem;border-bottom:4px double}}main{{display:grid;gap:24px;grid-template-columns:repeat(auto-fit,minmax(260px,1fr))}}
article{{border-bottom:1px solid #8886;padding:10px 0}}a{{color:inherit;text-decoration:none}}small{{display:block;opacity:.7}}</style>
<h1>{NOMBRE}</h1><main>{cuerpo}</main>
<p>Titulares vía Google Noticias. Cada enlace lleva a la fuente original.</p></html>"""
pathlib.Path("sitio").mkdir(exist_ok=True)
pathlib.Path("sitio/index.html").write_text(pagina, encoding="utf-8")
