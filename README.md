<div align="center">

# Modsteam

**A theme injector for the Steam client, inspired by the Hydra Launcher look.**

![License](https://img.shields.io/badge/license-AGPL--3.0-16b195?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10%2B-121212?style=for-the-badge&logo=python&logoColor=16b195)
![Platform](https://img.shields.io/badge/platform-Windows-121212?style=for-the-badge&logo=windows&logoColor=16b195)
![Steam](https://img.shields.io/badge/Steam-CEF-121212?style=for-the-badge&logo=steam&logoColor=16b195)

</div>

---

## What it is

Modsteam changes the look of the Steam interface without installing anything inside it. It connects to the debugging port the client itself exposes and injects CSS and JavaScript into its windows.

Palette: black, gray, green and white, with rounder and sturdier buttons.

| Item | Color |
| --- | --- |
| Background | `#121212` |
| Dark background | `#0d0d0d` |
| Text | `#f0f1f7` |
| Accent | `#16b195` |
| Primary button | `#f0f1f7` with dark text |

## How it works

1. Steam is built on Chromium (CEF). With a `.cef-enable-debugging` file in its folder, it opens port `127.0.0.1:8080`.
2. `injector.py` lists the Steam windows through that port.
3. For each window, it sends the CSS and scripts using the Chrome DevTools protocol.
4. When you save any theme file, the interface updates within 0.5 seconds.

## Installation

**Requirements**

- Windows
- Python 3.10 or newer
- Steam installed

**Steps**

```powershell
git clone https://github.com/YOUR-USERNAME/modsteam.git
cd modsteam
iniciar.bat
```

On the first run, the injector creates the `.cef-enable-debugging` file in the Steam folder. Restart Steam once and keep the `iniciar.bat` window open.

## Structure

| Path | Purpose |
| --- | --- |
| `iniciar.bat` | Installs the dependency and starts the injector |
| `injector.py` | Connects to the windows and injects the theme |
| `core/cdp.py` | Chrome DevTools protocol client |
| `themes/custom.css` | Look: colors, buttons, text fields |
| `scripts/recolor.js` | Replaces Steam's hardcoded blues with green and gray |
| `scripts/custom.js` | Free script for your own changes |

## Customizing

Edit `themes/custom.css` and save. Nothing needs to be restarted.

Main variables:

| Variable | What it changes |
| --- | --- |
| `--color-accent-8` | Accent color (green) |
| `--color-dull-*` | Gray scale of the backgrounds |
| `--color-text-body-*` | Text colors |

## Limitations

- The Store and Community are not themed.
- Steam must be restarted once after the first run.
- Steam updates may rename classes and break parts of the theme.

## Turning it off

Close the `iniciar.bat` window and restart Steam. The interface goes back to normal.

## Disclaimer

Fan project, not affiliated with Valve or the Hydra Launcher. Steam is a trademark of Valve Corporation.

## License

Distributed under the **AGPL-3.0** license. See the `LICENSE` file.
