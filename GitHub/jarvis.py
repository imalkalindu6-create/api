"""JARVIS — A Python AI assistant with Gemini brain and full PC control tools."""

from __future__ import annotations

import argparse
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from tools import ALL_TOOLS
from voice import VoiceInterface

SYSTEM_INSTRUCTION = """You are JARVIS, an intelligent, concise, and helpful personal AI assistant running on the user's PC.
You have access to tools that can inspect system stats, open applications, search the web, manage files, take screenshots, control volume, automate keyboard input, and run shell commands.
Use tools whenever the user asks you to perform an action on the PC.
Always explain clearly what you did or what failed, and never invent tool outputs.
"""


def create_chat(model: str) -> genai.chats.Chat:
    """Initialize the Gemini client and return a tool-enabled chat session."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key or api_key == "your_gemini_api_key_here":
        raise RuntimeError(
            "GEMINI_API_KEY is missing. Copy .env.example to .env and set your API key."
        )

    client = genai.Client(api_key=api_key)
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=ALL_TOOLS,
        temperature=0.4,
    )
    return client.chats.create(model=model, config=config)


def main() -> int:
    load_dotenv()

    parser = argparse.ArgumentParser(description="Run the JARVIS PC AI Assistant.")
    parser.add_argument(
        "--voice",
        action="store_true",
        help="Enable microphone input and spoken responses (requires PyAudio & pyttsx3).",
    )
    parser.add_argument(
        "--model",
        default="gemini-2.5-flash",
        help="Gemini model name (default: gemini-2.5-flash).",
    )
    args = parser.parse_args()

    try:
        chat = create_chat(args.model)
    except RuntimeError as exc:
        print(f"Configuration error: {exc}")
        return 1

    ui = VoiceInterface(voice_enabled=args.voice)
    ui.speak("Online and ready. How can I assist you?")

    while True:
        try:
            user_input = ui.listen()
        except (EOFError, KeyboardInterrupt):
            ui.speak("Shutting down. Goodbye.")
            break

        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit", "bye", "stop"}:
            ui.speak("Shutting down. Goodbye.")
            break

        try:
            response = chat.send_message(user_input)
            reply = response.text or "Done."
            ui.speak(reply)
        except Exception as exc:
            ui.speak(f"I ran into an error: {exc}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
