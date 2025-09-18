from googletrans import Translator

translator = Translator()

def detect_language(text):
    try:
        lang = translator.detect(text).lang
        print(f"DEBUG - Detected language: {lang} for text: {text[:50]}...")
        return lang
    except Exception as e:
        print(f"DEBUG - Language detection failed: {e}")
        return 'en'

def translate_text(text, target_lang='en'):
    try:
        translated = translator.translate(text, dest=target_lang).text
        print(f"DEBUG - Translated '{text[:50]}...' to {target_lang}: {translated[:50]}...")
        return translated
    except Exception as e:
        print(f"DEBUG - Translation failed: {e}")
        return text