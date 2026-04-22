# ============================================================
# guardado.py
# ------------------------------------------------------------
# Este archivo maneja el sistema de guardado y carga del juego.
#
# Usamos JSON (JavaScript Object Notation) para guardar los
# datos. JSON es un formato de texto que guarda datos como
# diccionarios y listas, por ejemplo:
#
# {
#   "jugadores": [
#     {
#       "nombre": "Juan",
#       "puntaje": 3,
#       "huecos_derrotados": 2,
#       "personajes": ["Hercules", "Sulley", "Mulan"]
#     }
#   ]
# }
#
# Python tiene el módulo "json" incluido por defecto,
# no necesitas instalar nada.
# ============================================================

import json   # Módulo para leer y escribir archivos JSON
import os     # Para construir rutas de archivos

# Ruta del archivo de guardado (en la misma carpeta que el proyecto)
RUTA_GUARDADO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "guardado.json")


# ============================================================
# FUNCIÓN: cargar_todos
# ============================================================
# Lee el archivo guardado.json y devuelve la lista de todos
# los jugadores guardados.
# Si el archivo no existe, devuelve una lista vacía.

def cargar_todos():
    if not os.path.exists(RUTA_GUARDADO):
        return []  # No hay archivo todavía, nadie ha guardado
    try:
        with open(RUTA_GUARDADO, "r", encoding="utf-8") as f:
            datos = json.load(f)           # json.load convierte el JSON a diccionario Python
            return datos.get("jugadores", [])  # Devuelve la lista de jugadores
    except Exception:
        return []  # Si el archivo está corrupto, empezamos de cero


# ============================================================
# FUNCIÓN: guardar_progreso
# ============================================================
# Guarda o actualiza el progreso de un jugador en el archivo.
# Si el jugador ya existe (mismo nombre), actualiza sus datos.
# Si es nuevo, lo agrega a la lista.

def guardar_progreso(jugador, huecos_derrotados):
    # Cargamos los datos existentes
    jugadores = cargar_todos()

    # Construimos el diccionario con los datos actuales del jugador
    nuevo_dato = {
        "nombre":            jugador.nombre,
        "avatar":            jugador.avatar,
        "puntaje":           jugador.puntaje,
        "huecos_derrotados": huecos_derrotados,
        # Guardamos solo los nombres de los personajes para simplificar
        "personajes":        [p.nombre for p in jugador.personajes]
    }

    # Buscamos si ya existe un registro con este nombre
    encontrado = False
    for i, j in enumerate(jugadores):
        if j["nombre"] == jugador.nombre:
            jugadores[i] = nuevo_dato  # Actualizamos el existente
            encontrado = True
            break

    if not encontrado:
        jugadores.append(nuevo_dato)  # Es un jugador nuevo, lo agregamos

    # Escribimos todo de vuelta al archivo
    with open(RUTA_GUARDADO, "w", encoding="utf-8") as f:
        # json.dump convierte el diccionario Python a formato JSON
        # indent=4 hace que el archivo sea legible con sangría
        json.dump({"jugadores": jugadores}, f, ensure_ascii=False, indent=4)


# ============================================================
# FUNCIÓN: cargar_jugador
# ============================================================
# Busca un jugador por nombre y devuelve sus datos guardados.
# Devuelve None si no existe.

def cargar_jugador(nombre):
    jugadores = cargar_todos()
    for j in jugadores:
        if j["nombre"] == nombre:
            return j  # Devuelve el diccionario con sus datos
    return None  # No encontrado