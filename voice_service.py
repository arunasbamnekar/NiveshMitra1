
import os
import tempfile
from pathlib import Path
from gtts import gTTS
from gtts.lang import tts_langs

_whisper = None

# gTTS language codes available in the installed library
SUPPORTED_TTS_LANGUAGES = tts_langs()

LANGUAGE_ALIASES = {
    "marathi": "mr",
    "hindi": "hi",
    "english": "en",
    "kannada": "kn",
    "tamil": "ta",
    "urdu": "ur",
    "gujarati": "gu",
    "bengali": "bn",
    "telugu": "te",
    "malayalam": "ml",
    "punjabi": "pa",
    "nepali": "ne",
    "arabic": "ar",
    "japanese": "ja",
    "french": "fr",
    "german": "de",
    "spanish": "es",
}

def normalize_language(language):
    value = (language or "en").strip().lower()
    code = LANGUAGE_ALIASES.get(value, value)

    if code not in SUPPORTED_TTS_LANGUAGES:
        raise ValueError(
            f"Unsupported TTS language: {language}"
        )

    return code


def transcribe_audio(file_path):
    global _whisper

    try:
        if _whisper is None:
            from faster_whisper import WhisperModel

            model_name = os.getenv("WHISPER_MODEL", "base")
            _whisper = WhisperModel(
                model_name,
                device="cpu",
                compute_type="int8"
            )

        segments, info = _whisper.transcribe(
            file_path,
            beam_size=5,
            vad_filter=True
        )

        text = " ".join(
            segment.text.strip()
            for segment in segments
            if segment.text.strip()
        ).strip()

        return {
            "text": text,
            "language": info.language,
            "language_probability": round(
                info.language_probability, 3
            )
        }

    except Exception as exc:
        raise RuntimeError(f"Transcription failed: {exc}") from exc


def make_speech(text, language="en"):
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Speech text cannot be empty.")

    if len(text) > 5000:
        raise ValueError("Speech text exceeds 5000 characters.")

    lang = normalize_language(language)

    tmp = tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".mp3"
    )
    tmp.close()

    try:
        gTTS(
            text=text.strip(),
            lang=lang,
            slow=False
        ).save(tmp.name)

        return tmp.name

    except Exception:
        Path(tmp.name).unlink(missing_ok=True)
        raise
