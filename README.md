# SupercopaStrap v1.2.0

Launcher and performance control panel for Roblox Realistic Street Soccer (Place ID 14315258385).

## Features
- Fast Flag editor validated against Roblox's published local allowlist.
- Dedicated Roblox Texture Control page with Ultra Low preset.
- ClientAppSettings.json backup and restore.
- PC Turbo monitoring for CPU, RAM, disk and process count.
- Reversible power plan and temporary Roblox priority controls.
- User TEMP cleanup with confirmation.
- Windows maintenance commands: ipconfig /flushdns, sfc /verifyonly, and DISM /Online /Cleanup-Image /StartComponentCleanup.
- Shortcuts to Windows Game Mode, startup apps and graphics preferences.

## Safety
No DLL injection, memory modification, Roblox asset deletion, executable patching, service disabling, registry hacks, or forced process termination. Commands are individually confirmed. DISM may require running the app as administrator and can take a long time.

There is no supported local method to remove every texture from a Roblox experience. The Texture Control page only uses local quality settings; use Roblox in-game Graphics Mode Manual and Graphics Quality 1 for the lowest official setting. No third-party tool can guarantee a specific FPS gain or zero moderation risk.

Roblox local Fast Flag allowlist announcement:
https://devforum.roblox.com/t/allowlist-for-local-client-configuration-via-fast-flags/3966569

Build with Python 3.10+, requirements.txt, and PyInstaller:
py -m PyInstaller --noconfirm --clean --onefile --windowed --name SupercopaStrap --collect-all customtkinter --hidden-import=darkdetect supercopastrap.py

Executable: dist/SupercopaStrap.exe
