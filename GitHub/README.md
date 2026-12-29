# JARVIS AI Assistant (Python)

A modular, JARVIS-inspired personal AI assistant for Windows/Linux/macOS powered by **Google Gemini** (`google-genai`) with PC control tools, optional voice input/output, and safety confirmations.

## Features
- **AI Brain (`jarvis.py`)**: Uses Gemini (`gemini-2.5-flash`) with automatic function calling and conversation memory.
- **PC Control Tools (`tools.py`)**:
  - System stats (CPU, RAM, disk, battery) via `psutil`
  - Launch desktop apps (`notepad`, `calc`, `chrome`, `vscode`, etc.)
  - Open URLs and Google searches
  - List, read, and write local files
  - Run PowerShell/shell commands (with confirmation prompt)
  - Take screenshots, type text, press hotkeys, and control volume via `pyautogui`
- **Voice & Text Modes (`voice.py`)**: Supports text chat out of the box and `--voice` mode with `SpeechRecognition` + `pyttsx3`.

## Setup

1. **Create a virtual environment and install dependencies:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure your API key:**
   ```powershell
   Copy-Item .env.example .env
   ```
   Open `.env` and set `GEMINI_API_KEY` to your Google Gemini API key.

3. **Run JARVIS:**
   - Text mode:
     ```powershell
     python jarvis.py
     ```
   - Voice mode (requires a working microphone / PyAudio):
     ```powershell
     python jarvis.py --voice
     ```

## Pushing to GitHub

If you have Git installed locally:
```powershell
git init
git add .
git commit -m "Initial JARVIS AI assistant"
git branch -M main
git remote add origin https://github.com/<your-username>/jarvis-assistant.git
git push -u origin main
```

Then on any PC, you can clone it with:
```powershell
git clone https://github.com/<your-username>/jarvis-assistant.git
```
