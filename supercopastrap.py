"""SupercopaStrap desktop UI."""
from __future__ import annotations
import json, tkinter as tk
from tkinter import filedialog, messagebox
import customtkinter as ctk
import core

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG="#090B13"; SIDEBAR="#0E1220"; CARD="#141A2A"; CARD2="#1A2235"
PURPLE="#A78BFA"; CYAN="#55DDEB"; WHITE="#F4F6FF"; MUTED="#929DB8"
GREEN="#56D6A0"; RED="#FF7188"; BORDER="#283149"

class SupercopaStrap(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("SupercopaStrap")
        self.geometry("1320x850"); self.minsize(1120,720)
        self.configure(fg_color=BG)
        self.flags=core.load_profile()
        self.page="dashboard"; self.search_var=tk.StringVar()
        self._build_shell(); self.show_page("dashboard")

    def btn(self,parent,text,command,primary=False,width=None):
        return ctk.CTkButton(parent,text=text,command=command,width=width or 130,height=38,
          corner_radius=10,fg_color=PURPLE if primary else CARD2,
          hover_color="#8065D9" if primary else "#28334D",
          text_color="#0B0D16" if primary else WHITE,font=ctk.CTkFont("Segoe UI",10,"bold"))

    def _build_shell(self):
        self.grid_columnconfigure(1,weight=1); self.grid_rowconfigure(0,weight=1)
        self.sidebar=ctk.CTkFrame(self,width=230,corner_radius=0,fg_color=SIDEBAR)
        self.sidebar.grid(row=0,column=0,sticky="nsew"); self.sidebar.grid_propagate(False)
        brand=ctk.CTkFrame(self.sidebar,fg_color="transparent"); brand.pack(fill="x",padx=22,pady=(26,32))
        ctk.CTkLabel(brand,text="◉ SUPERCOPA",font=ctk.CTkFont("Segoe UI",21,"bold"),text_color=WHITE).pack(anchor="w")
        ctk.CTkLabel(brand,text="STRAP  /  PERFORMANCE TOOL",font=ctk.CTkFont("Segoe UI",9,"bold"),text_color=CYAN).pack(anchor="w",pady=(4,0))
        self.nav={}
        for key,label,ico in [("dashboard","Visão geral","⌂"),("flags","Editor de FFlags","⚑"),("performance","Performance","◈"),("pcturbo","PC Turbo","⚡"),("textures","Texturas Roblox","▧"),("ping","Otimização de Ping","⌁"),("servers","Servidores RSS","◎"),("settings","Configurações","⚙")]:
            b=ctk.CTkButton(self.sidebar,text=f"{ico}    {label}",anchor="w",height=46,corner_radius=10,
              fg_color="transparent",hover_color=CARD2,text_color=MUTED,font=ctk.CTkFont("Segoe UI",11,"bold"),
              command=lambda k=key:self.show_page(k))
            b.pack(fill="x",padx=12,pady=4); self.nav[key]=b
        spacer=ctk.CTkFrame(self.sidebar,fg_color="transparent"); spacer.pack(fill="both",expand=True)
        ctk.CTkLabel(self.sidebar,text="REALISTIC STREET SOCCER\nPROFILE • v1.4.0",justify="left",
          text_color="#66728F",font=ctk.CTkFont("Segoe UI",9,"bold")).pack(anchor="w",padx=22,pady=22)
        self.content=ctk.CTkFrame(self,fg_color=BG,corner_radius=0)
        self.content.grid(row=0,column=1,sticky="nsew",padx=0,pady=0)
        top=ctk.CTkFrame(self.content,fg_color=BG,corner_radius=0,height=64)
        top.pack(fill="x",padx=30,pady=(20,4))
        self.crumb=ctk.CTkLabel(top,text="DASHBOARD  /  OVERVIEW",text_color=MUTED,font=ctk.CTkFont("Segoe UI",10,"bold"))
        self.crumb.pack(side="left")
        self.status=ctk.CTkLabel(top,text="●  ROBLOX NÃO DETECTADO",text_color=MUTED,font=ctk.CTkFont("Segoe UI",9,"bold"))
        self.status.pack(side="right")
        self.body=ctk.CTkFrame(self.content,fg_color="transparent")
        self.body.pack(fill="both",expand=True,padx=30,pady=(10,26))

    def clear(self):
        for w in self.body.winfo_children(): w.destroy()

    def heading(self,title,sub):
        ctk.CTkLabel(self.body,text=title,font=ctk.CTkFont("Segoe UI",27,"bold"),text_color=WHITE).pack(anchor="w")
        ctk.CTkLabel(self.body,text=sub,font=ctk.CTkFont("Segoe UI",11),text_color=MUTED).pack(anchor="w",pady=(4,20))

    def card(self,parent,title,value,sub,accent=PURPLE):
        f=ctk.CTkFrame(parent,fg_color=CARD,corner_radius=16,border_width=1,border_color=BORDER)
        ctk.CTkFrame(f,width=4,height=42,fg_color=accent,corner_radius=3).pack(anchor="w",padx=16,pady=(16,0))
        ctk.CTkLabel(f,text=title.upper(),text_color=MUTED,font=ctk.CTkFont("Segoe UI",9,"bold")).pack(anchor="w",padx=18,pady=(8,0))
        val=ctk.CTkLabel(f,text=value,text_color=WHITE,font=ctk.CTkFont("Segoe UI",22,"bold"))
        val.pack(anchor="w",padx=18,pady=(2,0))
        ctk.CTkLabel(f,text=sub,text_color=MUTED,font=ctk.CTkFont("Segoe UI",9),wraplength=230).pack(anchor="w",padx=18,pady=(0,16))
        f.value_label=val
        return f

    def show_page(self,key):
        self.page=key
        labels={"dashboard":"DASHBOARD  /  OVERVIEW","flags":"TOOLS  /  FAST FLAG EDITOR",
                "performance":"MONITORING  /  PERFORMANCE","pcturbo":"SYSTEM  /  PC TURBO","textures":"ROBLOX  /  TEXTURE CONTROL","ping":"NETWORK  /  PING OPTIMIZER","servers":"RSS  /  PRIVATE SERVERS","settings":"SETTINGS  /  SAFETY"}
        self.crumb.configure(text=labels[key])
        for k,b in self.nav.items():
            b.configure(fg_color="#27213D" if k==key else "transparent",
                        text_color=WHITE if k==key else MUTED)
        self.clear()
        {"dashboard":self.dashboard,"flags":self.flags_page,
         "performance":self.performance_page,"pcturbo":self.pc_turbo_page,"textures":self.textures_page,"ping":self.ping_page,"servers":self.servers_page,"settings":self.settings_page}[key]()
        self.refresh_status()

    def refresh_status(self):
        running=core.roblox_running()
        self.status.configure(text="●  ROBLOX EM EXECUÇÃO" if running else "●  ROBLOX NÃO DETECTADO",
                              text_color=GREEN if running else MUTED)

    def dashboard(self):
        self.heading("Seu jogo. Seu desempenho.","Central de controle dedicada ao Realistic Street Soccer.")
        row=ctk.CTkFrame(self.body,fg_color="transparent"); row.pack(fill="x")
        row.grid_columnconfigure((0,1,2),weight=1)
        enabled=sum(1 for f in self.flags if f["enabled"])
        for col,args in enumerate([
          ("JOGO ALVO","Street Soccer","Place ID 14315258385",PURPLE),
          ("FFLAGS ATIVAS",str(enabled),"Somente opções permitidas",CYAN),
          ("STATUS DE SEGURANÇA","Allowlist","Validação antes de aplicar",GREEN)]):
            self.card(row,*args).grid(row=0,column=col,sticky="ew",padx=(0,12))
        hero=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=18,border_width=1,border_color=BORDER)
        hero.pack(fill="x",pady=20)
        ctk.CTkLabel(hero,text="PERFIL EXCLUSIVO",text_color=CYAN,font=ctk.CTkFont("Segoe UI",9,"bold")).pack(anchor="w",padx=24,pady=(22,4))
        ctk.CTkLabel(hero,text="REALISTIC STREET SOCCER",text_color=WHITE,font=ctk.CTkFont("Segoe UI",25,"bold")).pack(anchor="w",padx=24)
        ctk.CTkLabel(hero,text="Abra o jogo, ajuste as opções permitidas e mantenha um backup das configurações.",text_color=MUTED,font=ctk.CTkFont("Segoe UI",10)).pack(anchor="w",padx=24,pady=(4,18))
        self.btn(hero,"▶  INICIAR JOGO",self.launch,True,180).pack(anchor="w",padx=24,pady=(0,22))
        row2=ctk.CTkFrame(self.body,fg_color="transparent"); row2.pack(fill="both",expand=True)
        for col,(title,desc,cmd,accent) in enumerate([
          ("EDITOR DE FFLAGS","Criar, pesquisar, validar e aplicar configurações locais.",lambda:self.show_page("flags"),PURPLE),
          ("FPS & WINDOWS","Prioridade do Roblox e plano de energia reversível.",lambda:self.show_page("performance"),CYAN)]):
            p=ctk.CTkFrame(row2,fg_color=CARD,corner_radius=16,border_width=1,border_color=BORDER)
            p.grid(row=0,column=col,sticky="nsew",padx=(0,12)); row2.grid_columnconfigure(col,weight=1)
            ctk.CTkLabel(p,text=title,text_color=accent,font=ctk.CTkFont("Segoe UI",11,"bold")).pack(anchor="w",padx=18,pady=(18,6))
            ctk.CTkLabel(p,text=desc,text_color=MUTED,wraplength=400,justify="left").pack(anchor="w",padx=18,pady=(0,14))
            self.btn(p,"ABRIR PAINEL  →",cmd).pack(anchor="w",padx=18,pady=(0,18))

    def flags_page(self):
        self.heading("Editor de Fast Flags","Edite apenas nomes presentes na allowlist publicada pelo Roblox.")
        bar=ctk.CTkFrame(self.body,fg_color="transparent"); bar.pack(fill="x",pady=(0,12))
        self.search=ctk.CTkEntry(bar,placeholder_text="Pesquisar Flags...",height=38,corner_radius=10)
        self.search.pack(side="left",fill="x",expand=True,padx=(0,8))
        self.search.bind("<KeyRelease>",lambda e:self.populate_flags())
        self.btn(bar,"＋ ADICIONAR",self.add_flag,True,125).pack(side="left",padx=4)
        self.btn(bar,"ULTRA LOW",self.ultra_low_graphics_preset,width=105).pack(side="left",padx=4)
        self.btn(bar,"LIMPAR",self.clear_preset,width=75).pack(side="left",padx=4)
        self.btn(bar,"IMPORTAR",self.import_flags,width=95).pack(side="left",padx=4)
        self.btn(bar,"EXPORTAR",self.export_flags,width=95).pack(side="left",padx=4)
        self.btn(bar,"APLICAR",self.apply_flags,True,95).pack(side="left",padx=4)
        table=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=14,border_width=1,border_color=BORDER)
        table.pack(fill="both",expand=True)
        header=ctk.CTkFrame(table,fg_color=CARD2,corner_radius=8); header.pack(fill="x",padx=8,pady=8)
        for text,width in [("ATIVA",65),("NOME DA FLAG",480),("TIPO",100),("VALOR",180),("STATUS",130)]:
            ctk.CTkLabel(header,text=text,width=width,anchor="w",text_color=MUTED,font=ctk.CTkFont("Segoe UI",9,"bold")).pack(side="left",padx=8,pady=10)
        self.flag_scroll=ctk.CTkScrollableFrame(table,fg_color="transparent")
        self.flag_scroll.pack(fill="both",expand=True,padx=8,pady=(0,8))
        self.populate_flags()
        footer=ctk.CTkFrame(self.body,fg_color="transparent"); footer.pack(fill="x",pady=(10,0))
        ctk.CTkLabel(footer,text="As alterações são aplicadas somente após fechar o Roblox.",text_color=MUTED,font=ctk.CTkFont("Segoe UI",9)).pack(side="left")
        self.btn(footer,"RESTAURAR BACKUP",self.restore_backup,width=160).pack(side="right")

    def populate_flags(self):
        if not hasattr(self,"flag_scroll") or not self.flag_scroll.winfo_exists(): return
        for w in self.flag_scroll.winfo_children(): w.destroy()
        query=self.search.get().strip().lower() if hasattr(self,"search") else ""
        for i,f in enumerate(self.flags):
            if query and query not in f["name"].lower(): continue
            row=ctk.CTkFrame(self.flag_scroll,fg_color=CARD2 if i%2==0 else CARD,corner_radius=8)
            row.pack(fill="x",pady=3)
            enabled=ctk.BooleanVar(value=f["enabled"])
            sw=ctk.CTkSwitch(row,text="",variable=enabled,width=48,progress_color=PURPLE,
              command=lambda ix=i,v=enabled:self.toggle_flag(ix,v.get()))
            sw.pack(side="left",padx=(12,10),pady=12)
            ctk.CTkLabel(row,text=f["name"],width=480,anchor="w",text_color=WHITE,font=ctk.CTkFont("Consolas",10)).pack(side="left",padx=8)
            ctk.CTkLabel(row,text=f["type"],width=100,anchor="w",text_color=MUTED).pack(side="left",padx=8)
            ctk.CTkLabel(row,text=str(f["value"]),width=180,anchor="w",text_color=CYAN).pack(side="left",padx=8)
            status="PERMITIDA" if f["name"] in core.ALLOWLIST else "BLOQUEADA"
            ctk.CTkLabel(row,text=status,width=110,anchor="w",text_color=GREEN if status=="PERMITIDA" else RED,font=ctk.CTkFont("Segoe UI",8,"bold")).pack(side="left",padx=8)
            self.btn(row,"EDITAR",lambda ix=i:self.edit_flag(ix),width=70).pack(side="right",padx=10,pady=6)

    def toggle_flag(self,index,value):
        self.flags[index]["enabled"]=bool(value); core.save_profile(self.flags)

    def flag_dialog(self,index=None):
        old=self.flags[index].copy() if index is not None else {"name":"","type":"Bool","value":True,"enabled":True}
        win=ctk.CTkToplevel(self); win.title("Configurar Flag"); win.geometry("480x430")
        win.resizable(False,False); win.transient(self); win.grab_set()
        panel=ctk.CTkFrame(win,fg_color=BG,corner_radius=0); panel.pack(fill="both",expand=True,padx=20,pady=20)
        ctk.CTkLabel(panel,text="FLAG CONFIGURATION",text_color=CYAN,font=ctk.CTkFont("Segoe UI",9,"bold")).pack(anchor="w")
        ctk.CTkLabel(panel,text="Adicionar / editar",text_color=WHITE,font=ctk.CTkFont("Segoe UI",21,"bold")).pack(anchor="w",pady=(4,18))
        ctk.CTkLabel(panel,text="Nome exato (somente allowlist)",text_color=MUTED).pack(anchor="w")
        name=ctk.CTkEntry(panel,height=38); name.pack(fill="x",pady=(5,12)); name.insert(0,old["name"])
        ctk.CTkLabel(panel,text="Valor",text_color=MUTED).pack(anchor="w")
        value=ctk.CTkEntry(panel,height=38); value.pack(fill="x",pady=(5,12)); value.insert(0,str(old["value"]).lower() if isinstance(old["value"],bool) else str(old["value"]))
        active=ctk.BooleanVar(value=old["enabled"])
        ctk.CTkCheckBox(panel,text="Ativa no perfil",variable=active,fg_color=PURPLE,hover_color="#8065D9").pack(anchor="w",pady=8)
        def save():
            n=name.get().strip(); v=value.get().strip()
            ok,kind,parsed=core.validate_flag(n,v)
            if not ok: messagebox.showerror("Flag não permitida",kind,parent=win); return
            item={"name":n,"type":kind,"value":parsed,"enabled":active.get()}
            if index is None:
                if any(x["name"]==n for x in self.flags): messagebox.showerror("Duplicada","Essa Flag já existe.",parent=win); return
                self.flags.append(item)
            else:self.flags[index]=item
            core.save_profile(self.flags); win.destroy(); self.populate_flags()
        self.btn(panel,"SALVAR FLAG",save,True,150).pack(anchor="e",pady=18)

    def low_graphics_preset(self):
        # Uses only names in Roblox's published local allowlist. Values are conservative
        # low-detail overrides; actual effect may vary by client build/game.
        preset = {
            "DFFlagTextureQualityOverrideEnabled": True,
            "DFIntTextureQualityOverride": 0,
            "FIntDebugForceMSAASamples": 0,
            "DFIntDebugFRMQualityLevelOverride": 1,
            "FIntFRMMaxGrassDistance": 0,
            "FIntFRMMinGrassDistance": 0,
        }
        existing = {f["name"]: f for f in self.flags}
        for name, value in preset.items():
            ok, kind, parsed = core.validate_flag(name, value)
            if ok:
                existing[name] = {"name": name, "type": kind, "value": parsed, "enabled": True}
        self.flags = list(existing.values())
        core.save_profile(self.flags)
        self.populate_flags()
        messagebox.showinfo("Preset Low Graphics", "Preset salvo no perfil local. Ele só será gravado no ClientAppSettings.json quando você clicar em APLICAR. O efeito depende da versão do Roblox.")

    def ultra_low_graphics_preset(self):
        # Only Roblox-published allowlisted local settings are used.
        # There is no supported safe way to strip every game texture.
        preset = {
            "DFFlagTextureQualityOverrideEnabled": True,
            "DFIntTextureQualityOverride": 0,
            "FIntDebugForceMSAASamples": 0,
            "DFIntDebugFRMQualityLevelOverride": 1,
            "FIntFRMMaxGrassDistance": 0,
            "FIntFRMMinGrassDistance": 0,
            "FIntGrassMovementReducedMotionFactor": 1,
        }
        existing = {f["name"]: f for f in self.flags}
        for name, value in preset.items():
            ok, kind, parsed = core.validate_flag(name, value)
            if ok:
                existing[name] = {"name": name, "type": kind, "value": parsed, "enabled": True}
        self.flags = list(existing.values())
        core.save_profile(self.flags)
        self.populate_flags()
        messagebox.showinfo("ULTRA LOW GRAPHICS",
            "Preset salvo. Feche o Roblox e clique em APLICAR.\n\n"
            "Ele reduz opções gráficas permitidas, mas não remove todos os arquivos/texturas. "
            "O Roblox limita as Fast Flags locais à allowlist oficial.")

    def clear_preset(self):
        for f in self.flags:
            f["enabled"] = False
        core.save_profile(self.flags)
        self.populate_flags()
        messagebox.showinfo("Perfil limpo", "Todas as Flags foram desativadas no perfil local.")

    def add_flag(self): self.flag_dialog()
    def edit_flag(self,index): self.flag_dialog(index)

    def import_flags(self):
        path=filedialog.askopenfilename(filetypes=[("JSON","*.json")])
        if not path:return
        try:
            self.flags=core.import_profile(path); core.save_profile(self.flags); self.populate_flags()
            messagebox.showinfo("Importado","Perfil validado. Apenas Flags permitidas foram aceitas.")
        except Exception as e: messagebox.showerror("Falha ao importar",str(e))

    def export_flags(self):
        path=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json")],initialfile="SupercopaStrap_Flags.json")
        if path:
            try:core.export_profile(path,self.flags); messagebox.showinfo("Exportado","Perfil JSON salvo.")
            except Exception as e:messagebox.showerror("Erro",str(e))

    def apply_flags(self):
        try:
            target=core.apply_flags(self.flags)
            messagebox.showinfo("Configuração aplicada",f"ClientAppSettings.json atualizado com backup.\n\n{target}\n\nReabra o Roblox para testar.")
        except Exception as e:messagebox.showerror("Não foi possível aplicar",str(e))

    def restore_backup(self):
        try:
            target=core.restore_latest_backup(); messagebox.showinfo("Backup restaurado",f"Configuração anterior restaurada:\n{target}")
        except Exception as e:messagebox.showerror("Erro",str(e))

    def launch(self):
        try:core.open_game()
        except Exception as e:messagebox.showerror("Roblox",str(e))

    def textures_page(self):
        self.heading("ROBLOX TEXTURE CONTROL","Perfil visual mínimo para o Realistic Street Soccer, usando somente opções locais permitidas.")
        hero=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=16,border_width=1,border_color=BORDER)
        hero.pack(fill="x",pady=(0,14))
        ctk.CTkLabel(hero,text="ULTRA LOW TEXTURES",text_color=CYAN,font=ctk.CTkFont("Segoe UI",11,"bold")).pack(anchor="w",padx=20,pady=(18,5))
        ctk.CTkLabel(hero,text="Reduz a qualidade de textura e efeitos gráficos que o cliente permite controlar. Não apaga os arquivos de textura do Roblox.",text_color=WHITE,wraplength=850,justify="left",font=ctk.CTkFont("Segoe UI",12)).pack(anchor="w",padx=20,pady=(0,14))
        self.btn(hero,"ATIVAR TEXTURAS ULTRA LOW",lambda:self.toggle_textures(True),True,250).pack(anchor="w",padx=20,pady=(0,8))
        self.btn(hero,"DESATIVAR TEXTURAS / RESTAURAR",lambda:self.toggle_textures(False),False,280).pack(anchor="w",padx=20,pady=(0,8))
        self.btn(hero,"APLICAR PERFIL MANUAL",self.apply_flags,False,210).pack(anchor="w",padx=20,pady=(0,18))
        grid=ctk.CTkFrame(self.body,fg_color="transparent"); grid.pack(fill="x")
        grid.grid_columnconfigure((0,1),weight=1)
        items=[
            ("TEXTURE QUALITY","Valor mínimo permitido na configuração local."),
            ("ANTI-ALIASING","MSAA reduzido para aliviar renderização."),
            ("GRASS DISTANCE","Distância de grama reduzida quando suportada."),
            ("GRAPHICS QUALITY","O próprio Roblox ainda controla parte dos visuais."),
        ]
        for i,(title,desc) in enumerate(items):
            r,c=divmod(i,2)
            panel=ctk.CTkFrame(grid,fg_color=CARD,corner_radius=12,border_width=1,border_color=BORDER)
            panel.grid(row=r,column=c,sticky="ew",padx=(0,10),pady=5)
            ctk.CTkLabel(panel,text=title,text_color=PURPLE if c==0 else CYAN,font=ctk.CTkFont("Segoe UI",10,"bold")).pack(anchor="w",padx=15,pady=(12,3))
            ctk.CTkLabel(panel,text=desc,text_color=MUTED,wraplength=380,justify="left").pack(anchor="w",padx=15,pady=(0,12))
        ctk.CTkLabel(self.body,text="IMPORTANTE: não existe método local oficialmente suportado para remover todas as texturas de uma experiência Roblox. Apagar ou substituir assets pode corromper o cliente ou ser revertido pelo atualizador. Para o mínimo absoluto, use Esc → Settings → Graphics Mode: Manual → Graphics Quality: 1.",text_color=MUTED,wraplength=900,justify="left").pack(anchor="w",pady=14)

    def performance_page(self):
        self.heading("Performance & Windows","Ajustes reversíveis do sistema. Ganhos dependem do hardware e do jogo.")
        row=ctk.CTkFrame(self.body,fg_color="transparent"); row.pack(fill="x")
        row.grid_columnconfigure((0,1),weight=1)
        a=self.card(row,"PRIORIDADE DO ROBLOX","Acima do normal","Pode ajudar em alguns cenários; não aumenta FPS garantidamente.",PURPLE)
        a.grid(row=0,column=0,sticky="ew",padx=(0,12))
        b=self.card(row,"PLANO DE ENERGIA","Alto desempenho","Pode aumentar consumo e temperatura.",CYAN)
        b.grid(row=0,column=1,sticky="ew")
        p=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=16,border_width=1,border_color=BORDER)
        p.pack(fill="x",pady=20)
        ctk.CTkLabel(p,text="AJUSTES OPCIONAIS",text_color=WHITE,font=ctk.CTkFont("Segoe UI",12,"bold")).pack(anchor="w",padx=20,pady=(18,12))
        self.btn(p,"Prioridade acima do normal",lambda:self.run_action(core.set_roblox_priority,True),True,240).pack(anchor="w",padx=20,pady=5)
        self.btn(p,"Restaurar prioridade normal",lambda:self.run_action(core.set_roblox_priority,False),width=240).pack(anchor="w",padx=20,pady=5)
        self.btn(p,"Ativar Alto desempenho",lambda:self.run_action(core.power_plan,True),width=240).pack(anchor="w",padx=20,pady=5)
        self.btn(p,"Restaurar plano anterior",lambda:self.run_action(core.power_plan,False),width=240).pack(anchor="w",padx=20,pady=(5,18))
        ctk.CTkLabel(self.body,text="Dica: no Roblox, use Esc → Settings → Graphics Mode: Manual → Graphics Quality: 1 para reduzir a qualidade visual pelo controle oficial.",text_color=MUTED,wraplength=850,justify="left").pack(anchor="w")

    def run_action(self,fn,*args):
        try:messagebox.showinfo("Concluído",fn(*args))
        except Exception as e:messagebox.showerror("Ajuste não aplicado",str(e))

    def pc_turbo_page(self):
        self.heading("PC TURBO  /  ALL-IN-ONE","Monitoramento leve e ações seguras para Windows. Nada é desativado escondido.")
        stats=ctk.CTkFrame(self.body,fg_color="transparent")
        stats.pack(fill="x",pady=(0,12))
        stats.grid_columnconfigure((0,1,2,3),weight=1)
        self.stat_labels={}
        for col,(key,title,accent) in enumerate([
            ("cpu","CPU",PURPLE),("ram","RAM",CYAN),("disk","DISCO",GREEN),("processes","PROCESSOS",PURPLE)]):
            card=ctk.CTkFrame(stats,fg_color=CARD,corner_radius=14,border_width=1,border_color=BORDER)
            card.grid(row=0,column=col,sticky="ew",padx=(0,9))
            ctk.CTkLabel(card,text=title,text_color=MUTED,font=ctk.CTkFont("Segoe UI",9,"bold")).pack(anchor="w",padx=14,pady=(13,3))
            value=ctk.CTkLabel(card,text="--",text_color=accent,font=ctk.CTkFont("Segoe UI",23,"bold"))
            value.pack(anchor="w",padx=14,pady=(0,12))
            self.stat_labels[key]=value
        self.stat_detail=ctk.CTkLabel(self.body,text="Lendo informações do sistema...",text_color=MUTED,font=ctk.CTkFont("Segoe UI",10))
        self.stat_detail.pack(anchor="w",pady=(0,14))
        grid=ctk.CTkFrame(self.body,fg_color="transparent")
        grid.pack(fill="both",expand=True)
        grid.grid_columnconfigure((0,1),weight=1)
        actions=[
            ("JOGO & GRÁFICOS","Abrir configurações de Modo de Jogo e GPU do Windows.",
             lambda:self.run_action(core.open_windows_settings,"gaming"),"MODO DE JOGO"),
            ("APPS DE INICIALIZAÇÃO","Revisar manualmente quais aplicativos iniciam com o Windows.",
             lambda:self.run_action(core.open_windows_settings,"startup"),"GERENCIAR INICIALIZAÇÃO"),
            ("CONFIGURAÇÃO DE GPU","Abrir preferências gráficas por aplicativo do Windows.",
             lambda:self.run_action(core.open_windows_settings,"graphics"),"PREFERÊNCIAS DE GPU"),
            ("LIMPEZA TEMPORÁRIA","Remove somente arquivos da pasta TEMP do seu usuário; arquivos em uso são ignorados.",
             self.clean_temp_action,"LIMPAR TEMP"),
            ("ENERGIA","Ativar plano Alto desempenho e restaurar o plano anterior.",
             lambda:self.run_action(core.power_plan,True),"ALTO DESEMPENHO"),
            ("PRIORIDADE DO ROBLOX","Ajuste temporário, sem prioridade Real Time.",
             lambda:self.run_action(core.set_roblox_priority,True),"PRIORIZAR ROBLOX"),
        ]
        for i,(title,desc,cmd,label) in enumerate(actions):
            r,c=divmod(i,2)
            panel=ctk.CTkFrame(grid,fg_color=CARD,corner_radius=14,border_width=1,border_color=BORDER)
            panel.grid(row=r,column=c,sticky="nsew",padx=(0,10),pady=(0,10))
            ctk.CTkLabel(panel,text=title,text_color=CYAN if c else PURPLE,font=ctk.CTkFont("Segoe UI",11,"bold")).pack(anchor="w",padx=16,pady=(14,4))
            ctk.CTkLabel(panel,text=desc,text_color=MUTED,wraplength=430,justify="left").pack(anchor="w",padx=16,pady=(0,9))
            self.btn(panel,label,cmd,primary=(i==3),width=210).pack(anchor="w",padx=16,pady=(0,14))
        self.btn(self.body,"RESTAURAR PRIORIDADE",lambda:self.run_action(core.set_roblox_priority,False),width=210).pack(anchor="w",pady=(4,0))
        maintenance=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=14,border_width=1,border_color=BORDER)
        maintenance.pack(fill="x",pady=(14,0))
        ctk.CTkLabel(maintenance,text="COMANDOS DE MANUTENÇÃO DO WINDOWS",text_color=CYAN,font=ctk.CTkFont("Segoe UI",11,"bold")).pack(anchor="w",padx=16,pady=(14,4))
        ctk.CTkLabel(maintenance,text="Comandos nativos e identificados. DISM pode demorar e SFC apenas verifica; nenhum aumenta FPS diretamente.",text_color=MUTED,wraplength=850,justify="left").pack(anchor="w",padx=16,pady=(0,10))
        actions=[
            ("LIMPAR CACHE DNS","flush_dns","Limpa cache de resolução de nomes; não altera arquivos pessoais."),
            ("VERIFICAR WINDOWS (SFC)","sfc_verify","Verifica arquivos protegidos sem tentar repará-los."),
            ("LIMPAR COMPONENTES ANTIGOS (DISM)","dism_cleanup","Remove componentes substituídos do Windows; pode liberar espaço e exige administrador."),
        ]
        for label,action,desc in actions:
            line=ctk.CTkFrame(maintenance,fg_color="transparent"); line.pack(fill="x",padx=14,pady=5)
            ctk.CTkLabel(line,text=desc,text_color=MUTED,wraplength=570,justify="left").pack(side="left",fill="x",expand=True,padx=(0,10))
            self.btn(line,label,lambda a=action:self.run_maintenance_action(a),width=240).pack(side="right")
        self._refresh_pc_stats()

    def _refresh_pc_stats(self):
        if self.page != "pcturbo" or not self.winfo_exists():
            return
        try:
            d=core.system_stats()
            self.stat_labels["cpu"].configure(text=f'{d["cpu"]:.0f}%')
            self.stat_labels["ram"].configure(text=f'{d["ram_percent"]:.0f}%')
            self.stat_labels["disk"].configure(text=f'{d["disk_percent"]:.0f}%')
            self.stat_labels["processes"].configure(text=str(d["processes"]))
            self.stat_detail.configure(text=f'RAM: {d["ram_used_gb"]:.1f}/{d["ram_total_gb"]:.1f} GB   •   Espaço livre: {d["disk_free_gb"]:.1f} GB')
        except Exception as exc:
            self.stat_detail.configure(text=str(exc))
        self.after(1500,self._refresh_pc_stats)

    def run_maintenance_action(self,action):
        labels={
            "flush_dns":"Limpar o cache DNS agora?",
            "sfc_verify":"Executar SFC /verifyonly? A verificação pode levar vários minutos.",
            "dism_cleanup":"Executar DISM StartComponentCleanup? Pode levar bastante tempo e precisa abrir o SupercopaStrap como administrador.",
        }
        if not messagebox.askyesno("Confirmar comando",labels[action]):
            return
        try:
            result=core.run_maintenance(action)
            messagebox.showinfo("Comando concluído",result)
        except Exception as exc:
            messagebox.showerror("Comando não concluído",str(exc))

    def clean_temp_action(self):
        if not messagebox.askyesno("Limpeza TEMP","Limpar arquivos temporários do seu usuário? Arquivos em uso serão ignorados."):
            return
        try:
            count,size=core.cleanup_user_temp()
            messagebox.showinfo("Limpeza concluída",f"{count} arquivo(s) removido(s).\nEspaço liberado: {size/(1024**2):.1f} MB.")
        except Exception as exc:
            messagebox.showerror("Limpeza não realizada",str(exc))

    def toggle_textures(self, enabled):
        names={"DFFlagTextureQualityOverrideEnabled","DFIntTextureQualityOverride",
               "FIntDebugForceMSAASamples","DFIntDebugFRMQualityLevelOverride",
               "FIntFRMMaxGrassDistance","FIntFRMMinGrassDistance",
               "FIntGrassMovementReducedMotionFactor"}
        for flag in self.flags:
            if flag["name"] in names:
                flag["enabled"]=bool(enabled)
        core.save_profile(self.flags)
        try:
            target=core.apply_flags(self.flags)
            messagebox.showinfo("Texturas Roblox",
                ("Texturas/qualidade baixa ATIVADAS." if enabled else "Perfil de texturas desativado e configurações removidas do arquivo local.")
                + f"\\n\\nArquivo: {target}\\nReabra o Roblox.")
        except Exception as exc:
            messagebox.showwarning("Perfil salvo",f"Perfil atualizado, mas não aplicado: {exc}\\nFeche o Roblox e aplique novamente.")

    def ping_page(self):
        self.heading("Otimização de Ping","Atalho reversível para priorizar o Roblox. Não promete reduzir o ping do servidor.")
        panel=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=16,border_width=1,border_color=BORDER)
        panel.pack(fill="x",pady=(0,14))
        ctk.CTkLabel(panel,text="MODO DE REDE",text_color=CYAN,font=ctk.CTkFont("Segoe UI",11,"bold")).pack(anchor="w",padx=20,pady=(18,5))
        ctk.CTkLabel(panel,text="ATIVAR: coloca Roblox em prioridade Acima do Normal. DESATIVAR: restaura a prioridade anterior. Também permite limpar o cache DNS manualmente; isso pode corrigir resolução de endereço, mas não reduz o ping durante uma partida já conectada.",text_color=WHITE,wraplength=850,justify="left").pack(anchor="w",padx=20,pady=(0,14))
        self.btn(panel,"ATIVAR OTIMIZAÇÃO",lambda:self.run_action(core.set_roblox_priority,True),True,230).pack(anchor="w",padx=20,pady=(0,8))
        self.btn(panel,"DESATIVAR / RESTAURAR",lambda:self.run_action(core.set_roblox_priority,False),False,230).pack(anchor="w",padx=20,pady=(0,8))
        self.btn(panel,"LIMPAR CACHE DNS",lambda:self.run_action(core.run_maintenance,"flush_dns"),False,230).pack(anchor="w",padx=20,pady=(0,18))
        ctk.CTkLabel(self.body,text="Importante: a latência depende da rota da operadora, Wi-Fi/cabo e região/servidor escolhido pelo próprio Roblox. O SupercopaStrap não altera sua rota nem força a região de um servidor.",text_color=MUTED,wraplength=900,justify="left").pack(anchor="w",pady=8)

    def _rss_regions(self):
        return {
            "🇧🇷 Brasil": ["São Paulo", "Rio de Janeiro"],
            "🇨🇱 Chile": ["Santiago"],
            "🇦🇷 Argentina": ["Buenos Aires"],
            "🇺🇸 Estados Unidos": ["Florida", "Dallas, Texas", "Virginia", "California", "Illinois", "Oregon", "New York"],
            "🇨🇦 Canadá": ["Toronto", "Montreal", "Vancouver"],
            "🇲🇽 México": ["Cidade do México"],
            "🇵🇹 Portugal": ["Lisboa", "Porto"],
            "🇪🇸 Espanha": ["Madrid", "Barcelona"],
            "🇫🇷 França": ["Paris", "Marselha"],
            "🇩🇪 Alemanha": ["Frankfurt", "Berlim"],
            "🇬🇧 Reino Unido": ["Londres", "Manchester"],
            "🇳🇱 Países Baixos": ["Amsterdam"],
            "🇮🇹 Itália": ["Milão", "Roma"],
            "🇯🇵 Japão": ["Tóquio", "Osaka"],
            "🇸🇬 Singapura": ["Singapura"],
            "🇦🇺 Austrália": ["Sydney", "Melbourne"],
            "🇮🇳 Índia": ["Mumbai", "Chennai"],
        }

    def _rss_store_path(self):
        return core.PROFILE_PATH.parent / "rss_servers.json"

    def _load_rss_servers(self):
        try:
            data = json.loads(self._rss_store_path().read_text(encoding="utf-8"))
            return data if isinstance(data, list) else []
        except (OSError, ValueError):
            return []

    def _save_rss_servers_silent(self):
        rows = []
        for item in getattr(self, "rss_rows", []):
            rows.append({"country": item["country"].get(), "city": item["city"].get(),
                         "link": item["link"].get().strip()})
        path = self._rss_store_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        temp = path.with_suffix(".tmp")
        temp.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(path)

    def _save_rss_servers(self):
        self._save_rss_servers_silent()
        messagebox.showinfo("Servidores salvos", f"{len(self.rss_rows)} entrada(s) salva(s) neste computador.", parent=self)

    def _remove_rss_row(self, card):
        self.rss_rows = [item for item in self.rss_rows if item["card"] is not card]
        card.destroy()
        self._save_rss_servers_silent()

    def _add_rss_server_row(self, country="🇧🇷 Brasil", city="São Paulo", link_value=""):
        regions = self._rss_regions()
        if not hasattr(self, "rss_rows"):
            self.rss_rows = []
        if country not in regions:
            country = "🇧🇷 Brasil"
        card = ctk.CTkFrame(self.rss_list, fg_color=CARD, corner_radius=12, border_width=1, border_color=BORDER)
        card.pack(fill="x", padx=4, pady=5)
        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=12, pady=(10, 4))
        country_menu = ctk.CTkOptionMenu(top, values=list(regions), width=190)
        country_menu.pack(side="left", padx=(0, 8))
        country_menu.set(country)
        city_menu = ctk.CTkOptionMenu(top, values=regions[country], width=170)
        city_menu.pack(side="left", padx=4)
        city_menu.set(city if city in regions[country] else regions[country][0])
        ctk.CTkLabel(top, text="REGIÃO INFORMADA • NÃO VERIFICADA", text_color=MUTED,
                     font=ctk.CTkFont("Segoe UI", 8, "bold")).pack(side="left", padx=8)
        link_entry = ctk.CTkEntry(card, height=38, placeholder_text="Cole aqui o link privado do Roblox",
                                  font=ctk.CTkFont("Segoe UI", 10))
        link_entry.pack(fill="x", padx=14, pady=(4, 10))
        if link_value:
            link_entry.insert(0, link_value)
        controls = ctk.CTkFrame(card, fg_color="transparent")
        controls.pack(fill="x", padx=12, pady=(0, 10))

        def country_changed(value):
            cities = regions.get(value, ["Região não especificada"])
            city_menu.configure(values=cities)
            city_menu.set(cities[0])
            self._save_rss_servers_silent()

        country_menu.configure(command=country_changed)
        city_menu.configure(command=lambda _value: self._save_rss_servers_silent())

        def enter():
            from urllib.parse import urlparse
            import webbrowser
            url = link_entry.get().strip()
            parsed = urlparse(url)
            if parsed.scheme != "https" or parsed.netloc.lower() not in ("roblox.com", "www.roblox.com"):
                messagebox.showerror("Link inválido", "Use um link HTTPS oficial de roblox.com.", parent=self)
                return
            if "14315258385" not in url and "privateServerLinkCode" not in url and "share" not in url.lower():
                if not messagebox.askyesno("Confirmar link", "O link não parece ser de servidor privado RSS. Abrir mesmo assim?", parent=self):
                    return
            self._save_rss_servers_silent()
            webbrowser.open(url)

        self.btn(controls, "ENTRAR  →", enter, True, 130).pack(side="left", padx=(0, 8))
        self.btn(controls, "REMOVER", lambda: self._remove_rss_row(card), False, 100).pack(side="left")
        self.rss_rows.append({"card": card, "country": country_menu, "city": city_menu, "link": link_entry})
        link_entry.bind("<FocusOut>", lambda _event: self._save_rss_servers_silent())

    def servers_page(self):
        self.heading("Servidores privados RSS", "Organize vários links por país e região. Cada linha abre o link salvo no Roblox.")
        note = ctk.CTkFrame(self.body, fg_color=CARD2, corner_radius=10)
        note.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(note,
            text="⚠ A bandeira e a cidade identificam o rótulo que você escolheu para o link. O Roblox não permite forçar o datacenter pelo link privado; a localização real pode ser diferente.",
            text_color=WHITE, wraplength=900, justify="left").pack(anchor="w", padx=14, pady=12)
        toolbar = ctk.CTkFrame(self.body, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 8))
        self.btn(toolbar, "＋ ADICIONAR SERVIDOR", lambda: self._add_rss_server_row(), True, 200).pack(side="left", padx=(0, 8))
        self.btn(toolbar, "SALVAR LISTA", self._save_rss_servers, False, 130).pack(side="left")
        self.rss_list = ctk.CTkScrollableFrame(self.body, fg_color="transparent", corner_radius=10)
        self.rss_list.pack(fill="both", expand=True)
        self.rss_rows = []
        saved = self._load_rss_servers()
        if saved:
            for item in saved:
                self._add_rss_server_row(item.get("country", "🇧🇷 Brasil"),
                                         item.get("city", "São Paulo"), item.get("link", ""))
        else:
            self._add_rss_server_row()

    def settings_page(self):
        self.heading("Configurações & segurança","Informações sobre como o SupercopaStrap altera seu sistema.")
        p=ctk.CTkFrame(self.body,fg_color=CARD,corner_radius=16,border_width=1,border_color=BORDER)
        p.pack(fill="x")
        ctk.CTkLabel(p,text="SOMENTE CONFIGURAÇÕES LOCAIS PERMITIDAS",text_color=GREEN,font=ctk.CTkFont("Segoe UI",11,"bold")).pack(anchor="w",padx=20,pady=(20,8))
        ctk.CTkLabel(p,text="O aplicativo grava ClientAppSettings.json apenas com nomes presentes na allowlist publicada pelo Roblox. Faz backup antes de substituir o arquivo. Não injeta DLL, não altera memória, não apaga assets do Roblox e não tenta contornar restrições. O PC Turbo monitora CPU/RAM/disco, abre configurações nativas, limpa TEMP e executa comandos de manutenção com confirmação. Flags não permitidas são rejeitadas.",text_color=MUTED,wraplength=850,justify="left").pack(anchor="w",padx=20,pady=(0,20))
        self.btn(self.body,"ABRIR JOGO NO ROBLOX",self.launch,True,200).pack(anchor="w",pady=18)

if __name__=="__main__":
    app=SupercopaStrap(); app.mainloop()
