"""PC control and automation tools for the JARVIS AI assistant."""

from __future__ import annotations

import os
import platform
import subprocess
import webbrowser
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import psutil

try:
    import pyautogui

    pyautogui.FAILSAFE = True
except Exception:  # pragma: no cover - optional in headless environments
    pyautogui = None  # type: ignore[assignment]


AUTO_APPROVE = os.getenv("JARVIS_AUTO_APPROVE", "false").lower() == "true"

APP_ALIASES: dict[str, str] = {
    "notepad": "notepad.exe",
    "calculator": "calc.exe",
    "calc": "calc.exe",
    "paint": "mspaint.exe",
    "explorer": "explorer.exe",
    "cmd": "cmd.exe",
    "powershell": "powershell.exe",
    "task manager": "taskmgr.exe",
    "chrome": "chrome",
    "edge": "msedge",
    "vscode": "code",
    "vs code": "code",
}


def _confirm_action(description: str) -> bool:
    """Ask the user for confirmation before executing sensitive actions."""
    if AUTO_APPROVE:
        return True
    reply = input(f"\n[Confirm] {description} (y/N): ").strip().lower()
    return reply in {"y", "yes"}


def get_system_info() -> dict[str, Any]:
    """Return current CPU, memory, disk, battery, and OS information."""
    memory = psutil.virtual_memory()
    disk = psutil.disk_usage(Path.home().anchor or "/")
    battery = psutil.sensors_battery()
    return {
        "os": f"{platform.system()} {platform.release()}",
        "cpu_percent": psutil.cpu_percent(interval=0.3),
        "ram_used_gb": round(memory.used / (1024**3), 2),
        "ram_total_gb": round(memory.total / (1024**3), 2),
        "ram_percent": memory.percent,
        "disk_free_gb": round(disk.free / (1024**3), 2),
        "disk_total_gb": round(disk.total / (1024**3), 2),
        "battery_percent": battery.percent if battery else None,
        "power_plugged": battery.power_plugged if battery else None,
    }


def open_application(app_name: str) -> str:
    """Launch a desktop application by name or executable path."""
    target = APP_ALIASES.get(app_name.strip().lower(), app_name.strip())
    try:
        if platform.system() == "Windows":
            os.startfile(target)  # type: ignore[attr-defined]
        else:
            subprocess.Popen([target])
        return f"Launched application: {app_name}"
    except Exception as exc:
        return f"Failed to launch '{app_name}': {exc}"


def open_url(url: str) -> str:
    """Open a website URL in the default web browser."""
    normalized = url if url.startswith(("http://", "https://")) else f"https://{url}"
    webbrowser.open(normalized)
    return f"Opened URL: {normalized}"


def search_web(query: str) -> str:
    """Search Google for the given query in the default browser."""
    url = f"https://www.google.com/search?q={quote_plus(query)}"
    webbrowser.open(url)
    return f"Searched web for: {query}"


def list_files(directory: str = ".") -> dict[str, Any]:
    """List files and folders inside a directory."""
    path = Path(directory).expanduser().resolve()
    if not path.exists():
        return {"error": f"Directory not found: {path}"}
    if not path.is_dir():
        return {"error": f"Not a directory: {path}"}
    entries = sorted(path.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower()))
    return {
        "directory": str(path),
        "items": [
            {"name": item.name, "type": "dir" if item.is_dir() else "file"}
            for item in entries[:100]
        ],
    }


def read_text_file(file_path: str, max_chars: int = 4000) -> str:
    """Read text content from a local file."""
    path = Path(file_path).expanduser().resolve()
    if not path.is_file():
        return f"File not found: {path}"
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
        if len(content) > max_chars:
            return content[:max_chars] + "\n... [truncated]"
        return content
    except Exception as exc:
        return f"Error reading file '{path}': {exc}"


def write_text_file(file_path: str, content: str) -> str:
    """Write text content to a local file, asking for confirmation if it overwrites."""
    path = Path(file_path).expanduser().resolve()
    if path.exists() and not _confirm_action(f"Overwrite existing file '{path}'?"):
        return "Cancelled file write."
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
        return f"Saved file: {path}"
    except Exception as exc:
        return f"Error writing file '{path}': {exc}"


def run_shell_command(command: str) -> dict[str, Any]:
    """Run a shell/PowerShell command on the PC after user confirmation."""
    if not _confirm_action(f"Run command: {command}"):
        return {"status": "cancelled", "output": "User declined command execution."}
    shell_cmd = (
        ["powershell", "-NoProfile", "-Command", command]
        if platform.system() == "Windows"
        else ["/bin/sh", "-c", command]
    )
    try:
        result = subprocess.run(
            shell_cmd,
            capture_output=True,
            text=True,
            timeout=30,
        )
        return {
            "returncode": result.returncode,
            "stdout": result.stdout[:4000],
            "stderr": result.stderr[:2000],
        }
    except Exception as exc:
        return {"error": str(exc)}


def take_screenshot(filename: str = "screenshots/screen.png") -> str:
    """Capture a screenshot of the current screen and save it to disk."""
    if pyautogui is None:
        return "Screenshot unavailable: pyautogui is not initialized."
    path = Path(filename).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    image = pyautogui.screenshot()
    image.save(path)
    return f"Screenshot saved to: {path}"


def type_text(text: str, interval: float = 0.02) -> str:
    """Type text at the current cursor position using the keyboard."""
    if pyautogui is None:
        return "Keyboard automation unavailable: pyautogui is not initialized."
    if not _confirm_action(f"Type text on screen: {text!r}"):
        return "Cancelled typing."
    pyautogui.write(text, interval=interval)
    return "Typed text successfully."


def press_hotkey(keys: list[str]) -> str:
    """Press a keyboard shortcut (e.g., ['ctrl', 'c'] or ['win', 'd'])."""
    if pyautogui is None:
        return "Keyboard automation unavailable: pyautogui is not initialized."
    if not _confirm_action(f"Press hotkey {' + '.join(keys)}"):
        return "Cancelled hotkey."
    pyautogui.hotkey(*keys)
    return f"Pressed hotkey: {' + '.join(keys)}"


def control_volume(action: str) -> str:
    """Control system audio volume: 'up', 'down', or 'mute'."""
    if pyautogui is None:
        return "Volume control unavailable: pyautogui is not initialized."
    key_map = {
        "up": "volumeup",
        "down": "volumedown",
        "mute": "volumemute",
    }
    key = key_map.get(action.strip().lower())
    if not key:
        return "Invalid volume action. Use 'up', 'down', or 'mute'."
    pyautogui.press(key)
    return f"Executed volume action: {action}"


ALL_TOOLS = [
    get_system_info,
    open_application,
    open_url,
    search_web,
    list_files,
    read_text_file,
    write_text_file,
    run_shell_command,
    take_screenshot,
    type_text,
    press_hotkey,
    control_volume,
]
