# ============================================================
# pantalla_inicio.py
# ------------------------------------------------------------
# Pantalla inicial del juego. Permite al jugador:
#   1. Crear una partida nueva (nombre, avatar, 3 personajes)
#   2. Continuar una partida guardada
# ============================================================

import tkinter as tk
from tkinter import messagebox
from modelos import cargar_personajes
from guardado import cargar_todos   # Para mostrar partidas guardadas
import urllib.request
import threading
import io
import os

EMOJIS = {
    "Hercules": "💪", "Sulley": "👾", "Mulan": "⚔️", "Buzz Lightyear": "🚀",
    "Baymax": "🤖", "Simba": "🦁", "Aladdin": "🧞", "Maui": "🌊",
    "Elastigirl": "🦸", "Woody": "🤠", "Merida": "🏹", "Genie": "✨",
    "Moana": "🌺", "Stitch": "💙", "Mushu": "🐉",
}


class PantallaInicio(tk.Frame):

    AVATARES = ["⚔️ Guardián", "🛡️ Protector", "✨ Mago"]

    def __init__(self, master, al_iniciar, al_continuar):
        super().__init__(master, bg="#1a1a2e")
        self.master       = master
        self.al_iniciar   = al_iniciar    # Callback: partida nueva
        self.al_continuar = al_continuar  # Callback: continuar partida guardada

        self.personajes_disponibles = cargar_personajes()
        self.seleccionados = []
        self.avatar_var    = tk.StringVar(value=self.AVATARES[0])
        self.imagenes_tk   = {}

        self._construir_ui()
        threading.Thread(target=self._cargar_imagenes, daemon=True).start()

    def _cargar_imagenes(self):
        try:
            from PIL import Image, ImageTk
            pil_disponible = True
        except ImportError:
            pil_disponible = False
        if not pil_disponible:
            return
        urls = {
            "Hercules":       "https://upload.wikimedia.org/wikipedia/en/thumb/1/1e/Hercules_%28Disney%29.png/220px-Hercules_%28Disney%29.png",
            "Buzz Lightyear": "https://upload.wikimedia.org/wikipedia/en/thumb/8/8e/Buzz_Lightyear_from_Toy_Story.png/220px-Buzz_Lightyear_from_Toy_Story.png",
            "Baymax":         "https://upload.wikimedia.org/wikipedia/en/thumb/8/8e/Baymax_from_Big_Hero_6_render.png/220px-Baymax_from_Big_Hero_6_render.png",
            "Simba":          "https://upload.wikimedia.org/wikipedia/en/thumb/3/3d/Simba_from_The_Lion_King.png/220px-Simba_from_The_Lion_King.png",
        }
        for p in self.personajes_disponibles:
            url = urls.get(p.nombre)
            if not url:
                continue
            try:
                with urllib.request.urlopen(url, timeout=4) as resp:
                    data = resp.read()
                from PIL import Image, ImageTk
                img  = Image.open(io.BytesIO(data)).convert("RGBA")
                img  = img.resize((48, 48), Image.LANCZOS)
                foto = ImageTk.PhotoImage(img)
                self.imagenes_tk[p.nombre] = foto
                if p.nombre in self.labels_imagen:
                    self.after(0, lambda n=p.nombre: self._poner_imagen(n))
            except Exception:
                pass

    def _poner_imagen(self, nombre):
        if nombre in self.labels_imagen and nombre in self.imagenes_tk:
            self.labels_imagen[nombre].config(image=self.imagenes_tk[nombre], text="")

    def _construir_ui(self):
        canvas    = tk.Canvas(self, bg="#1a1a2e", highlightthickness=0)
        scrollbar = tk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        self.frame_interior = tk.Frame(canvas, bg="#1a1a2e")
        vc = canvas.create_window((0, 0), window=self.frame_interior, anchor="nw")

        self.frame_interior.bind("<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind("<Configure>",
            lambda e: canvas.itemconfig(vc, width=e.width))

        def _scroll(e):
            try:
                canvas.yview_scroll(int(-1*(e.delta/120)), "units")
            except Exception:
                pass
        canvas.bind_all("<MouseWheel>", _scroll)

        f = self.frame_interior

        # ── Título ──
        tk.Label(f, text="✨ Disney's Epic Adventure ✨",
                 font=("Arial", 22, "bold"), bg="#1a1a2e", fg="#f0c040").pack(pady=20)

        # ── Partidas guardadas ──────────────────────────────
        # Cargamos las partidas existentes del archivo guardado.json
        guardados = cargar_todos()
        if guardados:
            tk.Label(f, text="Continuar partida guardada:",
                     font=("Arial", 12, "bold"), bg="#1a1a2e", fg="#a8dadc").pack(pady=(5,2))

            frame_guardados = tk.Frame(f, bg="#1a1a2e")
            frame_guardados.pack(pady=4, padx=20, fill="x")

            for g in guardados:
                # Por cada jugador guardado mostramos un botón con su info
                texto = (f"👤 {g['nombre']}  {g['avatar']}  |  "
                         f"Huecos: {g['huecos_derrotados']}/5  |  "
                         f"Puntaje: {g['puntaje']}")
                tk.Button(frame_guardados,
                          text=texto,
                          font=("Arial", 10), bg="#0f3460", fg="white",
                          anchor="w", padx=10, pady=5,
                          # lambda g=g captura el valor actual de g
                          command=lambda g=g: self.al_continuar(g["nombre"])
                          ).pack(fill="x", pady=2)

            # Separador visual
            tk.Frame(f, bg="#334466", height=1).pack(fill="x", padx=20, pady=10)

        # ── Nueva partida ───────────────────────────────────
        tk.Label(f, text="Nueva partida:", font=("Arial", 12, "bold"),
                 bg="#1a1a2e", fg="#f0c040").pack(pady=(5,2))

        tk.Label(f, text="Tu nombre:", font=("Arial", 12),
                 bg="#1a1a2e", fg="white").pack()
        self.entrada_nombre = tk.Entry(f, font=("Arial", 13), width=25,
                                       bg="#16213e", fg="white", insertbackground="white")
        self.entrada_nombre.pack(pady=6)

        tk.Label(f, text="Elige tu avatar:", font=("Arial", 12),
                 bg="#1a1a2e", fg="white").pack(pady=(10,0))
        frame_avatares = tk.Frame(f, bg="#1a1a2e")
        frame_avatares.pack()
        for av in self.AVATARES:
            tk.Radiobutton(frame_avatares, text=av, variable=self.avatar_var,
                           value=av, font=("Arial", 11), bg="#1a1a2e", fg="white",
                           selectcolor="#0f3460", activebackground="#1a1a2e",
                           activeforeground="white").pack(side="left", padx=10)

        tk.Label(f, text="Elige 3 personajes:",
                 font=("Arial", 12), bg="#1a1a2e", fg="white").pack(pady=(15,2))
        self.label_seleccion = tk.Label(f, text="Seleccionados: 0/3",
                                        font=("Arial", 11), bg="#1a1a2e", fg="#a8dadc")
        self.label_seleccion.pack()

        frame_lista = tk.Frame(f, bg="#1a1a2e")
        frame_lista.pack(pady=5, fill="x", padx=20)

        self.botones_personaje = []
        self.labels_imagen     = {}

        for p in self.personajes_disponibles:
            var  = tk.BooleanVar()
            fila = tk.Frame(frame_lista, bg="#16213e", relief="flat", bd=1)
            fila.pack(fill="x", pady=2)

            emoji   = EMOJIS.get(p.nombre, "⭐")
            lbl_img = tk.Label(fila, text=emoji, font=("Arial", 20),
                               bg="#16213e", fg="white", width=3)
            lbl_img.pack(side="left", padx=8, pady=4)
            self.labels_imagen[p.nombre] = lbl_img

            frame_info = tk.Frame(fila, bg="#16213e")
            frame_info.pack(side="left", fill="x", expand=True)
            tk.Label(frame_info, text=p.nombre,
                     font=("Arial", 11, "bold"), bg="#16213e", fg="white",
                     anchor="w").pack(anchor="w")
            tk.Label(frame_info,
                     text=f"{p.pelicula}  |  HP:{p.vida}  ATK:{p.ataque}  DEF:{p.defensa}",
                     font=("Arial", 9), bg="#16213e", fg="#aaaaaa",
                     anchor="w").pack(anchor="w")

            cb = tk.Checkbutton(fila, variable=var, bg="#16213e",
                                selectcolor="#0f3460", activebackground="#16213e",
                                command=self._actualizar_seleccion)
            cb.pack(side="right", padx=10)
            self.botones_personaje.append((cb, var))

        frame_botones = tk.Frame(f, bg="#1a1a2e")
        frame_botones.pack(pady=25)

        tk.Button(frame_botones, text="INICIAR", font=("Arial", 13, "bold"),
                  bg="#e94560", fg="white", padx=20, pady=8,
                  command=self._iniciar).pack(side="left", padx=15)

        tk.Button(frame_botones, text="About", font=("Arial", 11),
                  bg="#0f3460", fg="white", padx=15, pady=8,
                  command=self._mostrar_about).pack(side="left", padx=15)

    def _actualizar_seleccion(self):
        cantidad = sum(1 for _, v in self.botones_personaje if v.get())
        self.label_seleccion.config(text=f"Seleccionados: {cantidad}/3")
        if cantidad >= 3:
            for cb, v in self.botones_personaje:
                if not v.get():
                    cb.config(state="disabled")
        else:
            for cb, _ in self.botones_personaje:
                cb.config(state="normal")

    def _iniciar(self):
        nombre = self.entrada_nombre.get().strip()
        if not nombre:
            messagebox.showwarning("Falta nombre", "¡Ingresa tu nombre antes de iniciar!")
            return
        self.seleccionados = [self.personajes_disponibles[i]
                               for i, (_, v) in enumerate(self.botones_personaje) if v.get()]
        if len(self.seleccionados) != 3:
            messagebox.showwarning("Selección incompleta", "¡Debes elegir exactamente 3 personajes!")
            return
        self.al_iniciar(nombre, self.avatar_var.get(), self.seleccionados)

    def _mostrar_about(self):
        messagebox.showinfo("About",
            "Disney's Epic Adventure\n\nProyecto 1 - Introducción a la Programación\n"
            "Tecnológico de Costa Rica\n\nProfesor:Ellioth Ramírez\n"
            "I Semestre 2026\n" 
            "Creado por: Saymon Brenes Martínez"
            )