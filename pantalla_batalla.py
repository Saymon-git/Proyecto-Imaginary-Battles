import tkinter as tk
from tkinter import messagebox
import random

EMOJIS = {
    "Hercules": "💪", "Sulley": "👾", "Mulan": "⚔️", "Buzz Lightyear": "🚀",
    "Baymax": "🤖", "Simba": "🦁", "Aladdin": "🧞", "Maui": "🌊",
    "Elastigirl": "🦸", "Woody": "🤠", "Merida": "🏹", "Genie": "✨",
    "Moana": "🌺", "Stitch": "💙", "Mushu": "🐉",
}

def get_emoji(nombre):
    return EMOJIS.get(nombre, "⭐")

class PantallaBatalla(tk.Frame):

    def __init__(self, master, jugador, hueco, al_terminar):
        super().__init__(master, bg="#0f0f23")
        self.master = master
        self.jugador = jugador
        self.hueco = hueco
        self.al_terminar = al_terminar

        self.personaje_jugador = jugador.personajes_vivos()[0]
        self.personaje_hueco = hueco.elegir_personaje_aleatorio()
        self.turno_jugador = True
        self.esperando_accion = True

        self._construir_ui()
        self._redibujar_arena()
        self._log(f"⚔️ ¡Batalla contra {self.hueco.nombre}!")
        self._log(f"Enviaste a {self.personaje_jugador.nombre} — Enemigo: {self.personaje_hueco.nombre}")

    # ──────────────────────────────────────────
    # UI
    # ──────────────────────────────────────────

    def _construir_ui(self):
        # Título turno
        self.label_turno = tk.Label(self, text="",
                                     font=("Arial", 13, "bold"),
                                     bg="#0f0f23", fg="#f0c040")
        self.label_turno.pack(pady=6)

        # ── ARENA VISUAL ──
        self.arena = tk.Canvas(self, width=680, height=260,
                                bg="#0f0f23", highlightthickness=0)
        self.arena.pack(padx=10)

        # ── LOG de texto ──
        self.texto_log = tk.Text(self, height=6, width=70,
                                  state="disabled", bg="#0a0a1a", fg="#cccccc",
                                  font=("Courier", 9), relief="flat")
        self.texto_log.pack(pady=6)

        # ── Botones ──
        frame_acc = tk.Frame(self, bg="#0f0f23")
        frame_acc.pack(pady=4)

        self.btn_atacar = tk.Button(frame_acc, text="⚔️  ATACAR",
                                     font=("Arial", 12, "bold"),
                                     bg="#e94560", fg="white", padx=20, pady=8,
                                     command=self._accion_atacar)
        self.btn_atacar.pack(side="left", padx=12)

        self.btn_cambiar = tk.Button(frame_acc, text="🔄  CAMBIAR",
                                      font=("Arial", 12, "bold"),
                                      bg="#0f3460", fg="white", padx=20, pady=8,
                                      command=self._accion_cambiar)
        self.btn_cambiar.pack(side="left", padx=12)

    # ──────────────────────────────────────────
    # ARENA VISUAL
    # ──────────────────────────────────────────

    def _redibujar_arena(self, sacudir_jugador=False, sacudir_hueco=False):
        c = self.arena
        c.delete("all")

        pj = self.personaje_jugador
        ph = self.personaje_hueco
        W, H = 680, 260

        # Fondo: cielo y suelo
        c.create_rectangle(0, 0, W, H*0.65, fill="#1a1a3e", outline="")
        c.create_rectangle(0, H*0.65, W, H, fill="#2d4a1e", outline="")

        # Estrellas decorativas
        for sx, sy in [(50,30),(120,20),(300,15),(500,25),(630,40),(80,60),(420,10)]:
            c.create_text(sx, sy, text="✦", fill="#334466", font=("Arial", 8))

        # ── Panel jugador (izquierda) ──
        jx, jy = 160, 140
        if sacudir_jugador:
            jx += random.randint(-8, 8)

        # Sombra
        c.create_oval(jx-35, H*0.65-8, jx+35, H*0.65+8,
                       fill="#0a0a0a", outline="")
        # Sprite (emoji grande)
        emoji_pj = get_emoji(pj.nombre)
        c.create_text(jx, jy, text=emoji_pj, font=("Arial", 52))
        # Nombre
        c.create_text(jx, jy+58, text=pj.nombre,
                       fill="white", font=("Arial", 10, "bold"))
        # Barra de vida jugador
        self._barra_vida(c, jx-60, jy+72, pj.vida, pj.vida_max, "#4caf50")
        c.create_text(jx, jy+88, text=f"HP {pj.vida}/{pj.vida_max}  ATK {pj.ataque}  DEF {pj.defensa}",
                       fill="#aaaaaa", font=("Arial", 8))

        # ── VS ──
        c.create_text(W//2, H//2, text="VS",
                       fill="#4a1520", font=("Arial", 36, "bold"))

        # ── Panel hueco (derecha) ──
        hx, hy = W-160, 130
        if sacudir_hueco:
            hx += random.randint(-8, 8)

        c.create_oval(hx-35, H*0.65-8, hx+35, H*0.65+8,
                       fill="#0a0a0a", outline="")
        emoji_ph = get_emoji(ph.nombre)
        c.create_text(hx, hy, text=emoji_ph, font=("Arial", 52))
        c.create_text(hx, hy+58, text=ph.nombre,
                       fill="#ff6b6b", font=("Arial", 10, "bold"))
        self._barra_vida(c, hx-60, hy+72, ph.vida, ph.vida_max, "#e94560")
        c.create_text(hx, hy+88, text=f"HP {ph.vida}/{ph.vida_max}  ATK {ph.ataque}  DEF {ph.defensa}",
                       fill="#aaaaaa", font=("Arial", 8))

        # Puntajes
        c.create_text(10, 10, anchor="nw",
                       text=f"👤 {self.jugador.nombre}  Puntaje: {self.jugador.puntaje}",
                       fill="#a8dadc", font=("Arial", 9))
        c.create_text(W-10, 10, anchor="ne",
                       text=f"Puntaje: {self.hueco.puntaje}  👹 {self.hueco.nombre}",
                       fill="#ff6b6b", font=("Arial", 9))

        # Turno
        self.label_turno.config(
            text=f"Turno: {'⚔️ ' + self.jugador.nombre if self.turno_jugador else '👹 ' + self.hueco.nombre}"
        )

        # Botones
        estado = "normal" if self.turno_jugador and self.esperando_accion else "disabled"
        self.btn_atacar.config(state=estado)
        self.btn_cambiar.config(state=estado)

    def _barra_vida(self, canvas, x, y, vida, vida_max, color):
        ancho = 120
        alto = 10
        canvas.create_rectangle(x, y, x+ancho, y+alto, fill="#333", outline="")
        fill_w = int(ancho * max(vida, 0) / vida_max) if vida_max > 0 else 0
        if fill_w > 0:
            canvas.create_rectangle(x, y, x+fill_w, y+alto, fill=color, outline="")

    def _animacion_ataque(self, atacante_es_jugador, callback):
        """Muestra una animación rápida de sacudida antes del callback."""
        pasos = [True, False, True, False]

        def _paso(i=0):
            if i >= len(pasos):
                callback()
                return
            self._redibujar_arena(
                sacudir_hueco=atacante_es_jugador and pasos[i],
                sacudir_jugador=(not atacante_es_jugador) and pasos[i]
            )
            self.after(80, lambda: _paso(i+1))

        _paso()

    def _log(self, msg):
        self.texto_log.config(state="normal")
        self.texto_log.insert("end", msg + "\n")
        self.texto_log.see("end")
        self.texto_log.config(state="disabled")

    # ──────────────────────────────────────────
    # ACCIONES DEL JUGADOR
    # ──────────────────────────────────────────

    def _accion_atacar(self):
        if not self.turno_jugador or not self.esperando_accion:
            return
        self.esperando_accion = False
        self.btn_atacar.config(state="disabled")
        self.btn_cambiar.config(state="disabled")

        dano = self.personaje_jugador.calcular_dano(self.personaje_hueco)
        self.personaje_hueco.recibir_dano(dano)
        self._log(f"🗡️ {self.personaje_jugador.nombre} atacó a {self.personaje_hueco.nombre} — {dano} daño")

        def _continuar():
            self._ejecutar_turno(es_turno_jugador=False)

        self._animacion_ataque(atacante_es_jugador=True, callback=_continuar)

    def _accion_cambiar(self):
        if not self.turno_jugador or not self.esperando_accion:
            return
        vivos = [p for p in self.jugador.personajes_vivos() if p != self.personaje_jugador]
        if not vivos:
            messagebox.showinfo("Sin personajes", "No tienes otros personajes disponibles.")
            return
        self._abrir_selector(vivos, es_obligatorio=False)

    def _abrir_selector(self, vivos, es_obligatorio=False):
        """Abre ventana para elegir personaje."""
        v = tk.Toplevel(self.master)
        v.title("Cambiar personaje")
        v.config(bg="#1a1a2e")
        v.resizable(False, False)
        if es_obligatorio:
            v.protocol("WM_DELETE_WINDOW", lambda: None)  # No se puede cerrar
            tk.Label(v, text="⚠️ Tu personaje cayó. Elige otro:",
                     font=("Arial", 12, "bold"), bg="#1a1a2e", fg="#f0c040").pack(pady=12, padx=20)
        else:
            tk.Label(v, text="Elige un personaje:",
                     font=("Arial", 12), bg="#1a1a2e", fg="white").pack(pady=10, padx=20)

        for p in vivos:
            emoji = get_emoji(p.nombre)
            tk.Button(v,
                      text=f"{emoji}  {p.nombre}  |  HP:{p.vida}/{p.vida_max}  ATK:{p.ataque}  DEF:{p.defensa}",
                      font=("Arial", 11), bg="#0f3460", fg="white", anchor="w",
                      command=lambda per=p, win=v: self._confirmar_cambio(per, win, es_obligatorio)
                      ).pack(pady=4, padx=20, fill="x")

    def _confirmar_cambio(self, nuevo, ventana, es_obligatorio):
        ventana.destroy()
        self._log(f"🔄 {self.jugador.nombre} envía a {nuevo.nombre}.")
        self.personaje_jugador = nuevo
        self._redibujar_arena()
        if es_obligatorio:
            # Continuar el turno sin gastar acción
            self._ejecutar_turno(es_turno_jugador=True)
        else:
            self.esperando_accion = False
            self._ejecutar_turno(es_turno_jugador=False)

    # ──────────────────────────────────────────
    # LÓGICA RECURSIVA DE TURNOS
    # ──────────────────────────────────────────
    # _ejecutar_turno se llama a sí misma recursivamente para encadenar turnos.
    # Cuando es turno del Hueco: actúa y luego llama recursivamente al turno del jugador.
    # Cuando es turno del jugador: habilita botones y espera input (no recursión inmediata).

    def _ejecutar_turno(self, es_turno_jugador):
        self._redibujar_arena()

        # ── ¿Terminó la batalla? ──
        if not self.hueco.tiene_personajes():
            self._log(f"🏆 ¡Venciste al {self.hueco.nombre}!")
            self.after(500, lambda: self.al_terminar(victoria=True, hueco=self.hueco))
            return

        if not self.jugador.tiene_personajes():
            self._log(f"💀 ¡Perdiste contra {self.hueco.nombre}...")
            self.after(500, lambda: self.al_terminar(victoria=False, hueco=self.hueco))
            return

        # ── KO del personaje del Hueco ──
        if not self.personaje_hueco.esta_vivo():
            self._log(f"💥 {self.personaje_hueco.nombre} fue derrotado.")
            capturado = self.personaje_hueco
            self.hueco.personajes.remove(capturado)

            # Solo agregar al jugador si NO lo tiene ya
            nombres_jugador = {p.nombre for p in self.jugador.personajes}
            if capturado.nombre not in nombres_jugador:
                capturado.restaurar_vida()
                self.jugador.agregar_personaje(capturado)
                self._log(f"🌟 ¡{capturado.nombre} se unió a tu equipo!")
            else:
                self._log(f"ℹ️ Ya tienes a {capturado.nombre}, no se duplica.")

            self.jugador.puntaje += 1
            self._log(f"Puntaje: {self.jugador.puntaje}")

            if self.hueco.tiene_personajes():
                self.personaje_hueco = self.hueco.elegir_personaje_aleatorio()
                self._log(f"👹 {self.hueco.nombre} envía a {self.personaje_hueco.nombre}.")
            self._redibujar_arena()

        # ── KO del personaje del jugador ──
        if not self.personaje_jugador.esta_vivo():
            self._log(f"💥 {self.personaje_jugador.nombre} fue puesto en KO.")
            capturado = self.personaje_jugador
            self.jugador.personajes.remove(capturado)

            nombres_hueco = {p.nombre for p in self.hueco.personajes}
            if capturado.nombre not in nombres_hueco:
                capturado.restaurar_vida()
                self.hueco.personajes.append(capturado)
                self._log(f"👹 {self.hueco.nombre} capturó a {capturado.nombre}.")
            else:
                self._log(f"ℹ️ El Hueco ya tiene a {capturado.nombre}, no se duplica.")

            self.hueco.puntaje += 1

            if self.jugador.tiene_personajes():
                vivos = self.jugador.personajes_vivos()
                self.personaje_jugador = vivos[0]
                self._abrir_selector(vivos, es_obligatorio=True)
                return

        # ── Verificar de nuevo si terminó ──
        if not self.hueco.tiene_personajes():
            self._log(f"🏆 ¡Venciste al {self.hueco.nombre}!")
            self.after(500, lambda: self.al_terminar(victoria=True, hueco=self.hueco))
            return

        if not self.jugador.tiene_personajes():
            self._log(f"💀 ¡Perdiste contra {self.hueco.nombre}...")
            self.after(500, lambda: self.al_terminar(victoria=False, hueco=self.hueco))
            return

        # ── Turno del Hueco ──
        if not es_turno_jugador:
            self.turno_jugador = False
            self._redibujar_arena()

            accion = random.choice(["atacar", "atacar", "cambiar"])
            if accion == "cambiar":
                candidatos = [p for p in self.hueco.personajes_vivos()
                              if p != self.personaje_hueco]
                if candidatos:
                    nuevo = random.choice(candidatos)
                    self._log(f"👹 {self.hueco.nombre} cambió a {nuevo.nombre}.")
                    self.personaje_hueco = nuevo
                    self._redibujar_arena()
                    self.turno_jugador = True
                    self.esperando_accion = True
                    self.after(600, lambda: self._ejecutar_turno(es_turno_jugador=True))
                    return

            # Hueco ataca
            dano = self.personaje_hueco.calcular_dano(self.personaje_jugador)
            self.personaje_jugador.recibir_dano(dano)
            self._log(f"👹 {self.personaje_hueco.nombre} atacó a {self.personaje_jugador.nombre} — {dano} daño")

            def _tras_ataque_hueco():
                self.turno_jugador = True
                self.esperando_accion = True
                # LLAMADA RECURSIVA: ahora toca al jugador
                self._ejecutar_turno(es_turno_jugador=True)

            self._animacion_ataque(atacante_es_jugador=False, callback=_tras_ataque_hueco)

        else:
            # Turno del jugador: habilitar botones
            self.turno_jugador = True
            self.esperando_accion = True
            self._redibujar_arena()