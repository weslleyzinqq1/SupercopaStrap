# SupercopaStrap v1.1.0

Launcher and performance control panel dedicated to Roblox **Realistic Street Soccer** (Place ID 14315258385).

## Features
- Dark desktop UI with purple/cyan theme.
- Launch the target Roblox experience.
- Fast Flag editor with validation against Roblox's published local allowlist.
- Ultra Low Graphics preset using only allowlisted settings; does not delete game assets or guarantee FPS gains.
- ClientAppSettings.json backup and restore.
- PC Turbo page with CPU, RAM, disk and process monitoring.
- Shortcuts to native Windows Game Mode, startup apps, graphics preferences and Storage settings.
- Optional High Performance power plan and temporary Roblox process priority, both reversible.
- User TEMP cleanup only, with confirmation; locked files are skipped.

## Safety
No DLL injection, memory modification, executable patching, service disabling, registry hacks, or forced termination of background processes. Roblox restricts local Fast Flags to its allowlist; this app rejects names outside it. Roblox can change that list:
https://devforum.roblox.com/t/allowlist-for-local-client-configuration-via-fast-flags/3966569

There is no supported safe way to remove every texture from a Roblox experience through this app. Ultra Low Graphics changes only allowlisted local quality options. Effects depend on the Roblox client and the experience. No third-party tool can guarantee zero moderation risk or a specific FPS gain.

## Build
Windows 10/11 and Python 3.10+.

```powershell
py -m pip install -r requirements.txt
py supercopastrap.py
py -m PyInstaller --noconfirm --clean --onefile --windowed --name SupercopaStrap --collect-all customtkinter --hidden-import=darkdetect supercopastrap.py
```

Executable: `dist/SupercopaStrap.exe`

MIT License.
