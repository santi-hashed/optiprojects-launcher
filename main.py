import json
import os
import subprocess
from tkinter import filedialog, messagebox
import customtkinter as ctk

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

CONFIG_FILE = "opti_library.json"


class OptiProjectsLauncher(ctk.CTk):

  def __init__(self):
    super().__init__()
    self.title("OptiProjects Launcher")
    self.geometry("950x580")
    self.minsize(800, 500)

    self.games = self.load_games()
    self.selected_index = 0 if self.games else None

    self.grid_columnconfigure(1, weight=1)
    self.grid_rowconfigure(0, weight=1)

    # Panel lateral
    self.sidebar = ctk.CTkFrame(self, width=250, corner_radius=0)
    self.sidebar.grid(row=0, column=0, sticky="nsew")
    self.sidebar.grid_rowconfigure(2, weight=1)

    self.logo = ctk.CTkLabel(
        self.sidebar,
        text="OPTIPROJECTS\nLAUNCHER",
        font=ctk.CTkFont(size=20, weight="bold"),
        text_color="#38bdf8",
    )
    self.logo.grid(row=0, column=0, padx=20, pady=(20, 10))

    self.add_btn = ctk.CTkButton(
        self.sidebar,
        text="+ Añadir Juego (.exe)",
        command=self.add_game,
        fg_color="#1e293b",
        hover_color="#334155",
    )
    self.add_btn.grid(row=1, column=0, padx=15, pady=10, sticky="ew")

    self.game_list_frame = ctk.CTkScrollableFrame(
        self.sidebar, label_text="BIBLIOTECA DE OPTI"
    )
    self.game_list_frame.grid(row=2, column=0, padx=10, pady=10, sticky="nsew")

    # Panel principal
    self.main_view = ctk.CTkFrame(self, corner_radius=12, fg_color="#0f172a")
    self.main_view.grid(row=0, column=1, padx=20, pady=20, sticky="nsew")
    self.main_view.grid_rowconfigure(1, weight=1)
    self.main_view.grid_columnconfigure(0, weight=1)

    self.banner = ctk.CTkFrame(
        self.main_view, height=180, fg_color="#1e293b", corner_radius=10
    )
    self.banner.grid(row=0, column=0, padx=20, pady=20, sticky="ew")

    self.game_title = ctk.CTkLabel(
        self.banner,
        text="Bienvenido a OptiProjects",
        font=ctk.CTkFont(size=28, weight="bold"),
    )
    self.game_title.place(relx=0.04, rely=0.35)

    self.game_path_label = ctk.CTkLabel(
        self.banner,
        text="Añade tus juegos de Opti desde el panel izquierdo.",
        font=ctk.CTkFont(size=12),
        text_color="#94a3b8",
    )
    self.game_path_label.place(relx=0.04, rely=0.65)

    self.action_bar = ctk.CTkFrame(self.main_view, fg_color="transparent")
    self.action_bar.grid(row=1, column=0, padx=20, pady=10, sticky="new")

    self.play_btn = ctk.CTkButton(
        self.action_bar,
        text="▶ JUGAR",
        width=180,
        height=48,
        font=ctk.CTkFont(size=18, weight="bold"),
        fg_color="#16a34a",
        hover_color="#15803d",
        command=self.launch_game,
    )
    self.play_btn.pack(side="left", padx=(0, 15))

    self.remove_btn = ctk.CTkButton(
        self.action_bar,
        text="Quitar de la lista",
        width=130,
        height=48,
        fg_color="#7f1d1d",
        hover_color="#991b1b",
        command=self.remove_game,
    )
    self.remove_btn.pack(side="left")

    self.refresh_ui()

  def load_games(self):
    if os.path.exists(CONFIG_FILE):
      try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
          return json.load(f)
      except Exception:
        return []
    return []

  def save_games(self):
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
      json.dump(self.games, f, indent=2, ensure_ascii=False)

  def add_game(self):
    exe_path = filedialog.askopenfilename(
        title="Selecciona el ejecutable del juego de Opti",
        filetypes=[("Ejecutables", "*.exe"), ("Todos los archivos", "*.*")],
    )
    if not exe_path:
      return
    default_name = os.path.splitext(os.path.basename(exe_path))[0]
    dialog = ctk.CTkInputDialog(
        text="Nombre del juego en OptiProjects:", title="Nuevo Juego"
    )
    user_input = dialog.get_input()
    name = (
        user_input.strip()
        if user_input and user_input.strip()
        else default_name
    )
    self.games.append({"name": name, "path": exe_path})
    self.save_games()
    self.selected_index = len(self.games) - 1
    self.refresh_ui()

  def remove_game(self):
    if self.selected_index is None or not self.games:
      return
    self.games.pop(self.selected_index)
    self.save_games()
    self.selected_index = 0 if self.games else None
    self.refresh_ui()

  def select_game(self, index):
    self.selected_index = index
    self.refresh_ui()

  def refresh_ui(self):
    for widget in self.game_list_frame.winfo_children():
      widget.destroy()

    for idx, game in enumerate(self.games):
      is_selected = idx == self.selected_index
      btn = ctk.CTkButton(
          self.game_list_frame,
          text=game["name"],
          anchor="w",
          fg_color="#2563eb" if is_selected else "transparent",
          hover_color="#1d4ed8" if is_selected else "#1e293b",
          command=lambda i=idx: self.select_game(i),
      )
      btn.pack(fill="x", pady=2)

    if self.selected_index is not None and self.games:
      current = self.games[self.selected_index]
      self.game_title.configure(text=current["name"])
      self.game_path_label.configure(text=f"Ruta: {current['path']}")
      self.play_btn.configure(state="normal")
      self.remove_btn.configure(state="normal")
    else:
      self.game_title.configure(text="Biblioteca vacía")
      self.game_path_label.configure(
          text="Pulsa '+ Añadir Juego (.exe)' para agregar tus juegos de Opti."
      )
      self.play_btn.configure(state="disabled")
      self.remove_btn.configure(state="disabled")

  def launch_game(self):
    if self.selected_index is None:
      return
    path = self.games[self.selected_index]["path"]
    if not os.path.exists(path):
      messagebox.showerror(
          "Error", f"No se encontró el archivo:\n{path}"
      )
      return
    try:
      subprocess.Popen([path], cwd=os.path.dirname(path))
    except Exception as e:
      messagebox.showerror("Error al iniciar", str(e))


if __name__ == "__main__":
  app = OptiProjectsLauncher()
  app.mainloop()
