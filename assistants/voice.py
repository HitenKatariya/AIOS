import base64
import io
from typing import Any, Optional

from backend.llm import get_llm


class VoiceAssistant:
    def __init__(self):
        self._stt_available = False
        self._tts_available = False

    async def speech_to_text(self, audio_base64: str, mime_type: str = "audio/wav") -> dict[str, Any]:
        try:
            import speech_recognition as sr
            recognizer = sr.Recognizer()
            audio_data = base64.b64decode(audio_base64)
            audio_file = io.BytesIO(audio_data)

            with sr.AudioFile(audio_file) as source:
                audio = recognizer.record(source)

            text = recognizer.recognize_google(audio)
            self._stt_available = True
            return {"text": text, "confidence": None, "engine": "google"}
        except ImportError:
            return await self._stt_fallback(audio_base64)
        except Exception as e:
            return {"error": str(e), "text": ""}

    async def _stt_fallback(self, audio_base64: str) -> dict[str, Any]:
        return {
            "text": "[STT requires speech_recognition package]",
            "note": "Install with: pip install SpeechRecognition",
            "fallback": True,
        }

    async def text_to_speech(self, text: str, voice: str = "default") -> dict[str, Any]:
        try:
            from gtts import gTTS
            import io

            tts = gTTS(text=text, lang="en", slow=False)
            audio_buffer = io.BytesIO()
            tts.write_to_fp(audio_buffer)
            audio_buffer.seek(0)
            audio_base64 = base64.b64encode(audio_buffer.read()).decode("utf-8")
            self._tts_available = True
            return {
                "audio_base64": audio_base64,
                "mime_type": "audio/mp3",
                "text": text,
                "engine": "gTTS",
            }
        except ImportError:
            return self._tts_fallback(text)
        except Exception as e:
            return {"error": str(e)}

    def _tts_fallback(self, text: str) -> dict[str, Any]:
        return {
            "text": text,
            "audio_base64": "",
            "note": "Install with: pip install gTTS",
            "fallback": True,
        }

    def is_available(self) -> dict[str, bool]:
        return {
            "speech_to_text": self._stt_available,
            "text_to_speech": self._tts_available,
        }


voice_assistant = VoiceAssistant()
