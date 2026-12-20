# Now Playing Cápsula (OBS Studio)

[Português](README.md) | **English**

Local capsule-style widget for **OBS Studio** that displays in real time what is playing on **Spotify** (including free accounts), **YouTube**, **YouTube Music**, and other players by reading Windows Global System Media Transport Controls (SMTC) — no API keys, *Client ID*, or Premium subscription required.

<p align="center">
  <img src="assets/gif widget.gif" alt="Now Playing in action" width="460">
</p>

<p align="center">
  <img src="assets/widget config.png" alt="Control Panel of the widget" width="680">
</p>

## Features

- **Transparent capsule design:** invisible background built to overlay streams, inner pill badges (`SONG` / `ARTIST` or `MÚSICA` / `ARTISTA` in Portuguese), rounded album art, smooth progress bar, elapsed/total duration (with a `LIVE` indicator), and optional scrolling for long titles.
- **Bilingual interface (EN / PT):** switch between English and Portuguese directly in the settings panel (`/config`), the Windows system tray menu, or via OBS URL query parameter (`?lang=en` / `?lang=pt`).
- **Supported sources:** *Auto (Spotify + YouTube)*, *Spotify only (desktop app)*, *YouTube / Browser only*, and *Any Windows player*, with configurable priority when both play at the same time.
- **YouTube title cleanup:** automatically strips suffixes like `- Topic`, `- YouTube`, and `- YouTube Music`.
- **Settings panel & diagnostics:** live transparent preview at `http://127.0.0.1:8765/config`, list of detected Windows media sessions, progress bar color (*White*, *Dynamic green/red*, *Green*, or *Red*), optional source badge on the cover, hide-when-paused toggle, and adjustable max width (280 to 900 px).
- **Quiet tray execution:** runs in the background with no console window, a quick-access menu next to the system clock, and settings saved automatically to `config.json`.

## How to use

1. Download **`NowPlayingCapsula.exe`** from the **Releases** tab (or build it locally by double-clicking `gerar_exe.bat` with Python 3 installed and *"Add Python to PATH"* checked). To test without compiling, run `rodar_direto.bat`.
2. Launch `NowPlayingCapsula.exe`. On first run, the settings panel opens automatically at `http://127.0.0.1:8765/config`.
3. In **OBS Studio**, add a **Browser Source**:
   - **URL:** `http://127.0.0.1:8765/`
   - **Width:** `440`
   - **Height:** `120`

*(Optional)* To start automatically with Windows, press `Win + R`, type `shell:startup`, and drop a shortcut to `NowPlayingCapsula.exe` inside that folder.

## Optional URL parameters (OBS) & local API

Override visual settings directly in the OBS URL to run multiple variations without changing panel defaults:

```text
http://127.0.0.1:8765/?lang=en&accent=dynamic&source=1&hide=1&scroll=1&width=440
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
- **Change default port (`8765`):** edit the `"port"` field inside `config.json` (generated next to the `.exe`).
- **Spotify in browser (`open.spotify.com`):** keep mode set to *Auto* or *YouTube / Browser only*.

## Requirements

- Windows 10 or 11 (reads native Windows media controls / SMTC).
- Only to build the `.exe` or run from source: Python 3 + dependencies from `requirements.txt`.

## Transparency — Use of AI

This project was built with the assistance of **Artificial Intelligence (AI)** for architecture design, source code generation (Python, HTML, CSS, and JavaScript), widget and settings panel UI, helper scripts (`.bat`), and documentation. Visual direction, requirements, and practical testing were guided throughout the process to match the intended streaming setup.

## License

Released under the **MIT License**. See the `LICENSE` file for details.
