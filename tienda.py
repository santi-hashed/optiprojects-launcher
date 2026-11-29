import os
import re
import threading
import zipfile
import py7zr
import requests

# Pega aquí el link Raw de tu catalogo.json en GitHub
URL_CATALOGO = "https://raw.githubusercontent.com/santi-hashed/optiprojects-launcher/refs/heads/main/catalogo.json"


def obtener_juegos():
  """Descarga la lista de juegos desde tu GitHub."""
  try:
    respuesta = requests.get(URL_CATALOGO, timeout=10)
    respuesta.raise_for_status()
    return respuesta.json()
  except Exception as e:
    print("Error cargando la tienda:", e)
    return []


def obtener_link_directo_mediafire(url_pagina):
  """Convierte un link normal de MediaFire en el link directo del botón al instante."""
  if "mediafire.com" not in url_pagina:
    return url_pagina

  headers = {"User-Agent": "Mozilla/5.0"}
  respuesta = requests.get(url_pagina, headers=headers)
  coincidencia = re.search(
      r'href="(https://download\d+\.mediafire\.com/[^"]+)"', respuesta.text
  )
  if coincidencia:
    return coincidencia.group(1)
  return url_pagina


def buscar_ejecutable(carpeta):
  """Busca automáticamente el .exe principal dentro de la carpeta extraída."""
  for raiz, _, archivos in os.walk(carpeta):
    for archivo in archivos:
      if archivo.lower().endswith(".exe") and "unins" not in archivo.lower():
        return os.path.join(raiz, archivo)
  return None


def instalar_juego(juego, al_progreso, al_terminar, al_error=None):
  """Descarga y extrae el juego (.7z o .zip) en segundo plano."""

  def tarea():
    try:
      carpeta_juego = os.path.join("Juegos", juego["id"])
      os.makedirs(carpeta_juego, exist_ok=True)
      archivo_temp = os.path.join(carpeta_juego, "descarga.tmp")

      # 1. Obtener enlace real y descargar
      url_real = obtener_link_directo_mediafire(juego["url_descarga"])
      headers = {"User-Agent": "Mozilla/5.0"}

      with requests.get(url_real, headers=headers, stream=True) as r:
        r.raise_for_status()
        total = int(r.headers.get("content-length", 0))
        descargado = 0

        with open(archivo_temp, "wb") as f:
          for trozo in r.iter_content(chunk_size=8192):
            if trozo:
              f.write(trozo)
              descargado += len(trozo)
              if total > 0:
                al_progreso(int((descargado / total) * 100))

      # 2. Extraer automáticamente (.7z o .zip) sin programas externos
      if py7zr.is_7zfile(archivo_temp):
        with py7zr.SevenZipFile(archivo_temp, mode="r") as archivo_7z:
          archivo_7z.extractall(path=carpeta_juego)
      elif zipfile.is_zipfile(archivo_temp):
        with zipfile.ZipFile(archivo_temp, "r") as z:
          z.extractall(carpeta_juego)
      else:
        raise ValueError(
            "El archivo descargado no es un .7z ni .zip válido (revisa el link"
            " de MediaFire)."
        )

      # 3. Limpiar temporal y localizar el .exe
      os.remove(archivo_temp)
      ruta_exe = os.path.join(carpeta_juego, juego.get("ejecutable", ""))
      if not os.path.exists(ruta_exe):
        ruta_exe = buscar_ejecutable(carpeta_juego)

      al_terminar(ruta_exe)

    except Exception as e:
      if al_error:
        al_error(str(e))
      else:
        print("Error instalando:", e)

  threading.Thread(target=tarea, daemon=True).start()
