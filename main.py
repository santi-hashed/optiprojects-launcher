from io import BytesIO
import json
import os
import subprocess
import threading
from tkinter import filedialog, messagebox
import customtkinter as ctk
from PIL import Image
import requests
import tienda  # Asegúrate de tener tienda.py en la misma carpeta

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

ARCHIVO_JUEGOS_MANUALES = "juegos_manuales.json"


class LauncherApp(ctk.CTk):

  def __init__(self):
    super().__init__()

    self.title("Mi Launcher Gamer")
    self.geometry("950x600")
    self.minsize(800, 500)

    self.grid_columnconfigure(1, weight=1)
    self.grid_rowconfigure(0, weight=1)

    # --- BARRA LATERAL ---
    self.sidebar = ctk.CTkFrame(self, width=200, corner_radius=0)
    self.sidebar.grid(row=0, column=0, sticky="nsew")
    self.sidebar.grid_rowconfigure(4, weight=1)

    self.logo_label = ctk.CTkLabel(
        self.sidebar, text="🚀 MI LAUNCHER", font=("Arial", 20, "bold")
    )
    self.logo_label.grid(row=0, column=0, padx=20, pady=(25, 30))

    self.btn_biblioteca = ctk.CTkButton(
        self.sidebar,
        text="📚 Biblioteca",
        height=40,
        font=("Arial", 14, "bold"),
        command=self.mostrar_biblioteca,
    )
    self.btn_biblioteca.grid(row=1, column=0, padx=20, pady=10, sticky="ew")

    self.btn_tienda = ctk.CTkButton(
        self.sidebar,
        text="🛒 Tienda",
        height=40,
        font=("Arial", 14, "bold"),
        fg_color="#1e293b",
        hover_color="#334155",
        command=self.mostrar_tienda,
    )
    self.btn_tienda.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

    self.btn_agregar_pc = ctk.CTkButton(
        self.sidebar,
        text="+ Agregar de mi PC",
        height=35,
        fg_color="transparent",
        border_width=1,
        command=self.agregar_juego_manual,
    )
    self.btn_agregar_pc.grid(row=5, column=0, padx=20, pady=20, sticky="ew")

    # --- CONTENEDOR DERECHO ---
    self.contenedor = ctk.CTkFrame(self, corner_radius=0, fg_color="#0f172a")
    self.contenedor.grid(row=0, column=1, sticky="nsew")

    self.mostrar_biblioteca()

  def limpiar_contenedor(self):
    for widget in self.contenedor.winfo_children():
      widget.destroy()

  def actualizar_botones_menu(self, activo):
    if activo == "biblioteca":
      self.btn_biblioteca.configure(fg_color="#2563eb")
      self.btn_tienda.configure(fg_color="#1e293b")
    else:
      self.btn_tienda.configure(fg_color="#2563eb")
      self.btn_biblioteca.configure(fg_color="#1e293b")

  def cargar_caratula_en_segundo_plano(self, appid, label_destino):
    """Descarga la portada oficial desde Steam sin trabar la ventana."""
    if not appid:
      return

    def tarea():
      url = f"https://steamstatic.com{appid}/header.jpg"
      try:
        r = requests.get(url, timeout=6)
        if r.status_code == 200:
          img_pil = Image.open(BytesIO(r.content))
          ctk_img = ctk.CTkImage(
              light_image=img_pil, dark_image=img_pil, size=(160, 75)
          )

          def aplicar():
            if label_destino.winfo_exists():
              label_destino.configure(image=ctk_img, text="")

          self.after(0, aplicar)
      except Exception:
        pass

    threading.Thread(target=tarea, daemon=True).start()

  # ==========================================
  # SECCIÓN 1: BIBLIOTECA
  # ==========================================
  def mostrar_biblioteca(self):
    self.limpiar_contenedor()
    self.actualizar_botones_menu("biblioteca")

    titulo = ctk.CTkLabel(
        self.contenedor, text="Mi Biblioteca", font=("Arial", 24, "bold")
    )
    titulo.pack(pady=(20, 10), padx=25, anchor="w")

    scroll = ctk.CTkScrollableFrame(self.contenedor, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=20, pady=5)

    juegos_encontrados = []

    if os.path.exists("Juegos"):
      for carpeta_id in os.listdir("Juegos"):
        ruta_carpeta = os.path.join("Juegos", carpeta_id)
        if os.path.isdir(ruta_carpeta):
          exe = tienda.buscar_ejecutable(ruta_carpeta)
          if exe:
            juegos_encontrados.append({
                "nombre": carpeta_id.replace("_", " ").title(),
                "ruta_exe": exe,
                "origen": "Instalado desde Tienda",
            })

    if os.path.exists(ARCHIVO_JUEGOS_MANUALES):
      try:
        with open(ARCHIVO_JUEGOS_MANUALES, "r", encoding="utf-8") as f:
          manuales = json.load(f)
          for j in manuales:
            if os.path.exists(j["ruta_exe"]):
              juegos_encontrados.append({
                  "nombre": j["nombre"],
                  "ruta_exe": j["ruta_exe"],
                  "origen": "Agregado desde PC",
              })
      except Exception:
        pass

    if not juegos_encontrados:
      ctk.CTkLabel(
          scroll,
          text=(
              "Aún no tienes juegos en tu biblioteca.\nVe a la Tienda para"
              " descargar o agrega un .exe desde tu PC."
          ),
          font=("Arial", 14),
          text_color="gray",
      ).pack(pady=50)
      return

    for juego in juegos_encontrados:
      tarjeta = ctk.CTkFrame(scroll, corner_radius=10, fg_color="#1e293b")
      tarjeta.pack(fill="x", pady=6, padx=5)

      info = ctk.CTkFrame(tarjeta, fg_color="transparent")
      info.pack(side="left", padx=15, pady=12)

      ctk.CTkLabel(info, text=juego["nombre"], font=("Arial", 16, "bold")).pack(
          anchor="w"
      )
      ctk.CTkLabel(
          info, text=juego["origen"], font=("Arial", 12), text_color="#94a3b8"
      ).pack(anchor="w")

      btn_jugar = ctk.CTkButton(
          tarjeta,
          text="▶ JUGAR",
          fg_color="#16a34a",
          hover_color="#15803d",
          width=120,
          height=36,
          font=("Arial", 13, "bold"),
          command=lambda r=juego["ruta_exe"]: self.ejecutar_juego(r),
      )
      btn_jugar.pack(side="right", padx=15, pady=12)

  def agregar_juego_manual(self):
    ruta_exe = filedialog.askopenfilename(
        title="Selecciona el .exe del juego",
        filetypes=[("Ejecutables", "*.exe")],
    )
    if not ruta_exe:
      return

    nombre_juego = os.path.splitext(os.path.basename(ruta_exe))[0]
    lista = []
    if os.path.exists(ARCHIVO_JUEGOS_MANUALES):
      with open(ARCHIVO_JUEGOS_MANUALES, "r", encoding="utf-8") as f:
        lista = json.load(f)

    lista.append({"nombre": nombre_juego, "ruta_exe": ruta_exe})
    with open(ARCHIVO_JUEGOS_MANUALES, "w", encoding="utf-8") as f:
      json.dump(lista, f, indent=4)

    self.mostrar_biblioteca()

  def ejecutar_juego(self, ruta_exe):
    try:
      subprocess.Popen(ruta_exe, cwd=os.path.dirname(ruta_exe))
    except Exception as e:
      messagebox.showerror("Error", f"No se pudo abrir el juego:\n{e}")

  # ==========================================
  # SECCIÓN 2: TIENDA
  # ==========================================
  def mostrar_tienda(self):
    self.limpiar_contenedor()
    self.actualizar_botones_menu("tienda")

    titulo = ctk.CTkLabel(
        self.contenedor,
        text="Tienda de Juegos Optimizados",
        font=("Arial", 24, "bold"),
    )
    titulo.pack(pady=(20, 10), padx=25, anchor="w")

    scroll = ctk.CTkScrollableFrame(self.contenedor, fg_color="transparent")
    scroll.pack(fill="both", expand=True, padx=20, pady=5)

    juegos = tienda.obtener_juegos()

    if not juegos:
      ctk.CTkLabel(
          scroll,
          text=(
              "No se pudo cargar el catálogo.\nVerifica tu enlace Raw en"
              " tienda.py o tu conexión a internet."
          ),
          font=("Arial", 14),
          text_color="#f87171",
      ).pack(pady=40)
      return

    for juego in juegos:
      tarjeta = ctk.CTkFrame(scroll, corner_radius=10, fg_color="#1e293b")
      tarjeta.pack(fill="x", pady=8, padx=5)

      # Espacio para la carátula de Steam (si tiene steam_appid en el JSON)
      appid = juego.get("steam_appid", "")
      if appid:
        lbl_img = ctk.CTkLabel(
            tarjeta,
            text="Cargando...",
            width=160,
            height=75,
            fg_color="#0f172a",
            corner_radius=6,
            font=("Arial", 10),
        )
        lbl_img.pack(side="left", padx=(12, 0), pady=10)
        self.cargar_caratula_en_segundo_plano(appid, lbl_img)

      info = ctk.CTkFrame(tarjeta, fg_color="transparent")
      info.pack(side="left", padx=15, pady=12, fill="x", expand=True)

      ctk.CTkLabel(info, text=juego["nombre"], font=("Arial", 16, "bold")).pack(
          anchor="w"
      )
      if "etiqueta" in juego:
        ctk.CTkLabel(
            info,
            text=juego["etiqueta"],
            text_color="#4ade80",
            font=("Arial", 12),
        ).pack(anchor="w")

      barra = ctk.CTkProgressBar(info, width=280)
      barra.set(0)

      carpeta_juego = os.path.join("Juegos", juego["id"])
      ruta_exe = os.path.join(carpeta_juego, juego.get("ejecutable", ""))
      if not os.path.exists(ruta_exe) and os.path.exists(carpeta_juego):
        ruta_exe = tienda.buscar_ejecutable(carpeta_juego)

      ya_instalado = ruta_exe and os.path.exists(ruta_exe)

      boton = ctk.CTkButton(
          tarjeta,
          text="▶ JUGAR" if ya_instalado else "⬇ INSTALAR",
          fg_color="#16a34a" if ya_instalado else "#2563eb",
          hover_color="#15803d" if ya_instalado else "#1d4ed8",
          width=130,
          height=38,
          font=("Arial", 13, "bold"),
      )
      boton.pack(side="right", padx=15, pady=12)

      def crear_accion(j=juego, b=barra, btn=boton, ex=ruta_exe):
        def accion():
          if ex and os.path.exists(ex):
            self.ejecutar_juego(ex)
            return

          btn.configure(state="disabled", text="Iniciando...")
          b.pack(anchor="w", pady=(8, 0))

          def al_progreso(porcentaje):
            self.after(0, lambda: b.set(porcentaje / 100))
if __name__ == "__main__":
  try:
    app = OptiProjectsLauncher()
    app.mainloop()
  except Exception:
    import traceback
    from tkinter import messagebox
    messagebox.showerror("Error al iniciar", traceback.format_exc())



