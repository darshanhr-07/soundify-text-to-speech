r"""List available voices for system and eSpeak engines.

Run inside the project's venv:
.venv\Scripts\python tools\list_voices.py
"""
import pyttsx3

def list_for(engine_name=None):
    try:
        eng = pyttsx3.init(engine_name) if engine_name else pyttsx3.init()
    except Exception as e:
        print(f"Could not init engine {engine_name}: {e}")
        return
    try:
        voices = eng.getProperty('voices') or []
    except Exception as e:
        print(f"Could not get voices for {engine_name}: {e}")
        return
    print('\n== Voices for engine:', engine_name or 'system', '==')
    for i, v in enumerate(voices):
        vid = getattr(v, 'id', None) or getattr(v, 'identifier', None)
        name = getattr(v, 'name', None)
        langs = getattr(v, 'languages', None)
        print(i, 'id=', vid, 'name=', name, 'languages=', langs)

if __name__ == '__main__':
    list_for(None)
    list_for('espeak')
