<div align="center">

# Now Playing Widget (OBS Studio)

[Português](README.md) | **English**

[![Release](https://img.shields.io/github/v/release/sbuugs/now-playing-widget-OBS?label=release&style=flat-square&color=1DB954)](https://github.com/sbuugs/now-playing-widget-OBS/releases/latest)
![Windows 10 and 11](https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?style=flat-square)
![100% local and private](https://img.shields.io/badge/100%25-local%20%26%20private-333333?style=flat-square)
![Languages EN and PT](https://img.shields.io/badge/languages-EN%20%7C%20PT-555555?style=flat-square)
![MIT License](https://img.shields.io/badge/license-MIT-blue?style=flat-square)

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/W7W118DZER)

Local capsule-style widget for **OBS Studio** that displays in real time what is playing on **Spotify** (including free accounts), **YouTube**, **YouTube Music**, and other players by reading Windows Global System Media Transport Controls (SMTC) — no API keys, *Client ID*, or Premium subscription required.

[![Download latest release](https://img.shields.io/badge/DOWNLOAD-NowPlayingWidget.exe-1DB954?style=for-the-badge&logo=github&logoColor=white)](https://github.com/sbuugs/now-playing-widget-OBS/releases/latest)

<p align="center">
  <img src="assets/gif widget.gif" alt="Now Playing in action" width="460">
</p>

<p align="center">
  <img src="assets/widget config.png" alt="Widget control panel" width="680">
</p>

</div>

## Privacy & local execution

This app runs **100% locally on your computer** (bound strictly to `127.0.0.1`), reading only the media metadata already exposed by Windows (SMTC). It requires **no** account login, **no** API keys, sends **no** data to external servers, and performs **no** telemetry or data collection.

## Features

- **Transparent capsule design:** invisible background built to overlay streams, inner pill badges (`SONG` / `ARTIST` or `MÚSICA` / `ARTISTA` in Portuguese), rounded album art, smooth progress bar, elapsed/total duration (with a `LIVE` indicator), and optional scrolling for long titles.
- **Bilingual interface (EN / PT):** switch between English and Portuguese directly in the settings panel (`/config`), the Windows system tray menu, or via OBS URL query parameter (`?lang=en` / `?lang=pt`).
- **Supported sources:** *Auto (Spotify + YouTube)*, *Spotify only (desktop app)*, *YouTube / Browser only*, and *Any Windows player*, with configurable priority when both play at the same time.
- **YouTube title cleanup:** automatically strips suffixes like `- Topic`, `- YouTube`, and `- YouTube Music`.
- **Settings panel & diagnostics:** live transparent preview at `http://127.0.0.1:8765/config`, list of detected Windows media sessions, progress bar color (*White*, *Dynamic green/red*, *Green*, or *Red*), optional source badge on the cover, hide-when-paused toggle, and adjustable max width (280 to 900 px).
- **Quiet tray execution:** runs in the background with no console window, a quick-access menu next to the system clock, and settings saved automatically to `config.json`.

## How to use

1. Download **`NowPlayingWidget.exe`** using the **Download** button above (or from the **[Releases](https://github.com/sbuugs/now-playing-widget-OBS/releases/latest)** page). To build it locally instead, double-click `gerar_exe.bat` (with Python 3 installed and *"Add Python to PATH"* checked). To test without compiling, run `rodar_direto.bat`.
2. Launch `NowPlayingWidget.exe`. On first run, the settings panel opens automatically at `http://127.0.0.1:8765/config`.
3. In **OBS Studio**, add a **Browser Source**:
   - **URL:** `http://127.0.0.1:8765/`
   - **Width:** `440`
   - **Height:** `120`

*(Optional)* To start automatically with Windows, press `Win + R`, type `shell:startup`, and drop a shortcut to `NowPlayingWidget.exe` inside that folder.

## Optional URL parameters (OBS) & local API

Override visual settings directly in the OBS URL to run multiple variations without changing panel defaults:

```text
[http://127.0.0.1:8765/?lang=en&accent=dynamic&source=1&hide=1&scroll=1&width=440](http://127.0.0.1:8765/?lang=en&accent=dynamic&source=1&hide=1&scroll=1&width=440)
```

| Parameter | Accepted values | Effect |
| :--- | :--- | :--- |
| `lang` | `pt`, `en` | Forces widget language |
| `accent` | `white`, `dynamic`, `spotify`, `youtube` | Progress bar color |
| `source` | `0`, `1` | Shows or hides the source badge on the cover |
| `hide` | `0`, `1` | Hides the widget when paused/stopped |
| `scroll` | `0`, `1` | Enables or disables scrolling for long titles |
| `width` | `280` to `900` | Maximum widget width in pixels |

- **Local JSON endpoint:** `http://127.0.0.1:8765/api/now-playing`
- **Spotify in browser (`open.spotify.com`):** keep mode set to *Auto* or *YouTube / Browser only*.

## Troubleshooting

### Windows SmartScreen warning ("Windows protected your PC")
Because this is an independent executable packaged with PyInstaller without a paid code-signing certificate, Windows Defender SmartScreen may show a warning the first time you launch `NowPlayingWidget.exe`.
- If you downloaded it directly from this repository's **Releases** page, click **More info** and then **Run anyway**.
- If you prefer not to run a prebuilt `.exe`, the full source code is available right here: run it directly with Python via `rodar_direto.bat`, or build your own binary with `gerar_exe.bat`.

### Port conflict (port `8765` already in use)
If another application on your PC is already using port `8765`, switch to any free port between `1024` and `65535` (for example, `8766` or `8899`):
1. Quit the app from the Windows system tray icon (**Quit**).
2. Open `config.json` (created in the same folder as `NowPlayingWidget.exe`) using a text editor like Notepad.
3. Change **only** the `"port"` value (keep the remaining fields as they are):
   ```json
   "port": 8766
   ```
4. Save the file and launch `NowPlayingWidget.exe` again.
5. Update your browser and OBS Browser Source URLs to match the new port (e.g., `http://127.0.0.1:8766/` and `http://127.0.0.1:8766/config`).

## Requirements

- Windows 10 or 11 (reads native Windows media controls / SMTC).
- Only to build the `.exe` or run from source: Python 3 + dependencies from `requirements.txt`.

## Transparency — Use of AI

This project was built with the assistance of **Artificial Intelligence (AI)** for architecture design, source code generation (Python, HTML, CSS, and JavaScript), widget and settings panel UI, helper scripts (`.bat`), and documentation. Visual direction, requirements, and practical testing were guided throughout the process to match the intended streaming setup.

## License

Released under the **MIT License**. See the `LICENSE` file for details.
