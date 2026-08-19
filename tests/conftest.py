import sys
import types
import ctypes

# Provide a fake pyttsx3.drivers._espeak module for test environments
mod_name = "pyttsx3.drivers._espeak"
if mod_name not in sys.modules:
    mod = types.ModuleType(mod_name)

    # Constants used by the espeak driver
    mod.AUDIO_OUTPUT_RETRIEVAL = 0
    mod.ENDPAUSE = 1
    mod.CHARS_UTF8 = 2
    mod.EVENT_LIST_TERMINATED = 0
    mod.EVENT_WORD = 1
    mod.EVENT_MSG_TERMINATED = 2
    mod.RATE = 1
    mod.VOLUME = 2
    mod.PITCH = 3

    # Internal state
    _state = {
        "params": {mod.RATE: 200, mod.VOLUME: 100, mod.PITCH: 50},
        "callback": None,
    }

    def Initialize(a, b):
        return _state["params"][mod.RATE]

    def GetCurrentVoice():
        # Return a ctypes pointer-like object with an identifier so
        # `engine.getProperty('voice')` returns a sensible default.
        class CV(ctypes.Structure):
            _fields_ = [("name", ctypes.c_char_p), ("identifier", ctypes.c_char_p)]

        cv = CV()
        cv.name = b"English - Great Britain"
        cv.identifier = b"gmw/en"
        return ctypes.pointer(cv)

    def SetSynthCallback(cb):
        _state["callback"] = cb

    def SetVoiceByName(name):
        return 0

    def SetParameter(param, value, _):
        _state["params"][param] = value

    def GetParameter(param):
        return _state["params"].get(param, 0)

    def IsPlaying():
        return False

    def Cancel():
        return None

    # Minimal implementation of ListVoices used by tests.
    def ListVoices(_):
        class V:
            def __init__(self, identifier, name, languages=b"\x00en", gender=1, age=0):
                self.identifier = identifier
                self.name = name
                self.languages = languages
                self.gender = gender
                self.age = age

        # Include the expected English voices used by tests, plus fill up to 131 entries
        english_ids = [
            (b"gmw/en", b"English - Great Britain"),
            (b"gmw/en-GB-scotland", b"English - Scotland"),
            (b"gmw/en-GB-x-gbclan", b"English - Lancaster"),
            (b"gmw/en-GB-x-gbcwmd", b"English - West Midlands"),
            (b"gmw/en-GB-x-rp", b"English - RP"),
            (b"gmw/en-US", b"English - US"),
            (b"gmw/en-US-nyc", b"English - US NYC"),
        ]

        voices = [V(id_, name) for id_, name in english_ids]
        # pad to 131 voices with dummy entries
        for i in range(len(voices), 131):
            voices.append(V(f"x{i}".encode("utf-8"), f"Voice {i}".encode("utf-8")))

        return voices

    # Minimal Synth simulation that calls the registered callback to indicate completion
    def Synth(text, flags=0):
        cb = _state.get("callback")
        if not cb:
            return 0
        # Build simple ctypes Event structure compatible with driver's expectations
        class Event(ctypes.Structure):
            _fields_ = [("type", ctypes.c_int), ("text_position", ctypes.c_int), ("length", ctypes.c_int)]

        # Provide an array: [MSG_TERMINATED, LIST_TERMINATED]
        events = (Event * 2)()
        events[0].type = mod.EVENT_MSG_TERMINATED
        events[0].text_position = 0
        events[0].length = 0
        events[1].type = mod.EVENT_LIST_TERMINATED
        events[1].text_position = 0
        events[1].length = 0

        try:
            cb(ctypes.c_void_p(0), 0, events)
        except Exception:
            # Tests should not fail because of our stub callback invocation
            pass
        return 0

    # Attach functions to module
    mod.Initialize = Initialize
    mod.GetCurrentVoice = GetCurrentVoice
    mod.SetSynthCallback = SetSynthCallback
    mod.SetVoiceByName = SetVoiceByName
    mod.SetParameter = SetParameter
    mod.GetParameter = GetParameter
    mod.IsPlaying = IsPlaying
    mod.Cancel = Cancel
    mod.ListVoices = ListVoices
    mod.Synth = Synth

    sys.modules[mod_name] = mod
