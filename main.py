# ============================================================
# main.py
# ------------------------------------------------------------
# Punto de entrada del juego. Gestiona la navegación entre
# pantallas y ahora también el guardado automático del progreso.
# ============================================================

import tkinter as tk
from tkinter import messagebox

from modelos import cargar_personajes, Jugador, Hueco
from pantalla_inicio import PantallaInicio
from pantalla_mapa import PantallaMapa
from pantalla_batalla import PantallaBatalla
from guardado import guardar_progreso, cargar_jugador  # ← NUEVO


class App:

    def __init__(self):
        self.ventana = tk.Tk()
        self.ventana.title("Disney's Epic Adventure")
        self.ventana.geometry("900x800")
        self.ventana.configure(bg="#1a1a2e")
        self.ventana.resizable(True, True)

        self.jugador           = None
        self.huecos            = []
        self.huecos_derrotados = 0
        self.pantalla_actual   = None

        self._mostrar_inicio()

    def _limpiar_pantalla(self):
        if self.pantalla_actual:
            self.pantalla_actual.destroy()

    # ==========================================================
    # PANTALLA DE INICIO
    # ==========================================================

    def _mostrar_inicio(self):
        self._limpiar_pantalla()
        self.pantalla_actual = PantallaInicio(
            self.ventana,
            self._al_iniciar_juego,
            self._al_continuar_juego   # ← NUEVO: callback para continuar partida
        )
        self.pantalla_actual.pack(fill="both", expand=True)

    def _al_iniciar_juego(self, nombre, avatar, personajes_elegidos):
        # Partida nueva
        self.jugador = Jugador(nombre, avatar)
        for p in personajes_elegidos:
            self.jugador.agregar_personaje(p)

        todos = cargar_personajes()
        nombres_elegidos = {p.nombre for p in personajes_elegidos}
        pool = [p for p in todos if p.nombre not in nombres_elegidos]

        self.huecos = []
        for i in range(5):
            self.huecos.append(Hueco(i, pool))

        self.huecos_derrotados = 0

        # Guardamos el estado inicial
        guardar_progreso(self.jugador, self.huecos_derrotados)

        self._mostrar_mapa()

    def _al_continuar_juego(self, nombre):
        # Cargamos los datos guardados del jugador
        datos = cargar_jugador(nombre)
        if not datos:
            messagebox.showerror("Error", f"No se encontró el jugador '{nombre}'.")
            return

        # Recreamos el objeto Jugador con los datos guardados
        self.jugador = Jugador(datos["nombre"], datos["avatar"])
        self.jugador.puntaje = datos["puntaje"]
        self.huecos_derrotados = datos["huecos_derrotados"]

        # Cargamos los personajes guardados por nombre
        todos = cargar_personajes()
        todos_dict = {p.nombre: p for p in todos}  # Diccionario nombre → objeto
        for nombre_p in datos["personajes"]:
            if nombre_p in todos_dict:
                self.jugador.agregar_personaje(todos_dict[nombre_p])

        # Recreamos los Huecos para los que faltan por derrotar
        nombres_jugador = {p.nombre for p in self.jugador.personajes}
        pool = [p for p in todos if p.nombre not in nombres_jugador]

        self.huecos = []
        for i in range(5):
            self.huecos.append(Hueco(i, pool))

        messagebox.showinfo("Partida cargada",
            f"¡Bienvenido de vuelta {self.jugador.nombre}!\n"
            f"Huecos derrotados: {self.huecos_derrotados}/5\n"
            f"Puntaje: {self.jugador.puntaje}")

        self._mostrar_mapa()

    # ==========================================================
    # PANTALLA DE MAPA
    # ==========================================================

    def _mostrar_mapa(self):
        self._limpiar_pantalla()
        self.pantalla_actual = PantallaMapa(
            self.ventana,
            self.jugador,
            self.huecos_derrotados,
            self._al_seleccionar_hueco
        )
        self.pantalla_actual.pack(fill="both", expand=True)

    def _al_seleccionar_hueco(self, indice):
        if indice == self.huecos_derrotados:
            self._mostrar_batalla(indice)

    # ==========================================================
    # PANTALLA DE BATALLA
    # ==========================================================

    def _mostrar_batalla(self, indice_hueco):
        self._limpiar_pantalla()
        hueco = self.huecos[indice_hueco]
        self.pantalla_actual = PantallaBatalla(
            self.ventana,
            self.jugador,
            hueco,
            self._al_terminar_batalla
        )
        self.pantalla_actual.pack(fill="both", expand=True)

    def _al_terminar_batalla(self, victoria, hueco):
        if victoria:
            self.huecos_derrotados += 1

            # Guardamos automáticamente después de cada victoria
            guardar_progreso(self.jugador, self.huecos_derrotados)

            if self.huecos_derrotados == 5:
                messagebox.showinfo("🏆 ¡Victoria!",
                    f"¡Felicidades {self.jugador.nombre}!\n\n"
                    f"¡Derrotaste a todos los Huecos!\n"
                    f"Puntaje final: {self.jugador.puntaje}")
                self.ventana.destroy()
                return
            else:
                messagebox.showinfo("⚔️ ¡Ganaste!",
                    f"¡Derrotaste al {hueco.nombre}!\n"
                    f"Puntaje: {self.jugador.puntaje}\n"
                    f"✅ Progreso guardado automáticamente.")
        else:
            # También guardamos en derrota para no perder el progreso anterior
            guardar_progreso(self.jugador, self.huecos_derrotados)
            messagebox.showinfo("💀 Derrota",
                f"Perdiste contra {hueco.nombre}...\n"
                f"Tu progreso fue guardado.")

        self._mostrar_mapa()

    def ejecutar(self):
        self.ventana.mainloop()


if __name__ == "__main__":
    app = App()
    app.ejecutar()
