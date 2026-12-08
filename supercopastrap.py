"""SupercopaStrap - safe performance helper for Roblox / Realistic Street Soccer.
Only changes the Roblox process priority while this app is running. It never
patches game assets, injects code, changes memory, or edits Roblox settings.
"""
from __future__ import annotations
import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import webbrowser
import threading
import time

PLACE_ID = "14315258385"
GAME_URL = f"roblox://experiences/start?placeId={PLACE_ID}"

try:
    import psutil
except ImportError:
    psutil = None

class SupercopaStrap:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("SupercopaStrap | Realistic Street Soccer")
        self.root.geometry("760x520")
        self.root.minsize(700, 480)
        self.root.configure(bg="#10121b")
        self.original_priorities = {}
        self.boost_enabled = False
        self.running = True
        self._style()
        self._build()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(1000, self.refresh_status)

    def _style(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("TFrame", background="#10121b")
        s.configure("TLabel", background="#10121b", foreground="#eef2ff", font=("Segoe UI", 10))
        s.configure("Title.TLabel", font=("Segoe UI", 23, "bold"), foreground="#ffffff")
        s.configure("Sub.TLabel", foreground="#9ca8c9")
        s.configure("TButton", font=("Segoe UI", 10, "bold"), padding=10)
        s.map("TButton", background=[("active", "#5865f2")])

    def _build(self):
        outer = ttk.Frame(self.root, padding=24)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="SUPERCOPA", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="STRAP  /  REALISTIC STREET SOCCER", foreground="#59e1e8",
                  background="#10121b", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 18))

        panel = tk.Frame(outer, bg="#191d2b", padx=18, pady=16,
                         highlightbackground="#30384d", highlightthickness=1)
        panel.pack(fill="x")
        tk.Label(panel, text="PERFIL DE JOGO", bg="#191d2b", fg="#ffffff",
                 font=("Segoe UI", 13, "bold")).pack(anchor="w")
        tk.Label(panel, text="Realistic Street Soccer  •  Place ID 14315258385",
                 bg="#191d2b", fg="#aeb9d5", font=("Segoe UI", 10)).pack(anchor="w", pady=(5, 12))
        ttk.Button(panel, text="INICIAR REALISTIC STREET SOCCER",
                   command=self.launch_game).pack(anchor="w")

        tk.Label(outer, text="OTIMIZAÇÃO SEGURA", bg="#10121b", fg="#ffffff",
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(22, 8))
        self.boost_button = ttk.Button(outer, text="ATIVAR PRIORIDADE ACIMA DO NORMAL",
                                       command=self.toggle_boost)
        self.boost_button.pack(fill="x")
        self.status = ttk.Label(outer, text="Aguardando Roblox...", style="Sub.TLabel")
        self.status.pack(anchor="w", pady=(9, 0))

        tk.Label(outer, text="TEXTURAS E GRÁFICOS", bg="#10121b", fg="#ffffff",
                 font=("Segoe UI", 14, "bold")).pack(anchor="w", pady=(22, 6))
        tk.Label(outer,
                 text=("Para reduzir texturas/efeitos sem modificar arquivos do cliente: "
                       "entre no Roblox > Esc > Settings > Graphics Mode: Manual > "
                       "Graphics Quality: nível 1. Isso usa o controle oficial do jogo."),
                 bg="#10121b", fg="#c4cce0", justify="left", wraplength=690,
                 font=("Segoe UI", 10)).pack(anchor="w")
        ttk.Button(outer, text="ABRIR AJUDA DE CONFIGURAÇÃO",
                   command=self.show_graphics_help).pack(anchor="w", pady=(10, 0))

        tk.Label(outer,
                 text="Sem injeção • Sem edição de texturas • Sem Fast Flags não documentadas • Configuração reversível",
                 bg="#10121b", fg="#6f7c9c", font=("Segoe UI", 8)).pack(side="bottom", anchor="w", pady=(18, 0))

    def launch_game(self):
        try:
            webbrowser.open(GAME_URL)
            self.status.config(text="Solicitação de abertura enviada ao Roblox.")
        except Exception as exc:
            messagebox.showerror("Não foi possível abrir", str(exc))

    def toggle_boost(self):
        if psutil is None:
            messagebox.showwarning("Dependência ausente",
                "Instale as dependências executando instalar.bat e abra novamente.")
            return
        if self.boost_enabled:
            self.restore_priorities()
            self.boost_enabled = False
            self.boost_button.config(text="ATIVAR PRIORIDADE ACIMA DO NORMAL")
            self.status.config(text="Prioridade original restaurada.")
            return
        changed = self.apply_priority()
        if changed:
            self.boost_enabled = True
            self.boost_button.config(text="DESATIVAR E RESTAURAR PRIORIDADE")
            self.status.config(text=f"Prioridade temporária aplicada em {changed} processo(s) Roblox.")
        else:
            self.status.config(text="Roblox não encontrado. Abra o jogo primeiro e tente novamente.")

    def apply_priority(self):
        changed = 0
        for proc in psutil.process_iter(["pid", "name"]):
            try:
                if (proc.info["name"] or "").lower() == "robloxplayerbeta.exe":
                    p = psutil.Process(proc.info["pid"])
                    self.original_priorities[p.pid] = p.nice()
                    p.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
                    changed += 1
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return changed

    def restore_priorities(self):
        if psutil is None:
            return
        for pid, priority in list(self.original_priorities.items()):
            try:
                psutil.Process(pid).nice(priority)
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        self.original_priorities.clear()

    def refresh_status(self):
        if not self.running:
            return
        if psutil is not None:
            found = any((p.info.get("name") or "").lower() == "robloxplayerbeta.exe"
                        for p in psutil.process_iter(["name"]))
            if found and not self.boost_enabled:
                self.status.config(text="Roblox detectado. Otimização opcional disponível.")
        self.root.after(2500, self.refresh_status)

    def show_graphics_help(self):
        messagebox.showinfo("Gráficos no Roblox",
            "1. Entre no Realistic Street Soccer.\n"
            "2. Pressione Esc e abra Settings.\n"
            "3. Defina Graphics Mode como Manual.\n"
            "4. Coloque Graphics Quality no nível 1.\n"
            "5. Feche o menu e teste uma partida.\n\n"
            "O SupercopaStrap não apaga nem substitui texturas do cliente. "
            "Assim, o jogo continua usando os recursos oficiais e atualizados.")

    def close(self):
        self.running = False
        self.restore_priorities()
        self.root.destroy()

if __name__ == "__main__":
    app = tk.Tk()
    SupercopaStrap(app)
    app.mainloop()
