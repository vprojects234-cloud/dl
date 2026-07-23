"""
translate_free.py

Uses MyMemory (api.mymemory.translated.net) - a genuinely free translation
API. No card, no Google Cloud account, no API key required at all.

The tradeoff for "free forever, no card": a daily usage limit (about
5,000 words/day anonymously, or about 50,000 words/day if you put a real
email in config.py - still free, just a higher quota). And it needs
internet every time it's used, same as any online translation service.

If you outgrow the daily limit or want zero internet dependency at all,
the offline glossary-based translation from the earlier project, or
Argos Translate, are the no-limit alternatives.
"""
import requests
from config import MYMEMORY_EMAIL

MYMEMORY_URL = "https://api.mymemory.translated.net/get"

LANGUAGES = [
    ("hi", "Hindi"),
    ("ta", "Tamil"),
    ("te", "Telugu"),
    ("kn", "Kannada"),
    ("bn", "Bengali"),
    ("es", "Spanish"),
    ("fr", "French"),
]

# MyMemory's free tier has a fairly small per-request limit. Staying well
# under it, and splitting on line breaks where possible, avoids cutting
# a sentence in half mid-translation.
MAX_CHUNK_CHARS = 450


def _chunk_text(text, size=MAX_CHUNK_CHARS):
    chunks = []
    current = ""
    for line in text.split("\n"):
        if len(line) > size:
            if current:
                chunks.append(current)
                current = ""
            for i in range(0, len(line), size):
                chunks.append(line[i:i + size])
            continue

        if len(current) + len(line) + 1 > size:
            if current:
                chunks.append(current)
            current = line
        else:
            current += ("\n" if current else "") + line
    if current:
        chunks.append(current)
    return chunks or [text[:size]]


def translate_text(text, target_lang, source_lang="en"):
    """
    Returns (translated_text, error_message) - exactly one of the two
    will be None. Never raises - any failure (no internet, quota used up,
    a bad response, etc.) comes back as a clear error_message instead of
    a crash.
    """
    if not text or not text.strip():
        return None, "There's no text to translate for this book."

    chunks = _chunk_text(text)
    translated_parts = []

    for chunk in chunks:
        params = {"q": chunk, "langpair": f"{source_lang}|{target_lang}"}
        if MYMEMORY_EMAIL:
            params["de"] = MYMEMORY_EMAIL

        try:
            response = requests.get(MYMEMORY_URL, params=params, timeout=15)
        except Exception as e:
            return None, f"Couldn't reach the translation service - check your internet connection. ({e})"

        if response.status_code != 200:
            return None, f"Translation service returned an error (status {response.status_code})."

        data = response.json()
        translated = data.get("responseData", {}).get("translatedText", "")

        # MyMemory sometimes returns HTTP 200 but embeds a quota warning
        # in the text itself instead of a proper error code - catch that.
        if "MYMEMORY WARNING" in translated.upper() or data.get("responseStatus") not in (200, "200"):
            return None, ("The free daily translation limit has been reached. "
                          "It resets in 24 hours, or add an email in config.py for a higher limit.")

        translated_parts.append(translated)

    return "\n".join(translated_parts), None
