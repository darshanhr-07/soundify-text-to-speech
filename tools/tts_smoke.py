import pyttsx3
import os

os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'generated'), exist_ok=True)
out = os.path.join(os.path.dirname(__file__), '..', 'generated', 'cli_test.wav')

engine = pyttsx3.init()
engine.setProperty('rate', 150)
engine.setProperty('volume', 1.0)

engine.save_to_file('Hello from CLI smoke test', out)
engine.runAndWait()
engine.stop()
print('wrote', out, 'size=', os.path.getsize(out))
