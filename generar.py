import html, pathlib, re, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime

NOMBRE = "Noticias al Día"   # cambiá el nombre
FUENTE = "TodoJujuy"
BASE = "https://www.todojujuy.com/rss/pages/"
SECCIONES = {"Jujuy": "jujuy", "País": "pais", "Política": "politica", "Policiales": "policiales",
             "Deportes": "deportes", "Mundo": "mundo", "Espectáculos": "espectaculos"}
e = html.escape

def limpiar(texto):
    return html.unescape(re.sub(r"<[^>]+>", "", texto or "")).strip()

def leer(archivo):
    pedido = urllib.request.Request(BASE + archivo + ".xml", headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(pedido, timeout=30) as r:
        items = ET.fromstring(r.read()).findall("./channel/item")
    notas = []
    for i in items:
        link = i.findtext("link", "").strip()
        foto = i.find("enclosure")
        if link.startswith("https://"):
            notas.append(dict(link=link, titulo=limpiar(i.findtext("title")),
                resumen=limpiar(i.findtext("description")),
                foto="" if foto is None else foto.get("url", ""),
                fecha=parsedate_to_datetime(i.findtext("pubDate"))))
    return sorted(notas, key=lambda n: n["fecha"], reverse=True)

def tarjeta(n, clase="", resumen=False):
    img = f'<img src="{e(n["foto"])}" alt="" loading="lazy">' if n["foto"] else ""
    texto = f'<p>{e(n["resumen"])}</p>' if resumen else ""
    return (f'<a class="nota {clase}" href="{e(n["link"])}" target="_blank" rel="noopener">{img}'
            f'<h3>{e(n["titulo"])}</h3>{texto}<small>{FUENTE} · {n["fecha"]:%d/%m %H:%M}</small></a>')

datos = {}
for nombre, archivo in SECCIONES.items():
    try:
        notas = leer(archivo)
        if notas:
            datos[nombre] = notas
    except Exception as error:
        print("No se pudo leer", nombre, error)
if not datos:
    raise SystemExit("Sin noticias: se mantiene la versión anterior")

todas = {n["link"]: n for lista in datos.values() for n in lista}
recientes = sorted(todas.values(), key=lambda n: n["fecha"], reverse=True)
principal = next((n for n in recientes if n["foto"]), recientes[0])
otras = [n for n in recientes if n is not principal][:4]

menu = "".join(f'<a href="#s{i}">{e(s)}</a>' for i, s in enumerate(datos))
cuerpo = (f'<div class="portada">{tarjeta(principal, "grande", True)}'
          f'<div class="grilla dos">{"".join(map(tarjeta, otras))}</div></div>')
for i, (seccion, notas) in enumerate(datos.items()):
    cuerpo += f'<h2 id="s{i}">{e(seccion)}</h2><div class="grilla">{"".join(map(tarjeta, notas[:8]))}</div>'

ahora = datetime.now(timezone(timedelta(hours=-3)))
pagina = f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{e(NOMBRE)}</title>
<style>
*{{box-sizing:border-box}}body{{margin:0;font-family:Arial,sans-serif;background:#fff;color:#151515}}
header{{text-align:center;padding:14px}}h1{{margin:0;font:900 clamp(2rem,7vw,3.6rem) Georgia,serif}}
nav{{position:sticky;top:0;background:#0b3d91;display:flex;gap:22px;padding:12px 16px;overflow-x:auto;justify-content:safe center}}
nav a{{color:#fff;font-weight:bold;text-decoration:none;white-space:nowrap}}
main{{max-width:1180px;margin:auto;padding:16px}}
.portada{{display:grid;grid-template-columns:3fr 2fr;gap:24px}}
.grilla{{display:grid;grid-template-columns:repeat(4,1fr);gap:22px}}.dos{{grid-template-columns:1fr 1fr;align-content:start}}
.nota{{color:inherit;text-decoration:none;display:block}}.nota:hover h3{{color:#0b3d91}}
img{{width:100%;aspect-ratio:16/9;object-fit:cover;background:#ddd}}
h3{{margin:8px 0;font:700 1.05rem/1.25 Georgia,serif}}.grande h3{{font-size:clamp(1.6rem,4vw,2.5rem)}}
h2{{border-top:4px solid #0b3d91;padding-top:8px;margin-top:40px;scroll-margin-top:50px}}small{{color:#666}}
footer{{text-align:center;padding:30px;background:#eee;margin-top:40px}}
@media(max-width:800px){{.portada{{grid-template-columns:1fr}}.grilla{{grid-template-columns:1fr 1fr}}}}
@media(max-width:500px){{.grilla{{grid-template-columns:1fr}}}}
</style></head><body>
<header><h1>{e(NOMBRE)}</h1><small>Actualizado el {ahora:%d/%m/%Y a las %H:%M}</small></header>
<nav>{menu}</nav><main>{cuerpo}</main>
<footer>Noticias y fotos: {FUENTE}. Cada nota abre en el sitio original.</footer></body></html>"""
pathlib.Path("sitio").mkdir(exist_ok=True)
pathlib.Path("sitio/index.html").write_text(pagina, encoding="utf-8")
print(len(todas), "noticias publicadas")
