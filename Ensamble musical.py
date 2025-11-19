import tkinter as tk
import random
import time
from threading import Thread
import os, sys

def resource_path(relative_path):
    """Devuelve la ruta correcta tanto en .py como en .exe"""
    try:
        base_path = sys._MEIPASS  # carpeta temporal donde PyInstaller mete los archivos
    except Exception:
        base_path = os.path.abspath(".")  # carpeta actual si es .py normal
    return os.path.join(base_path, relative_path)


# Todas las rutas corregidas
NOTAS_IMAGEN = {
    "1": resource_path("Recursos/nota_z.png"),
    "2": resource_path("Recursos/nota_x.png"),
    "3": resource_path("Recursos/nota_c.png")
}

class Ensamble:
    def __init__(self, root):
        self.root = root
        self.root.title("Ensamble - Notas")
        self.root.geometry("600x300")
        self.root.resizable(False, False)

        # ===== Canvas =====
        self.canvas = tk.Canvas(root, width=600, height=300, highlightthickness=0)
        self.canvas.pack()

        # Fondo
        self.bg_img = tk.PhotoImage(file=resource_path("Recursos/fondo.png"))
        self.canvas.create_image(0, 0, anchor="nw", image=self.bg_img)

        # Nota principal
        self.note_x = 115
        self.note_y = 93
        self.current_img_obj = None
        self.current_img_ref = None

        self.fx_x = 97
        self.fx_y = 95
        self.fx_img_ref = None
        self.fx_img_obj = None

        # Timer
        self.timer_text = self.canvas.create_text(
            194, 48, text="8", fill="white", font=("Arial", 24, "bold")
        )
        self.tiempo_restante = 8
        self.timer_running = False

        # Botón de inicio
        self.btn_start = tk.Button(root, text="Jugar", font=("Arial", 16),
                                   command=self.nuevo_juego)
        self.btn_start.place(x=505, y=150, anchor="center")

        # Área para notas personales
        self.notas_personales = tk.Text(
            root,
            font=("Arial", 12)
        )
        self.notas_personales.place(x=247, y=102, width=164, height=159)

        # Estado del juego
        self.sequence = []
        self.user_index = 0
        self.accepting_input = False

        root.bind("<Key>", self.key_pressed)

    # ========= IMÁGENES =========
    def cargar_img(self, ruta):
        return tk.PhotoImage(file=ruta)

    def mostrar_nota(self, nota):
        ruta = NOTAS_IMAGEN[nota]
        self.current_img_ref = self.cargar_img(ruta)

        if self.current_img_obj:
            self.canvas.delete(self.current_img_obj)

        self.current_img_obj = self.canvas.create_image(
            self.note_x, self.note_y, anchor="nw", image=self.current_img_ref
        )

    def limpiar_nota(self):
        if self.current_img_obj:
            self.canvas.delete(self.current_img_obj)
            self.current_img_obj = None

    def mostrar_fx(self, tipo):
        ruta = resource_path("Recursos/nota_buena.png") if tipo == "buena" else resource_path("Recursos/nota_mala.png")
        self.fx_img_ref = self.cargar_img(ruta)

        if self.fx_img_obj:
            self.canvas.delete(self.fx_img_obj)

        self.fx_img_obj = self.canvas.create_image(
            self.fx_x, self.fx_y, anchor="nw", image=self.fx_img_ref
        )

        self.root.update()
        time.sleep(0.35)
        self.canvas.delete(self.fx_img_obj)
        self.fx_img_obj = None

    # ========= TIMER =========
    def iniciar_timer(self):
        self.tiempo_restante = 8
        self.timer_running = True
        self.actualizar_timer()

    def actualizar_timer(self):
        if not self.timer_running:
            return

        if self.tiempo_restante > 0:
            self.canvas.itemconfig(self.timer_text, text=str(self.tiempo_restante))
            self.tiempo_restante -= 1
            self.root.after(1000, self.actualizar_timer)
        else:
            self.canvas.itemconfig(self.timer_text, text="0")
            self.perder()

    # ========= RESULTADOS =========
    def perder(self):
        self.timer_running = False
        self.accepting_input = False

        self.canvas.create_text(
            110, 150,
            text="¡Perdiste!",
            fill="#f62c00",
            font=("Arial", 24, "bold"),
            tags="mensaje"
        )

        self.btn_start.config(text="Jugar", state="normal")

    def ganar(self):
        self.timer_running = False
        self.accepting_input = False

        self.canvas.create_text(
            110, 150,
            text="¡Ganaste!",
            fill="#64ff9e",
            font=("Arial", 24, "bold"),
            tags="mensaje"
        )

        self.btn_start.config(text="Jugar", state="normal")

    # ========= JUEGO =========
    def nuevo_juego(self):
        self.btn_start.config(text="En progreso", state="disabled")

        self.limpiar_nota()
        self.canvas.delete("mensaje")

        self.notas_personales.config(state="normal")
        self.notas_personales.delete("1.0", tk.END)

        self.canvas.delete(self.timer_text)
        self.timer_text = self.canvas.create_text(
            194, 48, text="8", fill="white", font=("Arial", 24, "bold")
        )

        self.tiempo_restante = 8
        self.timer_running = False

        self.sequence = [str(random.randint(1, 3)) for _ in range(random.randint(4, 8))]
        self.user_index = 0
        self.accepting_input = False

        self.root.after(2000, lambda: Thread(target=self.mostrar_secuencia, daemon=True).start())

    def mostrar_secuencia(self):
        self.notas_personales.config(state="normal")

        time.sleep(0.5)
        for nota in self.sequence:
            self.accepting_input = False
            self.mostrar_nota(nota)
            time.sleep(0.7)
            self.limpiar_nota()
            time.sleep(0.25)

        self.accepting_input = True
        self.notas_personales.config(state="disabled")

        self.iniciar_timer()

    def key_pressed(self, event):
        if not self.accepting_input or self.tiempo_restante <= 0:
            return

        tecla = event.keysym.lower()
        key_to_note = {"z": "1", "x": "2", "c": "3"}

        if tecla not in key_to_note:
            return

        nota = key_to_note[tecla]
        correcta = self.sequence[self.user_index]

        if nota == correcta:
            self.mostrar_fx("buena")
            self.user_index += 1
            if self.user_index == len(self.sequence):
                self.ganar()
        else:
            self.mostrar_fx("mala")
            self.user_index = 0


# ========= INICIO DEL PROGRAMA =========
if __name__ == "__main__":
    root = tk.Tk()
    root.iconbitmap(resource_path("Recursos/iconito.ico"))
    juego = Ensamble(root)
    root.mainloop()
