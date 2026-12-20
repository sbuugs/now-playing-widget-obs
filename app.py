#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Now Playing Capsula — Leitor local de mídia do Windows (Spotify + YouTube)
para OBS Studio, mantendo o visual em cápsulas sem depender de API ou Premium.
Suporte bilíngue: Português (pt) e Inglês (en).
"""

from __future__ import annotations

import asyncio
import datetime
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import threading
import time
import urllib.parse
import webbrowser
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Dict, List, Optional, Tuple


DEFAULT_CONFIG: Dict[str, Any] = {
    "port": 8765,
    "language": "pt",             # pt | en
    "mode": "auto",               # auto | spotify | youtube | all
    "priority": "spotify",        # spotify | youtube (usado quando ambos estão tocando em "auto")
    "accent": "white",            # white | spotify | youtube | dynamic
    "hide_when_paused": False,
    "hide_delay_sec": 4,
    "show_source_badge": False,
    "scroll_long_text": True,
    "clean_youtube_titles": True,
    "poll_interval_ms": 800,
    "max_width": 410,
}

VALID_LANGUAGES = {"pt", "en"}
VALID_MODES = {"auto", "spotify", "youtube", "all"}
VALID_PRIORITIES = {"spotify", "youtube"}
VALID_ACCENTS = {"white", "spotify", "youtube", "dynamic"}

TRAY_TEXT: Dict[str, Dict[str, str]] = {
    "pt": {
        "open_panel": "Abrir painel e previa",
        "open_widget": "Abrir widget puro (OBS)",
        "copy_url": "Copiar URL do OBS",
        "source_menu": "Fonte de musica",
        "mode_auto": "Auto (Spotify + YouTube)",
        "mode_spotify": "Apenas Spotify (app)",
        "mode_youtube": "Apenas YouTube / Navegador",
        "mode_all": "Qualquer player do Windows",
        "accent_menu": "Cor da barra",
        "accent_white": "Branco (Padrao Capsula)",
        "accent_dynamic": "Dinamica (Verde / Vermelho)",
        "accent_spotify": "Verde (Spotify)",
        "accent_youtube": "Vermelho (YouTube)",
        "hide_paused": "Ocultar quando pausado",
        "show_badge": "Mostrar selo da fonte na capa",
        "lang_menu": "Idioma / Language",
        "open_folder": "Abrir pasta do programa",
        "quit": "Sair",
        "already_running": "O programa ja esta rodando na porta {port}.\nO painel de configuracao foi aberto no navegador.",
        "err_winrt_missing": "Modulo WinRT indisponivel ({detail}). Use Windows 10/11 e instale requirements.txt.",
        "err_reconnecting": "Reconectando SMTC ({detail})...",
    },
    "en": {
        "open_panel": "Open panel & preview",
        "open_widget": "Open clean widget (OBS)",
        "copy_url": "Copy OBS URL",
        "source_menu": "Music source",
        "mode_auto": "Auto (Spotify + YouTube)",
        "mode_spotify": "Spotify only (app)",
        "mode_youtube": "YouTube / Browser only",
        "mode_all": "Any Windows player",
        "accent_menu": "Progress bar color",
        "accent_white": "White (Capsule Default)",
        "accent_dynamic": "Dynamic (Green / Red)",
        "accent_spotify": "Green (Spotify)",
        "accent_youtube": "Red (YouTube)",
        "hide_paused": "Hide when paused",
        "show_badge": "Show source badge on cover",
        "lang_menu": "Language / Idioma",
        "open_folder": "Open app folder",
        "quit": "Quit",
        "already_running": "The app is already running on port {port}.\nThe settings panel has been opened in your browser.",
        "err_winrt_missing": "WinRT module unavailable ({detail}). Use Windows 10/11 and install requirements.txt.",
        "err_reconnecting": "Reconnecting SMTC ({detail})...",
    },
}

BROWSER_AND_YT_KEYWORDS = (
    "youtube",
    "ytm",
    "ytmusic",
    "pear",
    "chrome",
    "msedge",
    "edge",
    "firefox",
    "brave",
    "opera",
    "vivaldi",
    "zen",
    "arc",
    "waterfox",
    "librewolf",
    "thorium",
    "chromium",
)

DEFAULT_COVER_SVG = b"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128">
  <rect width="128" height="128" rx="18" fill="#18181b"/>
  <circle cx="64" cy="64" r="36" fill="none" stroke="#3f3f46" stroke-width="5"/>
  <circle cx="64" cy="64" r="10" fill="#52525b"/>
  <path d="M58 50 L80 64 L58 78 Z" fill="#e4e4e7" opacity="0.9"/>
</svg>"""


def get_app_dir() -> str:
    if getattr(sys, "frozen", False):
        return os.path.dirname(os.path.abspath(sys.executable))
    return os.path.dirname(os.path.abspath(__file__))


def get_resource_path(filename: str) -> str:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidate = os.path.join(sys._MEIPASS, filename)
        if os.path.exists(candidate):
            return candidate
    return os.path.join(get_app_dir(), filename)


def config_file_path() -> str:
    return os.path.join(get_app_dir(), "config.json")


def normalize_language(value: Any) -> Optional[str]:
    if not isinstance(value, str):
        return None
    low = value.strip().lower()
    if low.startswith("en"):
        return "en"
    if low.startswith("pt"):
        return "pt"
    return None


def load_config() -> Tuple[Dict[str, Any], bool]:
    """Retorna (config, is_first_run)."""
    path = config_file_path()
    cfg = dict(DEFAULT_CONFIG)
    if not os.path.exists(path):
        save_config(cfg)
        return cfg, True
    try:
        with open(path, "r", encoding="utf-8") as f:
            raw = json.load(f)
        if isinstance(raw, dict):
            cfg.update(sanitize_config_patch(raw))
    except Exception:
        pass
    return cfg, False


def sanitize_config_patch(patch: Dict[str, Any]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    if "port" in patch:
        try:
            p = int(patch["port"])
            if 1024 <= p <= 65535:
                out["port"] = p
        except Exception:
            pass
    if "language" in patch:
        lang = normalize_language(patch.get("language"))
        if lang in VALID_LANGUAGES:
            out["language"] = lang
    if patch.get("mode") in VALID_MODES:
        out["mode"] = patch["mode"]
    if patch.get("priority") in VALID_PRIORITIES:
        out["priority"] = patch["priority"]
    if patch.get("accent") in VALID_ACCENTS:
        out["accent"] = patch["accent"]
    for bkey in ("hide_when_paused", "show_source_badge", "scroll_long_text", "clean_youtube_titles"):
        if bkey in patch:
            out[bkey] = bool(patch[bkey])
    if "hide_delay_sec" in patch:
        try:
            out["hide_delay_sec"] = max(0, min(60, int(patch["hide_delay_sec"])))
        except Exception:
            pass
    if "poll_interval_ms" in patch:
        try:
            out["poll_interval_ms"] = max(300, min(5000, int(patch["poll_interval_ms"])))
        except Exception:
            pass
    if "max_width" in patch:
        try:
            out["max_width"] = max(280, min(900, int(patch["max_width"])))
        except Exception:
            pass
    return out


def save_config(cfg: Dict[str, Any]) -> None:
    try:
        with open(config_file_path(), "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def format_smtc_error(lang: str, key: str, detail: str) -> str:
    if not key:
        return ""
    strings = TRAY_TEXT.get(lang, TRAY_TEXT["pt"])
    template = strings.get(f"err_{key}", "")
    if not template:
        return detail
    return template.format(detail=detail)


def classify_app(app_id: str) -> str:
    low = (app_id or "").lower()
    if "spotify" in low:
        return "spotify"
    if any(k in low for k in BROWSER_AND_YT_KEYWORDS):
        return "youtube"
    return "other"


def nice_source_label(app_id: str, kind: str) -> str:
    if kind == "spotify":
        return "Spotify"
    if kind == "youtube":
        low = (app_id or "").lower()
        if "youtube" in low or "ytm" in low or "pear" in low:
            return "YouTube Music"
        return "YouTube"
    raw = (app_id or "").split("!")[-1].replace(".exe", "").replace(".EXE", "")
    return raw[:14] or "Player"


def clean_track_text(title: str, artist: str, kind: str, enabled: bool) -> Tuple[str, str]:
    t = (title or "").strip()
    a = (artist or "").strip()
    if not enabled or kind != "youtube":
        return t, a

    a = re.sub(r"\s*-\s*Topic$", "", a, flags=re.IGNORECASE).strip()
    t = re.sub(r"\s*-\s*YouTube(?:\s+Music)?$", "", t, flags=re.IGNORECASE).strip()

    # Se o navegador não enviou artista e o título veio "Artista - Música"
    if not a and " - " in t:
        parts = t.split(" - ", 1)
        left, right = parts[0].strip(), parts[1].strip()
        if left and right:
            a, t = left, right
    return t, a


def sniff_image_mime(data: bytes, declared_mime: str = "") -> str:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if data.startswith(b"RIFF") and data[8:12] == b"WEBP":
        return "image/webp"
    if data.startswith(b"GIF87a") or data.startswith(b"GIF89a"):
        return "image/gif"
    if data.startswith(b"BM"):
        return "image/bmp"
    if declared_mime and declared_mime.startswith("image/"):
        return declared_mime
    return "image/jpeg"


def _td_to_ms(td: Any) -> int:
    if td is None:
        return 0
    if isinstance(td, datetime.timedelta):
        return max(0, int(td.total_seconds() * 1000))
    return 0


def compute_timeline_ms(
    position: Any,
    start_time: Any,
    end_time: Any,
    last_updated: Any,
    is_playing: bool,
    now_utc: Optional[datetime.datetime] = None,
) -> Tuple[int, int]:
    """Calcula (progress_ms, duration_ms) interpolando SMTC last_updated_time."""
    if now_utc is None:
        now_utc = datetime.datetime.now(datetime.timezone.utc)

    start_ms = _td_to_ms(start_time)
    end_ms = _td_to_ms(end_time)
    pos_ms = _td_to_ms(position)

    duration_ms = max(0, end_ms - start_ms) if end_ms > start_ms else 0
    progress_ms = max(0, pos_ms - start_ms)

    if is_playing and isinstance(last_updated, datetime.datetime) and last_updated.year >= 2000:
        lu = last_updated
        if lu.tzinfo is None:
            lu = lu.replace(tzinfo=datetime.timezone.utc)
        elapsed_ms = int((now_utc - lu.astimezone(datetime.timezone.utc)).total_seconds() * 1000)
        if elapsed_ms > 0:
            # Evita saltos absurdos caso o player não atualize o carimbo em lives
            if duration_ms > 0:
                progress_ms += elapsed_ms
            elif elapsed_ms < 6 * 3600 * 1000:
                progress_ms += elapsed_ms

    if duration_ms > 0:
        progress_ms = max(0, min(duration_ms, progress_ms))
    return progress_ms, duration_ms


@dataclass
class SessionInfo:
    app_id: str
    kind: str
    title: str
    artist: str
    album: str
    is_playing: bool
    is_current: bool
    progress_ms: int
    duration_ms: int
    raw_session: Any = field(default=None, repr=False)
    raw_props: Any = field(default=None, repr=False)


def select_session(
    sessions: List[SessionInfo],
    mode: str,
    priority: str,
    last_app_id: str = "",
) -> Optional[SessionInfo]:
    if mode == "spotify":
        filtered = [s for s in sessions if s.kind == "spotify"]
    elif mode == "youtube":
        filtered = [s for s in sessions if s.kind == "youtube"]
    elif mode == "auto":
        filtered = [s for s in sessions if s.kind in ("spotify", "youtube")]
    else:
        filtered = list(sessions)

    if not filtered:
        return None

    playing = [s for s in filtered if s.is_playing]
    if playing:
        if len(playing) == 1:
            return playing[0]
        if mode == "auto":
            prio = [s for s in playing if s.kind == priority]
            if prio:
                cur_prio = [s for s in prio if s.is_current]
                return cur_prio[0] if cur_prio else prio[0]
        cur_playing = [s for s in playing if s.is_current]
        return cur_playing[0] if cur_playing else playing[0]

    # Nenhuma tocando: prefere a sessão marcada como atual, ou a última exibida
    cur = [s for s in filtered if s.is_current and s.title]
    if cur:
        return cur[0]
    if last_app_id:
        same = [s for s in filtered if s.app_id == last_app_id and s.title]
        if same:
            return same[0]
    with_title = [s for s in filtered if s.title]
    return with_title[0] if with_title else filtered[0]


class AppState:
    def __init__(self, config: Dict[str, Any]):
        self.lock = threading.Lock()
        self.config: Dict[str, Any] = dict(config)
        self.backend: str = "Windows SMTC"
        self.smtc_error_key: str = ""
        self.smtc_error_detail: str = ""
        self.sessions_summary: List[Dict[str, Any]] = []
        self.last_app_id: str = ""

        self.track: Dict[str, Any] = {
            "has_track": False,
            "is_playing": False,
            "title": "",
            "artist": "",
            "album": "",
            "source_kind": "",
            "source_label": "",
            "app_id": "",
            "progress_ms": 0,
            "duration_ms": 0,
            "formatted": "",
            "cover_version": 0,
            "updated_at_ms": 0,
        }

        self.cover_bytes: bytes = DEFAULT_COVER_SVG
        self.cover_mime: str = "image/svg+xml"
        self.cover_hash: str = hashlib.sha1(DEFAULT_COVER_SVG).hexdigest()
        self.cover_version: int = 0
        self.cover_sig: str = ""
        self.cover_polls_since_check: int = 0
        self.cover_is_default: bool = True

        self.stop_event = threading.Event()
        self.tray_icon: Any = None

    def get_language(self) -> str:
        with self.lock:
            lang = self.config.get("language", "pt")
            return lang if lang in VALID_LANGUAGES else "pt"

    def set_smtc_error(self, key: str = "", detail: str = "") -> None:
        with self.lock:
            self.smtc_error_key = key
            self.smtc_error_detail = detail

    def update_config(self, patch: Dict[str, Any]) -> Dict[str, Any]:
        clean = sanitize_config_patch(patch)
        with self.lock:
            self.config.update(clean)
            cfg_copy = dict(self.config)
        save_config(cfg_copy)
        if self.tray_icon is not None:
            try:
                self.tray_icon.update_menu()
            except Exception:
                pass
        return cfg_copy

    def set_cover(self, data: bytes, mime: str, sig: str) -> None:
        if not data:
            data = DEFAULT_COVER_SVG
            mime = "image/svg+xml"
            is_default = True
        else:
            is_default = False
        digest = hashlib.sha1(data).hexdigest()
        with self.lock:
            self.cover_sig = sig
            self.cover_polls_since_check = 0
            self.cover_is_default = is_default
            if digest != self.cover_hash:
                self.cover_bytes = data
                self.cover_mime = mime
                self.cover_hash = digest
                self.cover_version += 1
                self.track["cover_version"] = self.cover_version

    def get_cover(self) -> Tuple[bytes, str]:
        with self.lock:
            return self.cover_bytes, self.cover_mime

    def get_now_playing_payload(self) -> Dict[str, Any]:
        with self.lock:
            payload = dict(self.track)
            payload["config"] = {
                "language": self.config.get("language", "pt"),
                "mode": self.config["mode"],
                "accent": self.config["accent"],
                "hide_when_paused": self.config["hide_when_paused"],
                "hide_delay_sec": self.config["hide_delay_sec"],
                "show_source_badge": self.config["show_source_badge"],
                "scroll_long_text": self.config["scroll_long_text"],
                "max_width": self.config["max_width"],
            }
            return payload

    def get_status_payload(self) -> Dict[str, Any]:
        with self.lock:
            lang = self.config.get("language", "pt")
            return {
                "backend": self.backend,
                "smtc_error_key": self.smtc_error_key,
                "smtc_error_detail": self.smtc_error_detail,
                "smtc_error": format_smtc_error(lang, self.smtc_error_key, self.smtc_error_detail),
                "config": dict(self.config),
                "sessions": list(self.sessions_summary),
                "track": dict(self.track),
            }


def import_winrt_modules():
    try:
        from winrt.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as SessionManager,
        )
        from winrt.windows.storage.streams import (
            Buffer as WinrtBuffer,
            DataReader,
            InputStreamOptions,
        )
        return SessionManager, WinrtBuffer, DataReader, InputStreamOptions, "winrt"
    except ImportError:
        from winsdk.windows.media.control import (
            GlobalSystemMediaTransportControlsSessionManager as SessionManager,
        )
        from winsdk.windows.storage.streams import (
            Buffer as WinrtBuffer,
            DataReader,
            InputStreamOptions,
        )
        return SessionManager, WinrtBuffer, DataReader, InputStreamOptions, "winsdk"


async def read_thumbnail_bytes(
    props: Any,
    WinrtBuffer: Any,
    DataReader: Any,
    InputStreamOptions: Any,
) -> Tuple[bytes, str]:
    thumb = getattr(props, "thumbnail", None)
    if thumb is None:
        return b"", ""

    stream = None
    try:
        stream = await thumb.open_read_async()
        size = int(getattr(stream, "size", 0) or 0)
        if size <= 0 or size > 10 * 1024 * 1024:
            return b"", ""

        declared = str(getattr(stream, "content_type", "") or "")
        buf = WinrtBuffer(size)
        read_buf = await stream.read_async(buf, size, InputStreamOptions.READ_AHEAD)
        target = read_buf if read_buf is not None else buf

        data = b""
        # Caminho 1: protocol buffer direto (pywinrt moderno)
        try:
            candidate = bytes(target)
            if candidate:
                data = candidate
        except Exception:
            pass

        # Caminho 2: DataReader + bytearray
        if not data:
            try:
                reader = DataReader.from_buffer(target)
                length = int(reader.unconsumed_buffer_length)
                if length > 0:
                    out = bytearray(length)
                    ret = reader.read_bytes(out)
                    data = bytes(ret) if ret is not None else bytes(out)
            except Exception:
                pass

        # Caminho 3: DataReader + read_buffer
        if not data:
            try:
                reader = DataReader.from_buffer(target)
                length = int(reader.unconsumed_buffer_length)
                if length > 0:
                    b2 = reader.read_buffer(length)
                    data = bytes(b2)
            except Exception:
                pass

        # Caminho 4: byte a byte (fallback final)
        if not data:
            reader = DataReader.from_buffer(target)
            length = int(reader.unconsumed_buffer_length)
            if length > 0:
                data = bytes(reader.read_byte() for _ in range(length))

        if not data:
            return b"", ""
        return data, sniff_image_mime(data, declared)
    except Exception:
        return b"", ""
    finally:
        if stream is not None:
            try:
                stream.close()
            except Exception:
                pass


def playback_status_is_playing(playback_info: Any) -> bool:
    if playback_info is None:
        return False
    status = getattr(playback_info, "playback_status", None)
    if status is None:
        return False
    # GlobalSystemMediaTransportControlsSessionPlaybackStatus.PLAYING == 4
    try:
        return int(status) == 4
    except Exception:
        return getattr(status, "value", None) == 4 or str(status).endswith("PLAYING")


async def smtc_loop(state: AppState) -> None:
    try:
        SessionManager, WinrtBuffer, DataReader, InputStreamOptions, backend = import_winrt_modules()
        with state.lock:
            state.backend = f"Windows SMTC ({backend})"
            state.smtc_error_key = ""
            state.smtc_error_detail = ""
    except Exception as exc:
        state.set_smtc_error("winrt_missing", str(exc))
        while not state.stop_event.is_set():
            await asyncio.sleep(2.0)
        return

    manager = None
    while not state.stop_event.is_set():
        try:
            if manager is None:
                manager = await SessionManager.request_async()

            current_session = manager.get_current_session()
            current_app_id = getattr(current_session, "source_app_user_model_id", "") if current_session else ""

            raw_sessions = list(manager.get_sessions())
            now_utc = datetime.datetime.now(datetime.timezone.utc)
            infos: List[SessionInfo] = []

            for rs in raw_sessions:
                try:
                    app_id = str(getattr(rs, "source_app_user_model_id", "") or "")
                    kind = classify_app(app_id)
                    p_info = rs.get_playback_info()
                    is_playing = playback_status_is_playing(p_info)
                    props = await rs.try_get_media_properties_async()
                    timeline = rs.get_timeline_properties()

                    raw_title = str(getattr(props, "title", "") or "") if props else ""
                    raw_artist = str(getattr(props, "artist", "") or "") if props else ""
                    raw_album = str(getattr(props, "album_title", "") or "") if props else ""

                    prog_ms, dur_ms = (0, 0)
                    if timeline is not None:
                        prog_ms, dur_ms = compute_timeline_ms(
                            getattr(timeline, "position", None),
                            getattr(timeline, "start_time", None),
                            getattr(timeline, "end_time", None),
                            getattr(timeline, "last_updated_time", None),
                            is_playing,
                            now_utc=now_utc,
                        )

                    infos.append(
                        SessionInfo(
                            app_id=app_id,
                            kind=kind,
                            title=raw_title,
                            artist=raw_artist,
                            album=raw_album,
                            is_playing=is_playing,
                            is_current=(rs == current_session) or (bool(current_app_id) and app_id == current_app_id),
                            progress_ms=prog_ms,
                            duration_ms=dur_ms,
                            raw_session=rs,
                            raw_props=props,
                        )
                    )
                except Exception:
                    continue

            with state.lock:
                mode = state.config["mode"]
                priority = state.config["priority"]
                clean_yt = bool(state.config["clean_youtube_titles"])
                poll_ms = int(state.config["poll_interval_ms"])
                last_app = state.last_app_id

            selected = select_session(infos, mode, priority, last_app)

            summary = []
            for item in infos:
                t_clean, a_clean = clean_track_text(item.title, item.artist, item.kind, clean_yt)
                summary.append(
                    {
                        "app_id": item.app_id,
                        "kind": item.kind,
                        "title": t_clean,
                        "artist": a_clean,
                        "is_playing": item.is_playing,
                        "is_current": item.is_current,
                        "selected": (selected is item),
                    }
                )

            if selected and (selected.title or selected.artist):
                title, artist = clean_track_text(selected.title, selected.artist, selected.kind, clean_yt)
                sig = f"{selected.app_id}|{selected.title}|{selected.artist}|{selected.album}"

                with state.lock:
                    need_cover = (
                        sig != state.cover_sig
                        or state.cover_is_default
                        or state.cover_polls_since_check >= 10
                    )
                    state.cover_polls_since_check += 1
                    state.last_app_id = selected.app_id

                if need_cover and selected.raw_props is not None:
                    c_bytes, c_mime = await read_thumbnail_bytes(
                        selected.raw_props, WinrtBuffer, DataReader, InputStreamOptions
                    )
                    if c_bytes or sig != state.cover_sig:
                        state.set_cover(c_bytes, c_mime, sig)

                formatted = f"{artist} - {title}" if (artist and title) else (title or artist)
                with state.lock:
                    state.smtc_error_key = ""
                    state.smtc_error_detail = ""
                    state.sessions_summary = summary
                    state.track = {
                        "has_track": True,
                        "is_playing": selected.is_playing,
                        "title": title,
                        "artist": artist,
                        "album": selected.album,
                        "source_kind": selected.kind,
                        "source_label": nice_source_label(selected.app_id, selected.kind),
                        "app_id": selected.app_id,
                        "progress_ms": selected.progress_ms,
                        "duration_ms": selected.duration_ms,
                        "formatted": formatted,
                        "cover_version": state.cover_version,
                        "updated_at_ms": int(time.time() * 1000),
                    }
            else:
                with state.lock:
                    state.smtc_error_key = ""
                    state.smtc_error_detail = ""
                    state.sessions_summary = summary
                    was_empty = state.cover_sig == ""
                    state.track = {
                        "has_track": False,
                        "is_playing": False,
                        "title": "",
                        "artist": "",
                        "album": "",
                        "source_kind": "",
                        "source_label": "",
                        "app_id": "",
                        "progress_ms": 0,
                        "duration_ms": 0,
                        "formatted": "",
                        "cover_version": state.cover_version,
                        "updated_at_ms": int(time.time() * 1000),
                    }
                if not was_empty:
                    state.set_cover(b"", "", "")

            await asyncio.sleep(max(0.3, poll_ms / 1000.0))
        except Exception as exc:
            manager = None
            state.set_smtc_error("reconnecting", type(exc).__name__)
            await asyncio.sleep(2.0)


def make_handler(state: AppState):
    widget_path = get_resource_path("widget.html")
    config_path = get_resource_path("config.html")

    def read_html(path: str) -> bytes:
        with open(path, "rb") as f:
            return f.read()

    def localize_widget_initial_html(raw: bytes, lang: str) -> bytes:
        if lang != "en":
            return raw
        text = raw.decode("utf-8")
        text = text.replace('<html lang="pt-BR">', '<html lang="en">', 1)
        text = text.replace('alt="Capa"', 'alt="Cover"', 1)
        text = text.replace('>MÚSICA</div>', '>SONG</div>', 1)
        text = text.replace('>ARTISTA</div>', '>ARTIST</div>', 1)
        text = text.replace('>Aguardando reprodução...</span>', '>Waiting for playback...</span>', 1)
        return text.encode("utf-8")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format: str, *args: Any) -> None:
            # Evita erro de stdout None em builds --noconsole
            return

        def _send_bytes(self, code: int, body: bytes, content_type: str) -> None:
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

        def _send_json(self, code: int, obj: Any) -> None:
            raw = json.dumps(obj, ensure_ascii=False).encode("utf-8")
            self._send_bytes(code, raw, "application/json; charset=utf-8")

        def do_OPTIONS(self) -> None:
            self.send_response(204)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self) -> None:
            parsed = urllib.parse.urlparse(self.path)
            path = parsed.path
            if path in ("/", "/widget", "/widget.html"):
                try:
                    qs = urllib.parse.parse_qs(parsed.query)
                    q_lang = normalize_language(qs["lang"][0]) if qs.get("lang") else None
                    effective_lang = q_lang or state.get_language()
                    body = localize_widget_initial_html(read_html(widget_path), effective_lang)
                    self._send_bytes(200, body, "text/html; charset=utf-8")
                except Exception as exc:
                    self._send_bytes(500, f"Error reading widget.html: {exc}".encode("utf-8"), "text/plain; charset=utf-8")
                return

            if path in ("/config", "/config.html"):
                try:
                    self._send_bytes(200, read_html(config_path), "text/html; charset=utf-8")
                except Exception as exc:
                    self._send_bytes(500, f"Error reading config.html: {exc}".encode("utf-8"), "text/plain; charset=utf-8")
                return

            if path == "/api/now-playing":
                self._send_json(200, state.get_now_playing_payload())
                return

            if path == "/api/status":
                self._send_json(200, state.get_status_payload())
                return

            if path == "/cover":
                c_bytes, c_mime = state.get_cover()
                self._send_bytes(200, c_bytes, c_mime)
                return

            if path == "/favicon.ico":
                self.send_response(204)
                self.end_headers()
                return

            self._send_bytes(404, b"Not found", "text/plain; charset=utf-8")

        def do_POST(self) -> None:
            path = urllib.parse.urlparse(self.path).path
            if path == "/api/config":
                try:
                    length = int(self.headers.get("Content-Length", "0") or 0)
                    raw = self.rfile.read(min(length, 65536))
                    data = json.loads(raw.decode("utf-8"))
                    if not isinstance(data, dict):
                        raise ValueError("Invalid JSON")
                    new_cfg = state.update_config(data)
                    self._send_json(200, {"ok": True, "config": new_cfg})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return

            self._send_bytes(404, b"Not found", "text/plain; charset=utf-8")

    return Handler


def show_windows_message(title: str, message: str, flags: int = 0x40) -> None:
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.user32.MessageBoxW(None, message, title, flags)
            return
        except Exception:
            pass
    try:
        sys.stderr.write(f"[{title}] {message}\n")
    except Exception:
        pass


def copy_text_windows(text: str) -> bool:
    if sys.platform == "win32":
        try:
            subprocess.run(
                ["clip"],
                input=text.encode("utf-8"),
                check=True,
                creationflags=0x08000000,  # CREATE_NO_WINDOW
            )
            return True
        except Exception:
            return False
    return False


def is_port_in_use(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", port)) == 0


def build_tray_image():
    from PIL import Image, ImageDraw
    size = 64
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle([4, 4, 60, 60], radius=16, fill=(20, 20, 20, 255), outline=(85, 85, 85, 255), width=3)
    d.polygon([(25, 16), (25, 38), (44, 27)], fill=(255, 255, 255, 255))
    d.rounded_rectangle([14, 46, 50, 52], radius=3, fill=(70, 70, 70, 255))
    d.rounded_rectangle([14, 46, 36, 52], radius=3, fill=(255, 255, 255, 255))
    d.ellipse([44, 12, 50, 18], fill=(29, 185, 84, 255))
    d.ellipse([51, 12, 57, 18], fill=(255, 0, 51, 255))
    return img


def run_tray(state: AppState, server: ThreadingHTTPServer, port: int) -> None:
    import pystray

    base_url = f"http://127.0.0.1:{port}"
    obs_url = f"{base_url}/"
    config_url = f"{base_url}/config"

    def tr(key: str):
        return lambda item: TRAY_TEXT[state.get_language()][key]

    def set_lang(lang_val: str):
        return lambda icon, item: state.update_config({"language": lang_val})

    def set_mode(mode_val: str):
        return lambda icon, item: state.update_config({"mode": mode_val})

    def set_accent(acc_val: str):
        return lambda icon, item: state.update_config({"accent": acc_val})

    def toggle_flag(key: str):
        def _inner(icon, item):
            with state.lock:
                cur = bool(state.config[key])
            state.update_config({key: not cur})
        return _inner

    def open_folder(icon, item):
        if sys.platform == "win32":
            try:
                os.startfile(get_app_dir())  # type: ignore[attr-defined]
            except Exception:
                pass

    def quit_app(icon, item):
        state.stop_event.set()
        threading.Thread(target=server.shutdown, daemon=True).start()
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem(tr("open_panel"), lambda icon, item: webbrowser.open(config_url), default=True),
        pystray.MenuItem(tr("open_widget"), lambda icon, item: webbrowser.open(obs_url)),
        pystray.MenuItem(tr("copy_url"), lambda icon, item: copy_text_windows(obs_url)),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(
            tr("source_menu"),
            pystray.Menu(
                pystray.MenuItem(tr("mode_auto"), set_mode("auto"), checked=lambda i: state.config["mode"] == "auto", radio=True),
                pystray.MenuItem(tr("mode_spotify"), set_mode("spotify"), checked=lambda i: state.config["mode"] == "spotify", radio=True),
                pystray.MenuItem(tr("mode_youtube"), set_mode("youtube"), checked=lambda i: state.config["mode"] == "youtube", radio=True),
                pystray.MenuItem(tr("mode_all"), set_mode("all"), checked=lambda i: state.config["mode"] == "all", radio=True),
            ),
        ),
        pystray.MenuItem(
            tr("accent_menu"),
            pystray.Menu(
                pystray.MenuItem(tr("accent_white"), set_accent("white"), checked=lambda i: state.config["accent"] == "white", radio=True),
                pystray.MenuItem(tr("accent_dynamic"), set_accent("dynamic"), checked=lambda i: state.config["accent"] == "dynamic", radio=True),
                pystray.MenuItem(tr("accent_spotify"), set_accent("spotify"), checked=lambda i: state.config["accent"] == "spotify", radio=True),
                pystray.MenuItem(tr("accent_youtube"), set_accent("youtube"), checked=lambda i: state.config["accent"] == "youtube", radio=True),
            ),
        ),
        pystray.MenuItem(tr("hide_paused"), toggle_flag("hide_when_paused"), checked=lambda i: state.config["hide_when_paused"]),
        pystray.MenuItem(tr("show_badge"), toggle_flag("show_source_badge"), checked=lambda i: state.config["show_source_badge"]),
        pystray.MenuItem(
            tr("lang_menu"),
            pystray.Menu(
                pystray.MenuItem("Portugues (BR)", set_lang("pt"), checked=lambda i: state.config.get("language", "pt") == "pt", radio=True),
                pystray.MenuItem("English", set_lang("en"), checked=lambda i: state.config.get("language", "pt") == "en", radio=True),
            ),
        ),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem(tr("open_folder"), open_folder),
        pystray.MenuItem(tr("quit"), quit_app),
    )

    icon = pystray.Icon("NowPlayingCapsula", build_tray_image(), "Now Playing Capsula (OBS)", menu)
    state.tray_icon = icon
    icon.run()


def main() -> None:
    cfg, is_first_run = load_config()
    port = int(cfg["port"])
    lang = cfg.get("language", "pt")

    if is_port_in_use(port):
        webbrowser.open(f"http://127.0.0.1:{port}/config")
        msg = TRAY_TEXT.get(lang, TRAY_TEXT["pt"])["already_running"].format(port=port)
        show_windows_message("Now Playing Capsula", msg)
        return

    state = AppState(cfg)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(state))
    server.daemon_threads = True

    smtc_thread = threading.Thread(
        target=lambda: asyncio.run(smtc_loop(state)),
        name="SMTC-Reader",
        daemon=True,
    )
    smtc_thread.start()

    http_thread = threading.Thread(
        target=server.serve_forever,
        name="Local-HTTP",
        daemon=True,
    )
    http_thread.start()

    if is_first_run:
        threading.Timer(0.6, lambda: webbrowser.open(f"http://127.0.0.1:{port}/config")).start()

    try:
        run_tray(state, server, port)
    except Exception:
        # Fallback caso pystray não esteja disponível
        webbrowser.open(f"http://127.0.0.1:{port}/config")
        try:
            while not state.stop_event.is_set():
                time.sleep(0.5)
        except KeyboardInterrupt:
            state.stop_event.set()
            server.shutdown()


if __name__ == "__main__":
    main()
