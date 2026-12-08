"""SupercopaStrap - interface + local Fast Flag profile editor.
The editor stores/imports/exports JSON profiles only. It does not inject code,
patch Roblox assets, modify process memory, or write experimental flags to Roblox.
"""
from __future__ import annotations
import json, os, subprocess, webbrowser, tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
PROFILE_FILE = APP_DIR / "flags_profile.json"
PLACE_ID = "14315258385"
GAME_URL = f"roblox://experiences/start?placeId={PLACE_ID}"
BG = "#0b0d16"; PANEL = "#141827"; PANEL2 = "#1b2133"
PURPLE = "#9b72ff"; CYAN = "#45d9e8"; TEXT = "#f2f4ff"; MUTED = "#929bb5"
GREEN = "#56d69a"; RED = "#ff7188"

try:
    import psutil
except ImportError:
    psutil = None

class App:
    def __init__(self, root):
        self.root=root; self.root.title("SupercopaStrap"); self.root.geometry("1120x720")
        self.root.minsize(940,620); self.root.configure(bg=BG)
        self.flags=[]; self.current_page="home"; self.boosted={}
        self.load_profile(); self.style(); self.build(); self.show_page("home")
        self.root.protocol("WM_DELETE_WINDOW", self.close)

    def style(self):
        s=ttk.Style(); s.theme_use("clam")
        s.configure("Treeview", background=PANEL, fieldbackground=PANEL, foreground=TEXT,
                    rowheight=36, borderwidth=0, font=("Segoe UI",10))
        s.configure("Treeview.Heading", background=PANEL2, foreground=MUTED,
                    relief="flat", font=("Segoe UI",9,"bold"))
        s.map("Treeview", background=[("selected","#30254c")], foreground=[("selected",TEXT)])
        s.configure("TCombobox", fieldbackground=PANEL2, background=PANEL2, foreground=TEXT)
        s.configure("Vertical.TScrollbar", background=PANEL2, troughcolor=BG, bordercolor=BG)

    def button(self,parent,label,cmd,primary=False):
        b=tk.Button(parent,text=label,command=cmd,bg=(PURPLE if primary else PANEL2),
          fg=("#0b0d16" if primary else TEXT),activebackground=CYAN,activeforeground=BG,
          relief="flat",bd=0,padx=15,pady=10,font=("Segoe UI",9,"bold"),cursor="hand2")
        return b

    def build(self):
        shell=tk.Frame(self.root,bg=BG); shell.pack(fill="both",expand=True)
        side=tk.Frame(shell,bg="#101321",width=220); side.pack(side="left",fill="y"); side.pack_propagate(False)
        brand=tk.Frame(side,bg="#101321"); brand.pack(fill="x",padx=18,pady=(24,30))
        tk.Label(brand,text="◉  SUPERCOPA",bg="#101321",fg=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w")
        tk.Label(brand,text="STRAP  •  ROBLOX TOOLKIT",bg="#101321",fg=CYAN,font=("Segoe UI",8,"bold")).pack(anchor="w",pady=(4,0))
        self.nav={}
        for key,label,ico in [("home","Visão geral","⌂"),("flags","Editor de Flags","⚑"),("performance","Desempenho","◉"),("about","Sobre","ⓘ")]:
            b=tk.Button(side,text=f"  {ico}    {label}",anchor="w",command=lambda k=key:self.show_page(k),
                bg="#101321",fg=MUTED,activebackground="#24213b",activeforeground=TEXT,
                relief="flat",bd=0,padx=18,pady=14,font=("Segoe UI",10,"bold"),cursor="hand2")
            b.pack(fill="x",padx=8,pady=2); self.nav[key]=b
        tk.Frame(side,bg="#292e42",height=1).pack(fill="x",side="bottom",padx=16,pady=(0,15))
        tk.Label(side,text="v0.2.0  •  STREET SOCCER",bg="#101321",fg="#626d89",
                 font=("Segoe UI",8,"bold")).pack(side="bottom",pady=(0,20))
        self.main=tk.Frame(shell,bg=BG); self.main.pack(side="left",fill="both",expand=True)
        top=tk.Frame(self.main,bg=BG); top.pack(fill="x",padx=30,pady=(24,10))
        self.breadcrumb=tk.Label(top,text="PAINEL / VISÃO GERAL",bg=BG,fg=MUTED,font=("Segoe UI",9,"bold"))
        self.breadcrumb.pack(side="left")
        tk.Label(top,text="●  PERFIL: REALISTIC STREET SOCCER",bg=BG,fg=GREEN,font=("Segoe UI",8,"bold")).pack(side="right")
        self.body=tk.Frame(self.main,bg=BG); self.body.pack(fill="both",expand=True,padx=30,pady=16)

    def clear(self):
        for w in self.body.winfo_children(): w.destroy()

    def heading(self,title,sub):
        tk.Label(self.body,text=title,bg=BG,fg=TEXT,font=("Segoe UI",23,"bold")).pack(anchor="w")
        tk.Label(self.body,text=sub,bg=BG,fg=MUTED,font=("Segoe UI",10)).pack(anchor="w",pady=(5,20))

    def card(self,parent,title,value,desc,accent=PURPLE):
        f=tk.Frame(parent,bg=PANEL,highlightthickness=1,highlightbackground="#252b40",padx=18,pady=16)
        tk.Frame(f,bg=accent,width=4).pack(side="left",fill="y",padx=(0,14))
        inner=tk.Frame(f,bg=PANEL); inner.pack(side="left",fill="both",expand=True)
        tk.Label(inner,text=title.upper(),bg=PANEL,fg=MUTED,font=("Segoe UI",8,"bold")).pack(anchor="w")
        tk.Label(inner,text=value,bg=PANEL,fg=TEXT,font=("Segoe UI",20,"bold")).pack(anchor="w",pady=4)
        tk.Label(inner,text=desc,bg=PANEL,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w")
        return f

    def show_page(self,key):
        self.current_page=key
        for k,b in self.nav.items(): b.configure(bg=("#27213d" if k==key else "#101321"),fg=(TEXT if k==key else MUTED))
        self.clear()
        names={"home":"PAINEL / VISÃO GERAL","flags":"FERRAMENTAS / EDITOR DE FLAGS",
               "performance":"MONITORAMENTO / DESEMPENHO","about":"SUPERCOPASTRAP / SOBRE"}
        self.breadcrumb.configure(text=names[key])
        {"home":self.home,"flags":self.flags_page,"performance":self.performance_page,"about":self.about_page}[key]()

    def home(self):
        self.heading("Olá, jogador. 👋","Seu centro de controle para o Realistic Street Soccer.")
        row=tk.Frame(self.body,bg=BG); row.pack(fill="x")
        for title,value,desc,accent in [
          ("Perfil ativo","Street Soccer","Place ID 14315258385",PURPLE),
          ("Flags locais",str(len(self.flags)),"Itens no seu editor JSON",CYAN),
          ("Status de segurança","Local","Sem injeção ou patch no cliente",GREEN)]:
            self.card(row,title,value,desc,accent).pack(side="left",fill="both",expand=True,padx=(0,12))
        hero=tk.Frame(self.body,bg=PANEL,highlightthickness=1,highlightbackground="#252b40",padx=24,pady=22)
        hero.pack(fill="x",pady=22)
        tk.Label(hero,text="REALISTIC STREET SOCCER",bg=PANEL,fg=CYAN,font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(hero,text="Prepare seu jogo.",bg=PANEL,fg=TEXT,font=("Segoe UI",22,"bold")).pack(anchor="w",pady=(6,2))
        tk.Label(hero,text="Abra a experiência e ajuste os gráficos pelo menu oficial do Roblox.",bg=PANEL,fg=MUTED,font=("Segoe UI",10)).pack(anchor="w",pady=(0,16))
        self.button(hero,"▶  INICIAR JOGO",self.launch,True).pack(anchor="w")
        lower=tk.Frame(self.body,bg=BG); lower.pack(fill="both",expand=True)
        box=tk.Frame(lower,bg=PANEL,padx=18,pady=16); box.pack(side="left",fill="both",expand=True,padx=(0,12))
        tk.Label(box,text="ACESSO RÁPIDO",bg=PANEL,fg=TEXT,font=("Segoe UI",11,"bold")).pack(anchor="w",pady=(0,12))
        self.button(box,"⚑  Abrir editor de Flags",lambda:self.show_page("flags")).pack(anchor="w",pady=4)
        self.button(box,"◉  Ver desempenho",lambda:self.show_page("performance")).pack(anchor="w",pady=4)
        note=tk.Frame(lower,bg="#171b2b",padx=18,pady=16); note.pack(side="left",fill="both",expand=True)
        tk.Label(note,text="OTIMIZAÇÃO SEGURA",bg="#171b2b",fg=GREEN,font=("Segoe UI",10,"bold")).pack(anchor="w")
        tk.Label(note,text="Use Graphics Mode: Manual e Graphics Quality: 1 nas configurações do Roblox. O editor guarda Flags em JSON; não aplica chaves experimentais automaticamente.",bg="#171b2b",fg=MUTED,wraplength=360,justify="left",font=("Segoe UI",9)).pack(anchor="w",pady=10)

    def flags_page(self):
        self.heading("Editor de Flags","Crie, organize, pesquise e exporte seu perfil local em JSON.")
        toolbar=tk.Frame(self.body,bg=BG); toolbar.pack(fill="x",pady=(0,12))
        self.search=tk.StringVar()
        ent=tk.Entry(toolbar,textvariable=self.search,bg=PANEL,fg=TEXT,insertbackground=TEXT,relief="flat",font=("Segoe UI",10))
        ent.pack(side="left",fill="x",expand=True,ipady=11,padx=(0,8)); ent.insert(0,"Pesquisar por nome...")
        self.button(toolbar,"＋  Adicionar Flag",self.add_flag,True).pack(side="left",padx=4)
        self.button(toolbar,"Importar",self.import_flags).pack(side="left",padx=4)
        self.button(toolbar,"Exportar JSON",self.export_flags).pack(side="left",padx=4)
        self.search.trace_add("write",lambda *_:self.refresh_tree())
        tablewrap=tk.Frame(self.body,bg=PANEL); tablewrap.pack(fill="both",expand=True)
        cols=("enabled","name","type","value")
        self.tree=ttk.Treeview(tablewrap,columns=cols,show="headings",selectmode="browse")
        for c,t,w in [("enabled","ATIVA",75),("name","NOME DA FLAG",390),("type","TIPO",120),("value","VALOR",260)]:
            self.tree.heading(c,text=t); self.tree.column(c,width=w,anchor="w")
        self.tree.pack(fill="both",expand=True,padx=8,pady=8)
        self.tree.bind("<Double-1>",lambda e:self.edit_selected())
        foot=tk.Frame(self.body,bg=BG); foot.pack(fill="x",pady=10)
        tk.Label(foot,text="Dica: duplo clique em uma linha para editar. Clique em Alternar para ativar/desativar no perfil.",bg=BG,fg=MUTED,font=("Segoe UI",9)).pack(side="left")
        self.button(foot,"Editar",self.edit_selected).pack(side="right",padx=4)
        self.button(foot,"Alternar",self.toggle_selected).pack(side="right",padx=4)
        self.button(foot,"Excluir",self.delete_selected).pack(side="right",padx=4)
        self.refresh_tree()

    def refresh_tree(self):
        if not hasattr(self,"tree") or not self.tree.winfo_exists(): return
        self.tree.delete(*self.tree.get_children())
        q=self.search.get().strip().lower() if hasattr(self,"search") else ""
        for i,f in enumerate(self.flags):
            if q and q not in f["name"].lower(): continue
            self.tree.insert("", "end", iid=str(i), values=("●" if f["enabled"] else "○",f["name"],f["type"],f["value"]))

    def selected(self):
        sel=self.tree.selection()
        return int(sel[0]) if sel else None

    def flag_dialog(self,index=None):
        old=self.flags[index].copy() if index is not None else {"name":"","type":"Boolean","value":"true","enabled":True}
        win=tk.Toplevel(self.root); win.title("Editar Flag" if index is not None else "Nova Flag")
        win.configure(bg=BG); win.geometry("440x390"); win.resizable(False,False); win.transient(self.root); win.grab_set()
        pad=tk.Frame(win,bg=BG,padx=24,pady=22); pad.pack(fill="both",expand=True)
        tk.Label(pad,text="CONFIGURAÇÃO DA FLAG",bg=BG,fg=CYAN,font=("Segoe UI",9,"bold")).pack(anchor="w")
        tk.Label(pad,text="Dados do perfil",bg=BG,fg=TEXT,font=("Segoe UI",19,"bold")).pack(anchor="w",pady=(4,18))
        def field(label):
            tk.Label(pad,text=label,bg=BG,fg=MUTED,font=("Segoe UI",9,"bold")).pack(anchor="w",pady=(7,4))
        field("NOME")
        name=tk.Entry(pad,bg=PANEL,fg=TEXT,insertbackground=TEXT,relief="flat"); name.pack(fill="x",ipady=8); name.insert(0,old["name"])
        field("TIPO")
        typ=ttk.Combobox(pad,values=["Boolean","Integer","Double","String"],state="readonly"); typ.pack(fill="x",ipady=4); typ.set(old["type"])
        field("VALOR")
        val=tk.Entry(pad,bg=PANEL,fg=TEXT,insertbackground=TEXT,relief="flat"); val.pack(fill="x",ipady=8); val.insert(0,str(old["value"]))
        enabled=tk.BooleanVar(value=old["enabled"])
        tk.Checkbutton(pad,text="Ativa no perfil exportado",variable=enabled,bg=BG,fg=TEXT,selectcolor=PANEL,activebackground=BG,activeforeground=TEXT).pack(anchor="w",pady=9)
        def save():
            n=name.get().strip(); t=typ.get(); v=val.get().strip()
            if not n: messagebox.showerror("Campo obrigatório","Informe o nome da Flag.",parent=win); return
            try:
                if t=="Boolean" and v.lower() not in ("true","false"): raise ValueError("Boolean aceita true ou false.")
                if t=="Integer": int(v)
                if t=="Double": float(v)
            except ValueError as e: messagebox.showerror("Valor inválido",str(e),parent=win); return
            item={"name":n,"type":t,"value":v,"enabled":enabled.get()}
            if index is None: self.flags.append(item)
            else: self.flags[index]=item
            self.save_profile(); win.destroy(); self.refresh_tree()
        self.button(pad,"Salvar no perfil",save,True).pack(anchor="e",pady=(8,0))
        win.bind("<Return>",lambda e:save())

    def add_flag(self): self.flag_dialog()
    def edit_selected(self):
        i=self.selected()
        if i is None: messagebox.showinfo("Editor","Selecione uma Flag."); return
        self.flag_dialog(i)
    def toggle_selected(self):
        i=self.selected()
        if i is None:return
        self.flags[i]["enabled"]=not self.flags[i]["enabled"]; self.save_profile(); self.refresh_tree()
    def delete_selected(self):
        i=self.selected()
        if i is None:return
        if messagebox.askyesno("Excluir","Remover esta Flag do perfil local?"):
            self.flags.pop(i); self.save_profile(); self.refresh_tree()

    def import_flags(self):
        p=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not p:return
        try:
            data=json.loads(Path(p).read_text(encoding="utf-8"))
            rows=data.get("flags",data) if isinstance(data,dict) else data
            if not isinstance(rows,list): raise ValueError("Formato esperado: lista JSON ou objeto com 'flags'.")
            cleaned=[]
            for f in rows:
                if not isinstance(f,dict) or not all(k in f for k in ("name","type","value")): raise ValueError("Uma Flag não contém name, type e value.")
                if f["type"] not in ("Boolean","Integer","Double","String"): raise ValueError("Tipo de Flag desconhecido.")
                cleaned.append({"name":str(f["name"]),"type":f["type"],"value":str(f["value"]),"enabled":bool(f.get("enabled",True))})
            self.flags=cleaned; self.save_profile(); self.refresh_tree()
            messagebox.showinfo("Importação concluída",f"{len(cleaned)} Flags importadas para o perfil local. Nada foi aplicado ao Roblox.")
        except Exception as e: messagebox.showerror("Falha ao importar",str(e))

    def export_flags(self):
        p=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")],initialfile="SupercopaStrap_Flags.json")
        if not p:return
        try:
            Path(p).write_text(json.dumps({"format":"SupercopaStrapFlags","version":1,"flags":self.flags},indent=2,ensure_ascii=False),encoding="utf-8")
            messagebox.showinfo("Exportação concluída","Perfil JSON exportado. Este arquivo é um perfil editável; não é aplicado automaticamente ao Roblox.")
        except Exception as e: messagebox.showerror("Erro",str(e))

    def load_profile(self):
        try:
            d=json.loads(PROFILE_FILE.read_text(encoding="utf-8")); self.flags=d.get("flags",[])
        except (OSError,ValueError,AttributeError): self.flags=[]
    def save_profile(self):
        PROFILE_FILE.write_text(json.dumps({"format":"SupercopaStrapFlags","version":1,"flags":self.flags},indent=2,ensure_ascii=False),encoding="utf-8")

    def launch(self):
        try: os.startfile(GAME_URL)
        except Exception:
            webbrowser.open("https://www.roblox.com/games/"+PLACE_ID+"/Realistic-Street-Soccer")

    def performance_page(self):
        self.heading("Desempenho","Diagnóstico básico do Windows e do processo Roblox.")
        wrap=tk.Frame(self.body,bg=BG); wrap.pack(fill="x")
        self.cpu=tk.StringVar(value="—"); self.ram=tk.StringVar(value="—"); self.game=tk.StringVar(value="Não detectado")
        for title,var,desc,col in [("CPU",self.cpu,"Uso total do processador",PURPLE),("MEMÓRIA",self.ram,"Memória física em uso",CYAN),("ROBLOX",self.game,"Estado do processo",GREEN)]:
            self.card(wrap,title,var.get(),desc,col).pack(side="left",fill="both",expand=True,padx=(0,12))
        self.metrics=wrap
        self.button(self.body,"Atualizar diagnóstico",self.update_metrics,True).pack(anchor="w",pady=18)
        tk.Label(self.body,text="O SupercopaStrap não promete ganhos fixos de FPS. O resultado depende de CPU, GPU, temperatura, drivers, rede e do próprio jogo.",bg=BG,fg=MUTED,wraplength=800,justify="left").pack(anchor="w")
        self.update_metrics()
    def update_metrics(self):
        if psutil is None:
            messagebox.showwarning("Dependência ausente","Instale psutil com: py -m pip install psutil"); return
        cpu=f"{psutil.cpu_percent(interval=0.3):.0f}%"; ram=f"{psutil.virtual_memory().percent:.0f}%"
        found=any((p.info.get("name") or "").lower()=="robloxplayerbeta.exe" for p in psutil.process_iter(["name"]))
        vals=[cpu,ram,"Em execução" if found else "Não detectado"]
        for i,w in enumerate(self.metrics.winfo_children()):
            inner=w.winfo_children()[-1]
            # value is the second label inside the card
            labels=[x for x in inner.winfo_children() if isinstance(x,tk.Label)]
            if len(labels)>1: labels[1].configure(text=vals[i])

    def about_page(self):
        self.heading("Sobre o SupercopaStrap","Uma ferramenta independente para organizar perfis e abrir seu jogo favorito.")
        panel=tk.Frame(self.body,bg=PANEL,padx=22,pady=22); panel.pack(fill="x")
        tk.Label(panel,text="SUPERCOPASTRAP  v0.2.0",bg=PANEL,fg=TEXT,font=("Segoe UI",17,"bold")).pack(anchor="w")
        tk.Label(panel,text="Perfil inicial: Realistic Street Soccer • Place ID 14315258385",bg=PANEL,fg=CYAN).pack(anchor="w",pady=8)
        tk.Label(panel,text="O editor mantém as Flags em um arquivo JSON local e permite importar/exportar perfis. Não injeta código, não altera memória do jogo, não remove texturas e não grava Fast Flags experimentais no diretório Roblox. Flags desconhecidas podem ser ignoradas pelo jogo ou causar comportamento inesperado se aplicadas por ferramentas externas.",bg=PANEL,fg=MUTED,wraplength=850,justify="left").pack(anchor="w",pady=8)

    def close(self):
        self.root.destroy()

if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
