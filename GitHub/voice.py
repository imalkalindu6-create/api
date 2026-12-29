"""Voice input (Speech-to-Text) and output (Text-to-Speech) helpers for JARVIS."""

from __future__ import annotations

try:
    import pyttsx3
except Exception:  # pragma: no cover
    pyttsx3 = None  # type: ignore[assignment]

try:
    import speech_recognition as sr
except Exception:  # pragma: no cover
    sr = None  # type: ignore[assignment]


class VoiceInterface:
    """Handles microphone listening and spoken responses with text fallback."""

    def __init__(self, voice_enabled: bool = False) -> None:
        self.voice_enabled = voice_enabled
        self._tts = None
        if voice_enabled and pyttsx3 is not None:
            try:
                self._tts = pyttsx3.init()
                self._tts.setProperty("rate", 175)
            except Exception:
                self._tts = None

    def speak(self, text: str) -> None:
        """Print JARVIS's response and speak it aloud if TTS is available."""
        print(f"\nJARVIS: {text}")
        if self._tts is not None:
            try:
                self._tts.say(text)
                self._tts.runAndWait()
            except Exception:
                pass

    def listen(self) -> str:
        """Listen via microphone if voice mode is enabled, otherwise read from stdin."""
        if not self.voice_enabled or sr is None:
            return input("\nYou: ").strip()

        recognizer = sr.Recognizer()
        try:
            with sr.Microphone() as source:
                print("\nListening...")
                recognizer.adjust_for_ambient_noise(source, duration=0.4)
                audio = recognizer.listen(source, timeout=8, phrase_time_limit=15)
            text = recognizer.recognize_google(audio)
            print(f"You: {text}")
            return text.strip()
        except Exception as exc:
            print(f"[Voice fallback to text ({exc})]")
            return input("You: ").strip()
