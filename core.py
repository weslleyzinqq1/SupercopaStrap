"""SupercopaStrap core: allowlisted local Roblox settings + reversible Windows helpers."""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys
from datetime import datetime
from pathlib import Path

APP_VERSION = "1.4.0"
PLACE_ID = "14315258385"
GAME_NAME = "Realistic Street Soccer"
GAME_URI = f"roblox://experiences/start?placeId={PLACE_ID}"
IS_WINDOWS = sys.platform == "win32"
ROBLOX_ROOT = Path(os.environ.get("LOCALAPPDATA", "")) / "Roblox" / "Versions"
PROFILE_PATH = Path.home() / "AppData" / "Local" / "SupercopaStrap" / "flags_profile.json"
BACKUP_DIR = Path.home() / "AppData" / "Local" / "SupercopaStrap" / "backups"

# Roblox-published local ClientAppSettings allowlist (announcement 2025-09-29).
# Roblox can change this list; keep unsupported flags out of the apply path.
ALLOWLIST = frozenset({
    "DFIntCSGLevelOfDetailSwitchingDistance",
    "DFIntCSGLevelOfDetailSwitchingDistanceL12",
    "DFIntCSGLevelOfDetailSwitchingDistanceL23",
    "DFIntCSGLevelOfDetailSwitchingDistanceL34",
    "FFlagHandleAltEnterFullscreenManually",
    "DFFlagTextureQualityOverrideEnabled",
    "DFIntTextureQualityOverride",
    "FIntDebugForceMSAASamples",
    "DFFlagDisableDPIScale",
    "FFlagDebugGraphicsPreferD3D11",
    "FFlagDebugSkyGray",
    "DFFlagDebugPauseVoxelizer",
    "DFIntDebugFRMQualityLevelOverride",
    "FIntFRMMaxGrassDistance",
    "FIntFRMMinGrassDistance",
    "FFlagDebugGraphicsPreferVulkan",
    "FFlagDebugGraphicsPreferOpenGL",
    "FIntGrassMovementReducedMotionFactor",
})
PREFIX_TYPES = {
    "SFFlag":"Bool", "DFFlag":"Bool", "FFlag":"Bool",
    "SFInt":"Int", "DFInt":"Int", "FInt":"Int", "SFLog":"Int", "DFLog":"Int", "FLog":"Int",
    "SFString":"String", "DFString":"String", "FString":"String",
}
_PREFIXES = tuple(sorted(PREFIX_TYPES, key=len, reverse=True))
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]{2,}$")

class StrapError(Exception): pass

def split_prefix(name: str) -> tuple[str, str]:
    for prefix in _PREFIXES:
        if name.startswith(prefix):
            return prefix, name[len(prefix):]
    return "", name

def expected_type(name: str) -> str | None:
    prefix, suffix = split_prefix(name)
    return PREFIX_TYPES.get(prefix) if suffix else None

def validate_flag(name: str, value, require_allowlist: bool = True) -> tuple[bool, str, object]:
    if not isinstance(name, str) or not NAME_RE.fullmatch(name):
        return False, "Nome inválido. Use o identificador exato da Flag.", None
    if require_allowlist and name not in ALLOWLIST:
        return False, "Esta Flag não está na allowlist oficial do Roblox e não será aplicada.", None
    kind = expected_type(name)
    if kind is None:
        return False, "Prefixo/tipo não reconhecido.", None
    try:
        if kind == "Bool":
            if isinstance(value, bool): parsed = value
            elif str(value).lower() in ("true", "1"): parsed = True
            elif str(value).lower() in ("false", "0"): parsed = False
            else: raise ValueError("Boolean aceita true ou false.")
        elif kind == "Int":
            if isinstance(value, bool): raise ValueError("Inteiro inválido.")
            parsed = int(value)
        else:
            parsed = str(value)
    except (ValueError, TypeError) as exc:
        return False, str(exc), None
    return True, kind, parsed

def default_profile() -> list[dict]:
    return [
        {"name":"DFFlagTextureQualityOverrideEnabled","type":"Bool","value":True,"enabled":False},
        {"name":"DFIntTextureQualityOverride","type":"Int","value":0,"enabled":False},
        {"name":"FIntDebugForceMSAASamples","type":"Int","value":0,"enabled":False},
        {"name":"DFIntDebugFRMQualityLevelOverride","type":"Int","value":1,"enabled":False},
        {"name":"FIntFRMMaxGrassDistance","type":"Int","value":0,"enabled":False},
        {"name":"FIntFRMMinGrassDistance","type":"Int","value":0,"enabled":False},
        {"name":"FIntGrassMovementReducedMotionFactor","type":"Int","value":1,"enabled":False},
    ]

def clean_profile(rows) -> list[dict]:
    if not isinstance(rows, list): raise StrapError("O perfil precisa conter uma lista de Flags.")
    result=[]; seen=set()
    for row in rows:
        if not isinstance(row, dict): raise StrapError("Entrada de Flag inválida.")
        name=str(row.get("name","")).strip()
        ok, kind, parsed=validate_flag(name,row.get("value"))
        if not ok: raise StrapError(f"{name or '(sem nome)'}: {kind}")
        if name in seen: raise StrapError(f"Flag duplicada: {name}")
        seen.add(name)
        result.append({"name":name,"type":kind,"value":parsed,"enabled":bool(row.get("enabled",True))})
    return result

def load_profile() -> list[dict]:
    try:
        data=json.loads(PROFILE_PATH.read_text(encoding="utf-8"))
        return clean_profile(data.get("flags", []))
    except FileNotFoundError:
        return default_profile()
    except (OSError, ValueError, StrapError):
        return default_profile()

def save_profile(rows) -> None:
    clean=clean_profile(rows)
    PROFILE_PATH.parent.mkdir(parents=True,exist_ok=True)
    temp=PROFILE_PATH.with_suffix(".tmp")
    temp.write_text(json.dumps({"version":1,"flags":clean},indent=2,ensure_ascii=False),encoding="utf-8")
    temp.replace(PROFILE_PATH)

def import_profile(path: str | Path) -> list[dict]:
    data=json.loads(Path(path).read_text(encoding="utf-8"))
    rows=data.get("flags",data) if isinstance(data,dict) else data
    return clean_profile(rows)

def export_profile(path: str | Path, rows) -> None:
    clean=clean_profile(rows)
    Path(path).write_text(json.dumps({"format":"SupercopaStrapFlags","version":1,"flags":clean},indent=2,ensure_ascii=False),encoding="utf-8")

def find_roblox_version() -> Path:
    if not IS_WINDOWS or not ROBLOX_ROOT.exists():
        raise StrapError("Instalação do Roblox Player não encontrada neste Windows.")
    candidates=[]
    for folder in ROBLOX_ROOT.glob("version-*"):
        exe=folder / "RobloxPlayerBeta.exe"
        if exe.is_file():
            candidates.append((exe.stat().st_mtime,folder))
    if not candidates: raise StrapError("Não encontrei RobloxPlayerBeta.exe em Roblox\\Versions.")
    return max(candidates,key=lambda x:x[0])[1]

def settings_path() -> Path:
    return find_roblox_version() / "ClientSettings" / "ClientAppSettings.json"

def roblox_running() -> bool:
    if not IS_WINDOWS: return False
    try:
        import psutil
        return any((p.info.get("name") or "").lower()=="robloxplayerbeta.exe"
                   for p in psutil.process_iter(["name"]))
    except Exception: return False

def apply_flags(rows) -> Path:
    if roblox_running():
        raise StrapError("Feche completamente o Roblox antes de aplicar as configurações.")
    clean=clean_profile(rows)
    payload={row["name"]:row["value"] for row in clean if row["enabled"]}
    target=settings_path()
    target.parent.mkdir(parents=True,exist_ok=True)
    if target.exists():
        BACKUP_DIR.mkdir(parents=True,exist_ok=True)
        stamp=datetime.now().strftime("%Y%m%d-%H%M%S")
        shutil.copy2(target,BACKUP_DIR/f"ClientAppSettings-{stamp}.json.bak")
    temp=target.with_suffix(".tmp")
    temp.write_text(json.dumps(payload,indent=2,ensure_ascii=False),encoding="utf-8")
    # Validate generated JSON before replacing the target.
    json.loads(temp.read_text(encoding="utf-8"))
    temp.replace(target)
    return target

def restore_latest_backup() -> Path:
    if roblox_running():
        raise StrapError("Feche completamente o Roblox antes de restaurar as configurações.")
    target=settings_path()
    backups=sorted(BACKUP_DIR.glob("ClientAppSettings-*.json.bak"),key=lambda p:p.stat().st_mtime,reverse=True)
    if not backups: raise StrapError("Nenhum backup anterior foi encontrado.")
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(backups[0],target)
    return target

def open_game() -> None:
    if IS_WINDOWS: os.startfile(GAME_URI)
    else:
        import webbrowser
        webbrowser.open(f"https://www.roblox.com/games/{PLACE_ID}/Realistic-Street-Soccer")

_ORIGINAL_PRIORITIES = {}

def set_roblox_priority(enabled: bool) -> str:
    if not IS_WINDOWS: raise StrapError("Este ajuste só funciona no Windows.")
    try:
        import psutil
        changed=0
        for proc in psutil.process_iter(["name"]):
            if (proc.info.get("name") or "").lower()=="robloxplayerbeta.exe":
                try:
                    if enabled:
                        _ORIGINAL_PRIORITIES.setdefault(proc.pid, proc.nice())
                        proc.nice(psutil.ABOVE_NORMAL_PRIORITY_CLASS)
                    else:
                        original=_ORIGINAL_PRIORITIES.pop(proc.pid, psutil.NORMAL_PRIORITY_CLASS)
                        proc.nice(original)
                    changed+=1
                except (psutil.AccessDenied,psutil.NoSuchProcess): pass
        action="prioridade temporária aplicada" if enabled else "prioridade original restaurada"
        return f"{action} em {changed} processo(s)." if changed else "Abra o Roblox primeiro."
    except ImportError: raise StrapError("Instale psutil para usar este ajuste.")

def power_plan(enable: bool) -> str:
    if not IS_WINDOWS: raise StrapError("Este ajuste só funciona no Windows.")
    state=PROFILE_PATH.parent/"power-plan-previous.txt"
    def run(args):
        return subprocess.run(["powercfg",*args],capture_output=True,text=True,creationflags=0x08000000).stdout
    if enable:
        current=run(["/getactivescheme"])
        match=re.search(r"([0-9a-fA-F-]{36})",current)
        if match: state.write_text(match.group(1),encoding="ascii")
        out=subprocess.run(["powercfg","/setactive","SCHEME_MIN"],capture_output=True,text=True,creationflags=0x08000000)
        if out.returncode: raise StrapError(out.stderr.strip() or "Não foi possível ativar Alto desempenho.")
        return "Plano Alto desempenho ativado."
    if not state.exists(): raise StrapError("Não há plano de energia anterior salvo.")
    guid=state.read_text(encoding="ascii").strip()
    out=subprocess.run(["powercfg","/setactive",guid],capture_output=True,text=True,creationflags=0x08000000)
    if out.returncode: raise StrapError(out.stderr.strip() or "Não foi possível restaurar o plano.")
    state.unlink(missing_ok=True)
    return "Plano de energia anterior restaurado."


# ----------------------- PC TURBO: safe Windows helpers -----------------------
def system_stats() -> dict:
    """Return lightweight system telemetry. GPU telemetry is intentionally omitted
    when no reliable supported sensor is available."""
    try:
        import psutil
        cpu = psutil.cpu_percent(interval=0.25)
        mem = psutil.virtual_memory()
        disk = psutil.disk_usage(str(Path.home().anchor or "C:\\"))
        freq = psutil.cpu_freq()
        return {
            "cpu": cpu,
            "ram_percent": mem.percent,
            "ram_used_gb": mem.used / (1024 ** 3),
            "ram_total_gb": mem.total / (1024 ** 3),
            "disk_percent": disk.percent,
            "disk_free_gb": disk.free / (1024 ** 3),
            "cpu_mhz": freq.current if freq else None,
            "processes": len(psutil.pids()),
        }
    except Exception as exc:
        raise StrapError(f"Não foi possível ler o monitor do sistema: {exc}")

def cleanup_user_temp() -> tuple[int, int]:
    """Clean only the current user's TEMP directory; skip locked files and folders."""
    if not IS_WINDOWS:
        raise StrapError("A limpeza automática está disponível somente no Windows.")
    import tempfile
    root = Path(tempfile.gettempdir()).resolve()
    home = Path.home().resolve()
    # Safety guard: only the user's own Temp folder, never Windows\\Temp or arbitrary paths.
    if root.parent != home / "AppData" / "Local" or root.name.lower() != "temp":
        raise StrapError("Pasta TEMP inesperada. Nenhum arquivo foi removido.")
    if roblox_running():
        # Cleaning is still safe, but avoid touching files while a game session is active.
        raise StrapError("Feche o Roblox antes de limpar arquivos temporários.")
    removed_files = 0
    freed_bytes = 0
    for item in root.iterdir():
        try:
            if item.is_file() or item.is_symlink():
                size = item.stat().st_size if item.is_file() else 0
                item.unlink()
                removed_files += 1
                freed_bytes += size
            elif item.is_dir():
                for child in item.rglob("*"):
                    try:
                        if child.is_file():
                            size = child.stat().st_size
                            child.unlink()
                            removed_files += 1
                            freed_bytes += size
                    except (OSError, PermissionError):
                        pass
                # Remove empty directories only; never follow directory symlinks.
                for child in sorted(item.rglob("*"), key=lambda x: len(x.parts), reverse=True):
                    try:
                        if child.is_dir() and not child.is_symlink():
                            child.rmdir()
                    except OSError:
                        pass
                try:
                    item.rmdir()
                except OSError:
                    pass
        except (OSError, PermissionError):
            pass
    return removed_files, freed_bytes

def open_windows_settings(page: str) -> str:
    """Open built-in Windows settings pages; does not change settings silently."""
    if not IS_WINDOWS:
        raise StrapError("Disponível somente no Windows.")
    targets = {
        "gaming": "ms-settings:gaming-gamemode",
        "startup": "ms-settings:startupapps",
        "graphics": "ms-settings:display-graphics",
        "storage": "ms-settings:storagesense",
    }
    if page not in targets:
        raise StrapError("Página de configurações desconhecida.")
    os.startfile(targets[page])
    return "Configurações do Windows abertas."


# ----------------------- v1.2.0 Windows maintenance commands -----------------------
def run_maintenance(action: str) -> str:
    """Run narrowly scoped Windows maintenance commands; never kill processes or disable services."""
    if not IS_WINDOWS:
        raise StrapError("Comandos de manutenção disponíveis somente no Windows.")
    commands = {
        "flush_dns": (["ipconfig", "/flushdns"], 60, "Cache DNS limpo. Isso não aumenta FPS."),
        "sfc_verify": (["sfc", "/verifyonly"], 900, "Verificação SFC concluída."),
        "dism_cleanup": (["DISM", "/Online", "/Cleanup-Image", "/StartComponentCleanup"], 1200,
                         "Limpeza de componentes antigos concluída."),
    }
    if action not in commands:
        raise StrapError("Ação de manutenção desconhecida.")
    cmd, timeout, description = commands[action]
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8",
                                errors="replace", timeout=timeout, creationflags=0x08000000)
    except subprocess.TimeoutExpired:
        raise StrapError("O comando excedeu o limite de tempo. Verifique o Windows antes de tentar novamente.")
    output=(result.stdout or "") + ("\n" + result.stderr if result.stderr else "")
    output=output.strip()
    if result.returncode != 0:
        if result.returncode == 740:
            raise StrapError("Este comando precisa de administrador. Feche o app e abra-o como administrador.")
        raise StrapError(f"Comando terminou com código {result.returncode}.\n{output[-2500:]}")
    return f"{description}\n\n{output[-2500:] or 'O Windows não retornou detalhes.'}"
