#!/usr/bin/env python3
"""Descarga una foto por lugar emblemático desde Wikimedia Commons.

Guarda las imágenes en img/lugares/<clave>.jpg y actualiza img/lugares/creditos.json
con autor, licencia y enlace a la página de Commons de cada archivo.
Solo usa la API pública de Wikipedia y Commons.
"""

import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "img" / "lugares"
UA = {"User-Agent": "viaje-europa-itinerario/1.0 (sitio personal de viaje)"}

# clave del lugar en PLACES -> artículo de Wikipedia (en) cuya miniatura de Commons se usa
ARTICLES = {
    "SAN_PEDRO": "St._Peter's_Square",
    "SAN_PEDRO_BASI": "St._Peter's_Basilica",
    "MUSEOS_VAT": "Sistine_Chapel",
    "COLISEO": "Colosseum",
    "TREVI": "Trevi_Fountain",
    "PANTEON": "Pantheon,_Rome",
    "NAVONA": "Piazza_Navona",
    "PLAZA_ESPANA": "Spanish_Steps",
    "UFFIZI": "Uffizi",
    "DUOMO_FLO": "Florence_Cathedral",
    "PONTE": "Ponte_Vecchio",
    "SIGNORIA": "Piazza_della_Signoria",
    "PIAZZALE": "Florence",
    "SAN_LORENZO": "Basilica_of_San_Lorenzo,_Florence",
    "DUOMO_MIL": "Milan_Cathedral",
    "GALERIA": "Galleria_Vittorio_Emanuele_II",
    "CENA": "The_Last_Supper_(Leonardo)",
    "SFORZA": "Sforza_Castle",
    "CAMP_NOU": "Camp_Nou",
    "SAGRADA": "Sagrada_Família",
    "PARC_GUELL": "Park_Güell",
    "GOTICO": "Gothic_Quarter",
    "BATLLO": "Casa_Batlló",
    "MONTJUIC": "Montjuïc_Castle",
    "MONTSERRAT": "Montserrat_(mountain)",
}


def get_json(url, retries=5):
    for intento in range(retries):
        req = urllib.request.Request(url, headers=UA)
        try:
            time.sleep(1.5)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return json.load(resp)
        except urllib.error.HTTPError as err:
            if err.code != 429 or intento == retries - 1:
                raise
            time.sleep(10 * (intento + 1))


def fetch_bytes(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60) as resp:
        return resp.read()


def miniatura_grande(url, ancho=960):
    # Commons genera miniaturas de tamaños estándar: cambiar el prefijo "NNNpx-"
    return re.sub(r"/\d+px-", f"/{ancho}px-", url)


def nombre_archivo_commons(url_miniatura):
    # .../commons/thumb/a/ab/Nombre.jpg/320px-Nombre.jpg -> Nombre.jpg
    m = re.search(r"/commons/thumb/[^/]+/[^/]+/([^/]+)/", url_miniatura)
    return urllib.parse.unquote(m.group(1)) if m else None


def autor_y_licencia(nombre_archivo):
    params = urllib.parse.urlencode(
        {
            "action": "query",
            "titles": f"File:{nombre_archivo}",
            "prop": "imageinfo",
            "iiprop": "extmetadata",
            "format": "json",
        }
    )
    data = get_json(f"https://commons.wikimedia.org/w/api.php?{params}")
    pagina = next(iter(data["query"]["pages"].values()))
    meta = pagina["imageinfo"][0]["extmetadata"]
    limpiar = lambda s: re.sub(r"<[^>]+>", "", s or "").strip()
    autor = limpiar(meta.get("Artist", {}).get("value", "")) or "autor desconocido"
    licencia = meta.get("LicenseShortName", {}).get("value", "ver Commons")
    return autor, licencia


def descargar(clave, articulo):
    """Devuelve la entrada de créditos del lugar, o {} si no hay foto utilizable."""
    titulo = urllib.parse.quote(articulo)
    resumen = get_json(f"https://en.wikipedia.org/api/rest_v1/page/summary/{titulo}")
    miniatura = (resumen.get("thumbnail") or {}).get("source")
    if not miniatura or "/commons/thumb/" not in miniatura:
        print(f"SIN MINIATURA DE COMMONS: {clave} ({articulo})")
        return {}
    nombre = nombre_archivo_commons(miniatura)
    if not nombre or nombre.lower().endswith(".svg"):
        print(f"OMITIDO (no es foto): {clave} -> {nombre}")
        return {}
    contenido = fetch_bytes(miniatura_grande(miniatura))
    destino = OUT / f"{clave.lower()}.jpg"
    destino.write_bytes(contenido)
    autor, licencia = autor_y_licencia(nombre)
    print(f"OK {clave}: {nombre} ({len(contenido) // 1024} KB) — {autor} — {licencia}")
    return {
        clave: {
            "archivo": f"img/lugares/{destino.name}",
            "autor": autor,
            "licencia": licencia,
            "fuente": f"https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(nombre)}",
        }
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    ruta_creditos = OUT / "creditos.json"
    creditos = json.loads(ruta_creditos.read_text(encoding="utf-8")) if ruta_creditos.exists() else {}
    for clave, articulo in ARTICLES.items():
        try:
            creditos.update(descargar(clave, articulo))
        except Exception as err:  # un lugar que falla no detiene a los demás
            print(f"ERROR {clave} ({articulo}): {err}")
    ruta_creditos.write_text(json.dumps(creditos, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(creditos)} de {len(ARTICLES)} imágenes listas")


if __name__ == "__main__":
    main()
