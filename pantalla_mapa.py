import tkinter as tk

UBICACIONES = [
    {"nombre": "Radiator Springs", "emoji": "🚗", "x": 120, "y": 380},
    {"nombre": "Pride Rock",       "emoji": "🦁", "x": 280, "y": 200},
    {"nombre": "Monstropolis",     "emoji": "👾", "x": 450, "y": 320},
    {"nombre": "Agrabah",          "emoji": "🧞", "x": 380, "y": 120},
    {"nombre": "Isla de Stitch",   "emoji": "🌺", "x": 570, "y": 200},
]

COLORES = {
    "desbloqueado": "#2d6a4f",
    "activo":       "#e94560",
    "bloqueado":    "#444455",
    "fondo_mapa":   "#0d1b2a",
    "camino":       "#334455",
    "texto":        "white",
}

class PantallaMapa(tk.Frame):

    def __init__(self, master, jugador, huecos_derrotados, al_pelear):
        super().__init__(master, bg="#1a1a2e")
        self.jugador = jugador
        self.huecos_derrotados = huecos_derrotados
        self.al_pelear = al_pelear
        self._construir_ui()

    def _construir_ui(self):
        # Encabezado
        tk.Label(self, text="🗺️  Mapa del Mundo Disney",
                 font=("Arial", 18, "bold"), bg="#1a1a2e", fg="#f0c040").pack(pady=10)
        tk.Label(self, text=f"Guardián: {self.jugador.nombre}   |   Puntaje: {self.jugador.puntaje}   |   Huecos derrotados: {self.huecos_derrotados}/5",
                 font=("Arial", 11), bg="#1a1a2e", fg="#a8dadc").pack()

        # Canvas del mapa
        self.canvas = tk.Canvas(self, width=700, height=450,
                                 bg=COLORES["fondo_mapa"], highlightthickness=0)
        self.canvas.pack(pady=10, padx=10)

        self._dibujar_fondo()
        self._dibujar_caminos()
        self._dibujar_ubicaciones()

        # Personajes del jugador
        tk.Label(self, text="Tus personajes:", font=("Arial", 11, "bold"),
                 bg="#1a1a2e", fg="#f0c040").pack(pady=(5, 2))

        frame_pjs = tk.Frame(self, bg="#1a1a2e")
        frame_pjs.pack()
        for p in self.jugador.personajes:
            color = "white" if p.esta_vivo() else "#666"
            estado = "" if p.esta_vivo() else " [KO]"
            tk.Label(frame_pjs,
                     text=f"  {p.nombre}{estado}  HP:{p.vida}/{p.vida_max}  ATK:{p.ataque}  DEF:{p.defensa}",
                     font=("Arial", 9), bg="#16213e", fg=color,
                     relief="flat", padx=8, pady=3).pack(side="left", padx=4, pady=2)

    def _dibujar_fondo(self):
        c = self.canvas
        # Fondo degradado simulado con rectángulos
        c.create_rectangle(0, 0, 700, 450, fill="#0d1b2a", outline="")
        # Decoraciones de fondo
        for x, y, r, col in [(60,60,40,"#112233"), (620,380,55,"#0a1520"),
                              (350,230,80,"#0f1e2d"), (150,300,35,"#112233"),
                              (530,80,45,"#0a1520")]:
            c.create_oval(x-r, y-r, x+r, y+r, fill=col, outline="")
        # Título decorativo en el mapa
        c.create_text(350, 430, text="~ Reino del Imaginario Colectivo ~",
                      fill="#334466", font=("Arial", 9, "italic"))

    def _dibujar_caminos(self):
        c = self.canvas
        # Dibuja líneas entre ubicaciones consecutivas
        for i in range(len(UBICACIONES) - 1):
            x1, y1 = UBICACIONES[i]["x"], UBICACIONES[i]["y"]
            x2, y2 = UBICACIONES[i+1]["x"], UBICACIONES[i+1]["y"]
            # Camino base
            c.create_line(x1, y1, x2, y2, fill=COLORES["camino"],
                          width=4, dash=(8, 4))
            # Si está desbloqueado, pintar el camino en verde
            if i < self.huecos_derrotados:
                c.create_line(x1, y1, x2, y2, fill="#2d6a4f", width=3, dash=(8,4))

    def _dibujar_ubicaciones(self):
        c = self.canvas
        for i, ubi in enumerate(UBICACIONES):
            x, y = ubi["x"], ubi["y"]

            if i < self.huecos_derrotados:
                color = COLORES["desbloqueado"]
                borde = "#52b788"
                texto_btn = "✅ Liberado"
                habilitado = False
            elif i == self.huecos_derrotados:
                color = COLORES["activo"]
                borde = "#ff6b8a"
                texto_btn = "⚔️ ¡Desafiar!"
                habilitado = True
            else:
                color = COLORES["bloqueado"]
                borde = "#556677"
                texto_btn = "🔒 Bloqueado"
                habilitado = False

            # Círculo exterior (borde)
            c.create_oval(x-38, y-38, x+38, y+38, fill=borde, outline="")
            # Círculo interior
            c.create_oval(x-33, y-33, x+33, y+33, fill=color, outline="")
            # Emoji
            c.create_text(x, y-6, text=ubi["emoji"], font=("Arial", 18))
            # Nombre
            c.create_text(x, y+20, text=ubi["nombre"],
                          fill="white", font=("Arial", 8, "bold"))

            # Botón interactivo (solo si está habilitado)
            if habilitado:
                btn_y = y + 52
                boton = tk.Button(self.canvas, text=texto_btn,
                                  font=("Arial", 9, "bold"),
                                  bg="#e94560", fg="white",
                                  relief="flat", padx=6, pady=3,
                                  cursor="hand2",
                                  command=lambda idx=i: self.al_pelear(idx))
                c.create_window(x, btn_y, window=boton)
            else:
                c.create_text(x, y+50, text=texto_btn,
                              fill="#aaaaaa", font=("Arial", 8))