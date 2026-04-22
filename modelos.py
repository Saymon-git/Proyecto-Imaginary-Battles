import random

# ─────────────────────────────────────────────
# CLASE PERSONAJE
# ─────────────────────────────────────────────
# Un "molde" que representa a cada personaje del juego.
# Cada personaje tiene: nombre, película, vida máxima, ataque y defensa.

class Personaje:
    def __init__(self, nombre, pelicula, rol, vida, ataque, defensa):
        self.nombre = nombre
        self.pelicula = pelicula
        self.rol = rol
        self.vida_max = int(vida)       # Vida máxima (nunca cambia)
        self.vida = int(vida)           # Vida actual (baja en combate)
        self.ataque = int(ataque)
        self.defensa = int(defensa)

    def esta_vivo(self):
        # Retorna True si el personaje aún tiene vida
        return self.vida > 0

    def recibir_dano(self, dano):
        # Fórmula del PDF: daño = ATK atacante - DEF defensor, mínimo 1
        self.vida -= dano
        if self.vida < 0:
            self.vida = 0

    def calcular_dano(self, defensor):
        # Calcula el daño que este personaje le haría al defensor
        dano = self.ataque - defensor.defensa
        if dano < 1:
            dano = 1
        return dano

    def restaurar_vida(self):
        # Se usa cuando un entrenador captura al personaje
        self.vida = self.vida_max

    def __str__(self):
        return f"{self.nombre} | HP: {self.vida}/{self.vida_max} | ATK: {self.ataque} | DEF: {self.defensa}"


# ─────────────────────────────────────────────
# FUNCIÓN: Cargar personajes desde el archivo
# ─────────────────────────────────────────────
# Lee personajes.txt y devuelve una lista de objetos Personaje.

def cargar_personajes(ruta="personajes.txt"):
    personajes = []
    with open(ruta, "r", encoding="utf-8") as archivo:
        next(archivo)  # Saltar la primera línea (encabezados)
        for linea in archivo:
            linea = linea.strip()
            if linea:  # Ignorar líneas vacías
                partes = linea.split(",")
                p = Personaje(partes[0], partes[1], partes[2], partes[3], partes[4], partes[5])
                personajes.append(p)
    return personajes


# ─────────────────────────────────────────────
# CLASE JUGADOR
# ─────────────────────────────────────────────
# Representa al jugador humano.

class Jugador:
    def __init__(self, nombre, avatar):
        self.nombre = nombre
        self.avatar = avatar
        self.personajes = []    # Lista de personajes del jugador
        self.puntaje = 0        # Se incrementa al capturar personajes

    def agregar_personaje(self, personaje):
        personaje.restaurar_vida()
        self.personajes.append(personaje)

    def personajes_vivos(self):
        # Devuelve solo los personajes que aún tienen vida
        return [p for p in self.personajes if p.esta_vivo()]

    def tiene_personajes(self):
        return len(self.personajes_vivos()) > 0


# ─────────────────────────────────────────────
# CLASE HUECO (enemigo)
# ─────────────────────────────────────────────
# Los 5 enemigos del juego. Cada uno tiene personajes asignados
# y toma decisiones completamente aleatorias.

class Hueco:
    NOMBRES = [
        "Hueco de Radiator Springs",
        "Hueco de Pride Rock",
        "Hueco de Monstropolis",
        "Hueco de Agrabah",
        "Hueco de la Isla de Stitch"
    ]

    def __init__(self, nivel, personajes_disponibles):
        self.nombre = Hueco.NOMBRES[nivel]
        self.nivel = nivel
        self.personajes = []
        self.puntaje = 0
        # Cada Hueco empieza con 3 personajes aleatorios del pool disponible
        seleccionados = random.sample(personajes_disponibles, 3)
        for p in seleccionados:
            p.restaurar_vida()
            self.personajes.append(p)

    def personajes_vivos(self):
        return [p for p in self.personajes if p.esta_vivo()]

    def tiene_personajes(self):
        return len(self.personajes_vivos()) > 0

    def elegir_personaje_aleatorio(self):
        # El Hueco siempre elige al azar (requisito 02.2)
        vivos = self.personajes_vivos()
        if vivos:
            return random.choice(vivos)
        return None
